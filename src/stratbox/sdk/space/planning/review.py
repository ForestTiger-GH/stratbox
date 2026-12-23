"""Read-only availability of exact source obligations within a bound data space."""
from __future__ import annotations

from collections import Counter, defaultdict
from contextlib import ExitStack
from dataclasses import dataclass, replace
from datetime import date

from stratbox.shared.data.selection import IssueQuery
from stratbox.shared.errors import StratboxError

from stratbox.sdk.space.planning.inventory import InventoryAccess
from stratbox.sdk.space.planning.requirements import thaw
from stratbox.sdk.space.planning.resolution import Policy, availability, resolve_series
from stratbox.sdk._requests import logical
from stratbox.sdk.space.acquisition.sources import invoke
from stratbox.sdk.space.results.reuse import ready

_ERRORS = (ValueError, KeyError, OSError, RuntimeError, StratboxError)


@dataclass(frozen=True)
class Decision:
    target: str
    issue: str
    action: str
    role: str
    path: str
    reason: str = ''
    members: int = 0
    goal_id: str = ''
    operation: str = ''
    variant: str = ''


@dataclass(frozen=True)
class SpaceReview:
    plan: object
    items: tuple[Decision, ...]
    closed: bool
    resolutions: tuple = ()
    http_readiness: str = 'deferred'
    access_digest: str = ''

    @property
    def witness(self):
        if (self.plan.goals or self.plan.task == 'statistical.goals') and len(self.resolutions) == 1:
            return self.resolutions[0].witness
        return None

    @property
    def counts(self):
        return dict(sorted(Counter(item.action for item in self.items).items()))

    @property
    def gaps(self):
        return tuple(i for i in self.items if i.action in {
            'conflict', 'missing', 'incomplete', 'invalid', 'need_index', 'fetch', 'unchecked', 'unsupported',
            'policy_blocked', 'historical_input_required', 'unavailable_provider', 'unusable', 'budget_exhausted',
            'unsupported_profile', 'unsupported_member', 'unsupported_regions', 'explicit_formula_required',
            'incompatible_evidence'})

    def summary(self):
        return dict(task=self.plan.task, coverage='closed' if self.closed else 'open',
                    decisions=len(self.items), actions=self.counts, http_readiness=self.http_readiness)


def _problem(exc):
    msg = str(exc).lower()
    if 'ambiguous' in msg or 'conflict' in msg or 'changed' in msg:
        return 'conflict'
    if 'pending' in msg or 'missing' in msg or isinstance(exc, FileNotFoundError):
        return 'incomplete'
    return 'invalid'


def _known(space, target, issue, refs, action, reason=''):
    states = {space.store.probe(ref) for ref in refs}
    for state, result in (('conflict', 'conflict'), ('missing', 'incomplete'), ('restorable', 'restore')):
        if state in states:
            action, reason = result, state
            break
    return Decision(target, issue, action, refs[0].role, refs[0].relative_path, reason, len(refs))


class _Review:
    errors = _ERRORS

    def __init__(self, space, session, discover, providers):
        self.providers = providers
        self.space, self.session, self.discover = space, session, discover
        self.box = session.enter_context(space.box())
        self.access = InventoryAccess(space)
        self.scan, self.inventory = self.access.scan, self.access.inventory
        self.closed = True
        self.items = []
        self.resolutions = []

    def record(self, target, issue, action, role, path, reason=''):
        self.items.append(Decision(target, issue, action, role, path, reason))

    def known(self, ref):
        self.items.append(_known(self.space, ref.metadata['target'], ref.metadata['issue'], (ref,), 'compute'))

    def problem(self, target, role, path, error):
        if getattr(error, 'outcome', None) == 'cancelled':
            raise error
        self.record(target, '', _problem(error), role, path, str(error)[:240])

    def series(self, task, args):
        """Project the exact source choice the writer will recompute under its gate."""
        target = args['target']
        route = self.space.routes.resolve(target, args.get('asset_id'), purpose=args['representation'])
        path = 'originals/' + route.prefix
        issue = args.get('issue') or ''
        role = route.entry_role
        try:
            choice = resolve_series(task, args, self.access)
            transient = role == 'originals' and not choice.requirement.writes_original
            if transient:
                role, path = 'records', 'records/' + route.prefix
            if choice.candidates:
                for candidate in choice.candidates:
                    name = candidate.incoming.path.relative_to(self.space.root).as_posix()
                    self.items.append(Decision(target, candidate.issue, 'compute' if transient else 'admit',
                                               role, name, choice.reason))
                if choice.follow_up:
                    self.items.append(Decision(target, choice.candidates[-1].issue, choice.follow_up, role,
                                               path, 'Publisher check after local admission.'))
                return
            if choice.members:
                ref = choice.members[0]
                issue, role, path = ref.metadata['issue'], ref.role, ref.relative_path
            self.items.append(Decision(target, issue, choice.action, role, path,
                                       choice.reason, len(choice.members)))
        except _ERRORS as exc:
            if getattr(exc, 'outcome', None) == 'cancelled':
                raise
            self.items.append(Decision(target, issue, _problem(exc), role, path, str(exc)[:240]))

    def listing(self, target, path, *, open_window, online):
        """One network read per locator even when the work belongs to several series."""
        if open_window:
            self.closed = False
        key = getattr(target, 'id', target)
        reason = 'Open selection requires a publisher index.'
        if self.discover and online:
            try:
                query = IssueQuery(mode='observed', ambiguity='report')
                checked = self.space._index_pool.check_action(self.box, target, query, invoke)
                return checked['listing'].entries
            except _ERRORS as exc:
                from stratbox.sdk.space.acquisition.failures import session_failed, source_failure
                reason = source_failure(exc)
                if session_failed(exc):
                    # Never probe a second source through an unusable coordinator.
                    self.session.close()
                    self.box = self.session.enter_context(self.space.box())
                    self.space._index_pool.invalidate_session()
        elif not open_window:
            return ()
        self.items.append(Decision(key, '', 'need_index', 'index', path, reason))
        return ()

    def forms(self, task, args):
        from stratbox.sdk.analytical.forms.selection import FORMS
        from stratbox.sdk.analytical.forms.exports import _policy
        from hashlib import sha256
        from stratbox.sdk.analytical.forms.calendar import form_calendar, form_now, window_complete
        from stratbox.sdk.analytical.forms.inputs import _record_heads, preview_records, select_form_source
        from stratbox.sdk.analytical.forms.managed_dbf import conversion_input, dbf_calendar
        from stratbox.sdk.analytical.forms.format_selection import form_formats
        from stratbox.core.formats.archives.members import ArchiveError
        from stratbox.shared.data.codecs.identity import fingerprint
        from stratbox.sdk.analytical.forms.reporting_forms_originals import FEED, FORMATS, manual_forms
        from stratbox.sdk.space.acquisition.dbf import dbf_inventory

        space = self.space
        export = task == 'dbf_csv'
        codes = tuple(str(v)[-3:] for v in args.get('form_codes', () if export else FORMS) or ())
        exact = tuple(sorted({date.fromisoformat(str(v)) for v in args.get('dates_override') or ()}))
        first = exact[0] if exact else date.fromisoformat(str(args.get('date_from', '2023-01-01' if export else '2024-01-01')))
        last = exact[-1] if exact else args.get('date_to', '2028-01-01' if export else None)
        last = date.fromisoformat(str(last)) if last else None
        observed_window = not export and last is None
        evaluated = form_now()
        cutoff = evaluated.date() if observed_window else last
        if cutoff and first > cutoff:
            raise ValueError('The selected end precedes its start.')
        if export and args.get('dates_override') is not None and not exact:
            raise ValueError('The list of exact publication dates is empty.')
        policy = _policy(args.get('default_text_encoding', 'cp866'), args.get('encoding_overrides'))
        selection = form_formats(space, args.get('format_preference', FORMATS))
        formats = selection.ranked
        candidates = {}
        limit = args.get('max_publications', 5000)
        expected, closed = dbf_calendar(self.box, codes, exact, first, last, limit=limit)
        prefix = space.routes.resolve('cbr.reporting_forms.f101').prefix
        path = 'originals/' + prefix
        access_policy = Policy.for_source(space, FEED.id)
        online, validate = access_policy.online, access_policy.needs_remote(True)

        def wanted(code, day):
            return ((not codes or code in codes) and (not exact or date.fromisoformat(day) in exact)
                    and first.isoformat() <= day and (not cutoff or day <= cutoff.isoformat()))

        inventory = dbf_inventory(space, access=self.access)
        heads = {key: refs[-1] for key, refs in inventory.items()}
        records = {}
        if not export:
            previous, heads = _record_heads(space, inventory)
            records = preview_records(space, self.box, args, codes, snapshot=(previous, heads))
        manual, conflicts = manual_forms(self.scan(prefix) if not validate else (), formats, wanted)
        local = {k for k in inventory.keys() | manual.keys() | records.keys() if wanted(*k)}
        keys = expected | local
        if not closed or self.discover and (validate or expected - local):
            previous_closed = self.closed
            listing = self.listing(FEED, path, open_window=not closed, online=online)
            for entry in listing:
                coordinate = entry.asset_id[-3:], entry.issue_id
                if entry.format in formats and wanted(*coordinate):
                    candidates.setdefault(coordinate, {}).setdefault(entry.format, set()).add(fingerprint(entry))
            listed = set(candidates)
            keys.update(listed)
            if observed_window and (listing or not online):
                previous = ready(space, task, logical(args), preview=True, checked_index=True)
                if previous is not None:
                    self.closed = previous_closed and previous.outcome == 'succeeded'
                    self.items.append(_known(space, task, '', previous.product_refs, 'reuse',
                                             'Matching observed window and verified local inputs.'))
                    return
                self.closed = previous_closed
                for code in codes:
                    observed = {day for form, day in local | listed if form == code}
                    days, basis, end = form_calendar(self.box, code, first, cutoff, evaluated,
                                                     open_end=True, observed_days=observed)
                    self.closed &= window_complete(days, basis, end, cutoff, open_end=True,
                        witnessed=any(form == code for form, _ in listed), observed=observed)
        if len(keys) > limit:
            raise ValueError('The selected publication count exceeds max_publications.')
        for code, day in sorted(keys):
            key = code, day
            target = 'cbr.reporting_forms.f' + code
            location = path + '/' + code + '-' + day.replace('-', '') + '.{rar,zip,dbf}'
            try:
                if key in manual:
                    location = manual[key].path.relative_to(space.root).as_posix()
                if key in conflicts:
                    raise ValueError(conflicts[key])
                group = inventory.get(key, ())
                latest = heads.get(key)
                manual_digest = sha256(manual[key].bytes()).hexdigest() if key in manual and not validate else None
                digest, original = select_form_source(group, latest, manual_digest)
                if export and manual_digest is not None:
                    digest = manual_digest
                if original and (original.member[7:] not in formats or original.sha256 != digest):
                    original = None
                if not validate and (space.mode != 'rebuild' or not export):
                    record = records.get(key) if space.mode != 'rebuild' else None
                    if (record and record.metadata['source_sha256'] == digest
                            and (not args.get('save_originals') or original)):
                        refs = (record, original) if args.get('save_originals') else (record,)
                        self.items.append(_known(space, target, day, refs, 'compute', 'Accepted form observations.'))
                        continue
                    refs, extra = conversion_input(
                        space, inventory, key, policy, digest=digest, formats=formats if export else None,
                        save_originals=args.get('save_originals', False),
                        save_dbf=args.get('save_dbf', False), dry_run=True)
                    if refs:
                        self.items.append(_known(space, target, day, refs + extra, 'reuse' if export else 'compute',
                                                'Verified CSV and preservation evidence.'))
                        continue
                fixed = None
                if key in manual and not validate:
                    fixed = manual[key].path.suffix.lower().lstrip('.')
                elif original and not validate:
                    fixed = original.member[7:]
                elif key in candidates:
                    fixed = next(fmt for fmt in formats if fmt in candidates[key])
                    if len(candidates[key][fixed]) > 1:
                        raise ValueError('selection.ambiguous_revision')
                if fixed or online:
                    try:
                        choices = selection.choices(fixed=fixed)
                    except ArchiveError as error:
                        self.items.append(Decision(target, day, 'unavailable_provider', 'originals',
                                                   location, error.code))
                        continue
                    reason = 'Carrier order: ' + ', '.join(choices)
                    if selection.support == 'stored' and 'rar' in choices:
                        reason += ' (stored RAR members only)'
                else:
                    reason = ''
                if key in manual and not validate:
                    self.items.append(Decision(target, day, 'admit', 'originals', location, reason))
                elif original:
                    self.items.append(_known(space, target, day, (original,), 'revalidate' if validate else 'compute',
                                             reason))
                else:
                    action = 'revalidate' if validate and latest else 'fetch' if online else 'missing'
                    self.items.append(Decision(target, day, action, 'originals', location, reason))
            except _ERRORS as exc:
                self.items.append(Decision(target, day, _problem(exc), 'originals', location, str(exc)[:240]))

    def source(self, target, *, days=None, window=None, manual=False, compute=False, asset_id=None,
               scope=None, archiver=False, refresh=False, archive=None, survey=None):
        from stratbox.sdk.space.acquisition.sources import OFFICES
        space = self.space
        route = space.routes.resolve(target, asset_id)
        path = 'originals/' + route.prefix
        policy = Policy.for_source(space, target, force=refresh, local=manual)
        online = policy.online
        role = route.entry_role
        if scope is not None and not scope.validate_delivery(route):
            policy = replace(policy, validate=False)
        validate = policy.needs_remote(True)
        try:
            raw = self.scan(route.prefix)
            archived = archive or {}
            if scope is not None:
                raw = scope.candidates(route, raw)
            if survey is not None:
                from stratbox.sdk.analytical.history.escrow_records import deliveries
                raw = tuple(deliveries(route, raw, survey))
            if archiver:
                from stratbox.sdk.space.intake.managed import rolling_candidates
                raw = rolling_candidates(space, target, raw)
            candidates = {}
            if raw and target != OFFICES:
                issue = next(iter(days)) if days and len(days) == 1 else None
                try:
                    for day, name, _ in space._candidates(target, issue=issue, asset_id=asset_id,
                                                          inspected=raw, with_path=True,
                                                          originals=tuple(r for r in self.inventory(route.prefix, 'originals')
                                                                          if r.prefix.endswith('/' + route.slot))):
                        candidates[day or ''] = name
                except _ERRORS as exc:
                    if not (archiver and validate):
                        raise
                    self.items.append(Decision(target, '', _problem(exc), role, path, str(exc)[:240]))
                    self.items.append(Decision(target, '', 'fetch', role, path,
                        'Check the publisher. A conflicting local file will block replacement.'))
                    return
            groups = defaultdict(list)
            roles = scope.roles if scope is not None else (role,)
            for source_role in roles:
                for ref in self.inventory(route.prefix, source_role):
                    if not ref.prefix.endswith('/' + route.slot):
                        continue
                    if source_role == 'originals' and not ref.member.startswith('source.'):
                        continue
                    if scope is not None and not scope.accepts(ref):
                        continue
                    day = ref.metadata.get('issue') or ''
                    groups[day].append(ref)
            if survey is not None and not validate:
                from stratbox.sdk.analytical.history.escrow_records import prefer_record, record_heads
                for day, table in record_heads(self.access, survey).items():
                    original = groups[day][-1] if groups.get(day) else None
                    if day not in candidates and prefer_record(space, table, original, survey.get('save_originals', True)):
                        groups[day] = [table]
            if scope is not None:
                selected = scope.select(space, [ref for group in groups.values() for ref in group])
                groups.clear()
                for ref in selected:
                    groups[ref.metadata.get('issue') or ''].append(ref)
            listed, unchecked = None, False
            if window is not None:
                low, high = window
                if not days:
                    days = {v for v in groups.keys() | candidates.keys() if low <= v <= high}
                    entries = self.listing(target, path, open_window=True, online=online)
                    formats = ('xlsx', 'html') if survey is not None else ('xlsx',)
                    days.update(e.issue_id for e in entries if e.format in formats and low <= e.issue_id <= high)
                    if not days:
                        return
                elif self.discover and (validate or set(days) - groups.keys() - candidates.keys()):
                    before = len(self.items)
                    self.listing(target, path, open_window=False, online=online)
                    unchecked = len(self.items) != before
            if scope is not None and scope.requires_index:
                days = scope.discover(self, route, path, online, groups.keys() | candidates.keys())
                if not days:
                    return
            elif scope is not None and days and self.discover and online and (
                    validate or set(days) - groups.keys() - candidates.keys() - archived.keys()):
                before = len(self.items)
                entries = self.listing(target, path, open_window=False, online=online)
                unchecked = len(self.items) != before
                listed = {e.issue_id for e in entries if e.asset_id == route.asset_id}
            if not days:
                days = {max(groups.keys() | candidates.keys(), default='')}
            for day in sorted(days):
                if day in candidates:
                    if survey is not None and not survey.get('save_originals', True):
                        self.record(target, day, 'compute', 'originals', candidates[day],
                                    'Read incoming survey without a managed original write.')
                    else:
                        self.items.append(Decision(target, day, 'admit', 'originals', candidates[day]))
                    if (archiver or scope is not None) and validate:
                        action = 'fetch' if refresh or space.mode == 'refresh' else 'revalidate'
                        self.items.append(Decision(target, day, action, role, candidates[day],
                            'After admission, check the publisher. A new revision may replace the visible file.'))
                elif day in archived and not validate and (
                        not groups.get(day) or scope is not None and scope.archive_applies(groups[day][-1])):
                    entry = archived[day]
                    action = 'compute' if entry.action == 'reuse' else entry.action
                    name = (entry.path.relative_to(space.root).as_posix()
                            if entry.path.is_relative_to(space.root) else entry.path.name)
                    self.items.append(Decision(target, day, action, 'records', name, ', '.join(entry.warnings), 1))
                elif groups.get(day):
                    refs = groups[day]
                    ref = refs[-1]
                    members = tuple(r for r in refs if (r.role, r.revision, r.build) == (ref.role, ref.revision, ref.build))
                    if role == 'technical':
                        from stratbox.sdk.space.acquisition.dbf import verify_edition
                        verify_edition(space, members, None, dry_run=True)
                    states = tuple(space.store.probe(ref) for ref in members)
                    action = availability(states, compute=compute, policy=policy)
                    self.items.append(Decision(target, day, action, ref.role, ref.relative_path,
                                               members=len(members)))
                elif day in archived:
                    self.items.append(Decision(target, day, 'revalidate', 'records', archived[day].path.name,
                                               ', '.join(archived[day].warnings), 1))
                elif unchecked:
                    self.items.append(Decision(target, day, 'unchecked', role, path, 'Publisher index unavailable.'))
                elif listed is not None and day not in listed:
                    self.items.append(Decision(target, day, 'missing', role, path, 'Absent from publisher index.'))
                else:
                    self.items.append(Decision(target, day, availability((), compute=compute, policy=policy), role, path))
        except _ERRORS as exc:
            if getattr(exc, 'outcome', None) == 'cancelled':
                raise
            self.items.append(Decision(target, '', _problem(exc), role, path, str(exc)[:240]))

    def frank(self, args):
        from stratbox.shared.identity import ByteIdentity
        from stratbox.sdk.analytical.frank_inputs import frank_inventory
        from stratbox.sdk.analytical.frank_directory import _families, _FEED, _latest_candidates, _RegisteredVersion
        targets = _families(args.get('expected_families'))
        rows, retained, rejected, problem = frank_inventory(self.space, args)
        if problem:
            self.closed = False
            for target in targets:
                self.items.append(Decision(target, '', 'incomplete', 'originals', '', problem['code']))
            return
        for issue in rejected:
            self.items.append(Decision(issue['target'], issue['issue'], 'invalid', 'originals',
                                       issue['path'], issue['code']))
        registered = {ref.key: ref for ref in retained}
        versions = {row['path']: _RegisteredVersion(ByteIdentity(row['sha256'], row['size']), row['path'])
                    for row in rows}
        listing = invoke(self.box, 'command.publication.scan', {'index': rows}, _FEED,
                         max_items=args.get('max_files', 1000))['listing']
        found, conflicts, _ = _latest_candidates((asset for asset in listing.entries if asset.source_id in targets),
                                                 lambda asset: versions[asset.locator])
        for target in targets:
            prefix = self.space.routes.resolve(target).prefix
            asset = found.get(target)
            if target in conflicts:
                self.items.append(Decision(target, '', 'conflict', 'originals', 'originals/' + prefix,
                                           conflicts[target]['code']))
            elif asset is None:
                self.items.append(Decision(target, '', 'missing', 'originals', 'originals/' + prefix))
            elif asset.locator in registered:
                self.items.append(_known(self.space, target, asset.issue_id, (registered[asset.locator],), 'reuse'))
            else:
                self.items.append(Decision(target, asset.issue_id, 'admit', 'originals', asset.locator))

    def visit(self, plan):
        task, args = plan.task, thaw(plan.arguments)
        from stratbox.sdk.space.planning.goals import OPERATIONS, TABLE_ID
        if task == TABLE_ID:
            from stratbox.sdk.space.derivations import inspect_derivation
            try:
                inspect_derivation(self.space, args['snapshot_id'])
            except _ERRORS as exc:
                self.items.append(Decision(task, '', 'unusable', 'wiki', '', str(exc)[:240]))
            else:
                self.items.append(Decision(task, '', 'compute', 'wiki', '', 'Verified January snapshot.'))
            return
        if plan.goals:
            from stratbox.sdk.space.planning.objectives import resolve_goals
            decision = resolve_goals(self.space, plan, access=self.access)
            self.resolutions.append(decision)
            for unit in decision.units:
                path = unit.members[0].relative_path if unit.members else ''
                if unit.source and unit.source.candidates:
                    path = unit.source.candidates[-1].incoming.path.relative_to(self.space.root).as_posix()
                if not unit.issue and unit.action in ('fetch', 'revalidate', 'need_index'):
                    self.closed = False
                self.items.append(Decision(unit.target, unit.issue, unit.action, unit.goal.output,
                    path, unit.reason, len(unit.members), unit.goal.goal_id,
                    unit.route.operation if unit.route else unit.task,
                    unit.route.variant if unit.route else ''))
            return
        if task in OPERATIONS:
            from stratbox.shared.data.space.refs import FileRef
            refs = [ref for value in args.values() for ref in
                    (value if isinstance(value, tuple) else (value,)) if isinstance(ref, FileRef)]
            for ref in refs:
                self.items.append(_known(self.space, ref.metadata.get('target', task),
                                         ref.metadata.get('issue', ''), (ref,), 'compute'))
            if not refs:
                self.items.append(Decision(task, '', 'compute', 'value', '', 'Provider checks at admission.'))
            return
        previous = ready(self.space, task, logical(args), preview=True)
        if previous is not None:
            self.items.append(_known(self.space, task, '', previous.product_refs, 'reuse', 'Matching published edition.'))
        elif task == 'sources_batch':
            for _, member in plan.children:
                self.visit(member)
        elif task in {'dbf_csv', 'banking_forms'}:
            self.forms(task, args)
        elif task == 'cbr_originals':
            from stratbox.sdk.analytical.originals import _selection
            for target in _selection(self.box, args.get('source_ids')).source_ids:
                self.source(target, archiver=True)
        elif task in self.providers:
            self.providers[task](self, args)
        elif task == 'kep2':
            self.source('rosstat.short_term_indicators', days={str(args['issue'])} if args.get('issue') else None,
                        manual=True, compute=True)
        elif task == 'frank_rg':
            self.frank(args)
        elif task == 'escrow_history' and args.get('records_only'):
            from stratbox.sdk.analytical.history.escrow_records import eligible, record_heads
            from stratbox.sdk.analytical.history.naming import SOURCE
            heads = record_heads(self.access, args)
            explicit = args.get('issues') or ()
            if not explicit:
                self.closed = False
            for day in sorted(map(str, explicit or heads)):
                if day in heads and not eligible(self.space, heads[day]):
                    self.record(SOURCE, day, 'unusable', 'records', heads[day].relative_path,
                                'A matching complete survey interpretation is required.')
                elif day in heads:
                    self.known(heads[day])
                else:
                    self.record(SOURCE, day, 'missing', 'records', '', 'No retained survey records for this issue.')
            if not explicit and not heads:
                self.record(SOURCE, '', 'missing', 'records', '', 'No retained survey records in this range.')
        elif task in {'escrow_history', 'industry_apk'}:
            from stratbox.sdk.analytical.history.naming import SOURCES
            from stratbox.sdk.analytical.history.naming import SOURCE
            families = {'escrow': SOURCE} if task == 'escrow_history' else {k: SOURCES[k] for k in args.get('series', SOURCES)}
            for family, target in families.items():
                issues = args.get('issues') or ()
                if isinstance(issues, dict):
                    issues = issues.get(family, ())
                first = args.get('date_from', '2019-02-01' if task == 'industry_apk' else None)
                self.source(target, days=set(map(str, issues)), compute=True,
                            survey=args if task == 'escrow_history' else None,
                            window=(str(first or ''), str(args.get('date_to') or '9999-12-31')))
        else:
            self.series(task, args)


def review(space, plan, *, discover, providers):
    if discover:
        space._publisher_access = space._index_pool.begin(plan, preview=True)
    try:
        with ExitStack() as session:
            scan = _Review(space, session, discover, providers)
            scan.visit(plan)
        return SpaceReview(plan, tuple(scan.items), scan.closed, tuple(scan.resolutions),
                           space.describe_role('http'), space._access_digest())
    except BaseException:
        if discover:
            space._index_pool.close()
        raise
    finally:
        if discover:
            space._publisher_access = None
