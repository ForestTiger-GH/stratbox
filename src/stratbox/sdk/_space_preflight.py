"""Read-only availability of exact source obligations within a bound data space."""
from __future__ import annotations

from collections import Counter, defaultdict
from dataclasses import dataclass, replace
from datetime import date, timedelta
from time import monotonic

from stratbox.shared.data.materials.carriers import Material
from stratbox.shared.data.selection import IssueQuery
from stratbox.shared.errors import StratboxError

from ._space_intake import FORM_FILE
from ._space_results import logical
from ._space_sources import invoke
from ._space_reuse import ready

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


@dataclass(frozen=True)
class SpaceReview:
    plan: object
    items: tuple[Decision, ...]
    closed: bool

    @property
    def counts(self):
        return dict(sorted(Counter(item.action for item in self.items).items()))

    @property
    def gaps(self):
        return tuple(i for i in self.items if i.action in {
            'conflict', 'missing', 'incomplete', 'invalid', 'need_index', 'fetch'})

    def summary(self):
        return dict(task=self.plan.task, coverage='closed' if self.closed else 'open',
                    decisions=len(self.items), actions=self.counts)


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
    def __init__(self, space, box, discover):
        self.space, self.box, self.discover = space, box, discover
        self.scans, self.inventories = {}, {}
        self.closed = True
        self.items = []

    def scan(self, prefix):
        if self.space.mode == 'rebuild':
            return ()
        if prefix not in self.scans:
            self.scans[prefix] = self.space._scan_collection(prefix)
        return self.scans[prefix]

    def inventory(self, prefix, role):
        if (prefix, role) not in self.inventories:
            files = self.space.store.list(role, prefix)
            order = self.space.store.delivery_order(files)
            self.inventories[prefix, role] = sorted(files, key=lambda r: (order.get(r.key, 0), r.revision, r.build))
        return self.inventories[prefix, role]

    def listing(self, target, path, *, open_window, online):
        """One network read per locator even when the work belongs to several series."""
        if open_window:
            self.closed = False
        key = getattr(target, 'id', target)
        reason = 'Open selection requires a publisher index.'
        if self.discover and online:
            try:
                definition = self.box.sources.source(key)
                from .analytical._publication_index import index_locator
                locator = index_locator(definition)
                pool = self.space._index_pool
                inputs = {'query': IssueQuery(mode='observed', ambiguity='report')}
                if locator in pool:
                    inputs['index'] = pool[locator]
                checked = invoke(self.box, 'operation.source.check', inputs, target)
                if locator and isinstance(checked.get('evidence'), Material):
                    pool[locator] = replace(checked['evidence'], source_id=None)
                return checked['listing'].entries
            except _ERRORS as exc:
                reason = str(exc)[:240]
        elif not open_window:
            return ()
        self.items.append(Decision(key, '', 'need_index', 'index', path, reason))
        return ()

    def forms(self, task, args):
        from stratbox.shared.data.dbf import DBFEncodingOverride, DBFPreservationPolicy
        from .analytical.banking_forms import FORMS
        from .analytical.dbf_exports import _asset_id
        from .analytical._form_inputs import preview_records
        from .analytical._managed_dbf import dbf_calendar, issue_policy, required_originals
        from .analytical._reporting_forms_originals import FEED, FORMATS
        from ._space_sources_dbf import dbf_inventory, verified_readables

        space = self.space
        export = task == 'dbf_csv'
        codes = tuple(str(v)[-3:] for v in args.get('form_codes', () if export else FORMS) or ())
        exact = tuple(sorted({date.fromisoformat(str(v)) for v in args.get('dates_override') or ()}))
        first = exact[0] if exact else date.fromisoformat(str(args.get('date_from', '2023-01-01' if export else '2024-01-01')))
        last = exact[-1] if exact else args.get('date_to', '2028-01-01' if export else None)
        last = date.fromisoformat(str(last)) if last else None
        if last and first > last:
            raise ValueError('The selected end precedes its start.')
        if export and args.get('dates_override') is not None and not exact:
            raise ValueError('The list of exact publication dates is empty.')
        policy = DBFPreservationPolicy(encoding=args.get('default_text_encoding', 'cp866'),
            overrides=tuple(DBFEncodingOverride(FEED.id, str(day), member, enc, 'caller', _asset_id(code))
                            for (code, day, member), enc in (args.get('encoding_overrides') or {}).items()))
        formats = args.get('format_preference', FORMATS)
        limit = args.get('max_publications', 5000)
        expected, closed = dbf_calendar(self.box, codes, exact, first, last, limit=limit)
        prefix = space.routes.resolve('cbr.reporting_forms.f101').prefix
        path = 'originals/' + prefix
        online = space.network_allowed(FEED.id)
        validate = online and (space.reuse == 'validate' or space.mode == 'refresh')

        def wanted(code, day):
            return ((not codes or code in codes) and (not exact or date.fromisoformat(day) in exact)
                    and first.isoformat() <= day and (not last or day <= last.isoformat()))

        inventory = dbf_inventory(space)
        records = {} if export else preview_records(space, self.box, args, codes)
        manual, conflicts = {}, set()
        for item in self.scan(prefix):
            match = FORM_FILE.fullmatch(item.path.name)
            if not match:
                continue
            code, y, m, d, fmt = match.groups()
            day = date(int(y), int(m), int(d)).isoformat()
            if wanted(code, day) and fmt.lower() in formats:
                if (code, day) in manual or (item.declared and item.declared != day):
                    conflicts.add((code, day))
                manual[code, day] = item
        keys = expected | {k for k in inventory.keys() | manual.keys() | records.keys() if wanted(*k)}
        if not closed or self.discover and (validate or any(k not in inventory and k not in manual and k not in records for k in keys)):
            listing = self.listing(FEED, path, open_window=not closed, online=online)
            keys.update((e.asset_id[-3:], e.issue_id) for e in listing if e.format in formats
                        and wanted(e.asset_id[-3:], e.issue_id))
        if len(keys) > limit:
            raise ValueError('The selected publication count exceeds max_publications.')
        for code, day in sorted(keys):
            key = code, day
            target = 'cbr.reporting_forms.f' + code
            location = path + '/' + code + '-' + day.replace('-', '') + '.{rar,zip,dbf}'
            try:
                if key in conflicts:
                    raise ValueError('Conflicting manual input: ambiguous revision.')
                if key in manual and not validate:
                    manual[key].bytes()
                    self.items.append(Decision(target, day, 'admit', 'originals', path + '/' + manual[key].path.name))
                    continue
                group = inventory.get(key, ())
                latest = records.get(key) or (group[-1] if group else None)
                digest = latest.metadata.get('source_sha256', latest.sha256) if latest else None
                original = next((r for r in reversed(group) if r.role == 'originals' and r.member.startswith('source.')
                                 and r.sha256 == digest and r.member[7:] in formats), None)
                if not validate and (space.mode != 'rebuild' or not export):
                    record = records.get(key) if space.mode != 'rebuild' else None
                    if record and (not args.get('save_originals') or original):
                        refs = (record, original) if args.get('save_originals') else (record,)
                        self.items.append(_known(space, target, day, refs, 'compute', 'Accepted form observations.'))
                        continue
                    effective = issue_policy(policy, 'form-0409' + code, day)
                    refs = verified_readables(space, code, day, effective, inventory=inventory, dry_run=True)
                    if refs and refs[0].metadata.get('format') in formats:
                        extra = required_originals(space, group, refs, save_originals=args.get('save_originals', False),
                                                   save_dbf=args.get('save_dbf', False), dry_run=True)
                        if extra is not None:
                            self.items.append(_known(space, target, day, refs + extra, 'reuse' if export else 'compute',
                                                    'Verified CSV and preservation evidence.'))
                            continue
                if original:
                    self.items.append(_known(space, target, day, (original,), 'revalidate' if validate else 'compute'))
                else:
                    action = 'revalidate' if validate and latest else 'fetch' if online else 'missing'
                    self.items.append(Decision(target, day, action, 'originals', location))
            except _ERRORS as exc:
                self.items.append(Decision(target, day, _problem(exc), 'originals', location, str(exc)[:240]))

    def source(self, target, *, days=None, window=None, manual=False, compute=False, asset_id=None,
               regional=None, archiver=False, representation=None, material=False, refresh=False):
        from ._regional_inputs import _eligible
        from ._space_sources import OFFICES
        space = self.space
        route = space.routes.resolve(target, asset_id, purpose=representation)
        path = 'originals/' + route.prefix
        online = not manual and space.network_allowed(target)
        role = route.entry_role
        validate = online and (refresh or space.mode == 'refresh' or space.reuse == 'validate')
        if regional and route.partition != 'rolling' and space.mode != 'refresh' and not refresh:
            validate = False
        if material:
            self.items.append(Decision(target, '', 'admit', role, path, 'Supplied material.'))
            return
        try:
            raw = self.scan(route.prefix)
            if archiver:
                from .analytical._managed_inputs import rolling_candidates
                raw = rolling_candidates(space, target, raw)
            candidates = {}
            if raw and target != OFFICES:
                issue = next(iter(days)) if days and len(days) == 1 else None
                for day, name, _ in space._candidates(target, issue=issue, asset_id=asset_id, inspected=raw):
                    candidates[day or ''] = name
            groups = defaultdict(list)
            roles = ('originals', 'records') if regional else (role,)
            for source_role in roles:
                for ref in self.inventory(route.prefix, source_role):
                    if not ref.prefix.endswith('/' + route.slot):
                        continue
                    if source_role == 'originals' and not ref.member.startswith('source.'):
                        continue
                    if regional and not _eligible(ref, (target,), regional):
                        continue
                    if target == OFFICES and regional and ref.metadata.get('captured_on') != regional.isoformat():
                        continue
                    day = ref.metadata.get('issue') or ''
                    groups[day].append(ref)
            if window is not None:
                low, high = window
                if not days:
                    days = {v for v in groups.keys() | candidates.keys() if low <= v <= high}
                    entries = self.listing(target, path, open_window=True, online=online)
                    days.update(e.issue_id for e in entries if e.format == 'xlsx' and low <= e.issue_id <= high)
                    if not days:
                        return
                elif self.discover and (validate or set(days) - groups.keys() - candidates.keys()):
                    self.listing(target, path, open_window=False, online=online)
            if regional and days and self.discover and (validate or set(days) - groups.keys() - candidates.keys()):
                self.listing(target, path, open_window=False, online=online)
            if not days:
                days = {max(groups.keys() | candidates.keys(), default='')}
            for day in sorted(days):
                if day in candidates:
                    self.items.append(Decision(target, day, 'admit', 'originals', path + '/' + candidates[day]))
                elif groups.get(day):
                    refs = groups[day]
                    ref = refs[-1]
                    members = tuple(r for r in refs if (r.role, r.revision, r.build) == (ref.role, ref.revision, ref.build))
                    if role == 'readables':
                        from ._space_sources_dbf import verify_edition
                        verify_edition(space, members, None, dry_run=True)
                    action = 'revalidate' if validate else 'compute' if compute else 'reuse'
                    self.items.append(_known(space, target, day, members, action))
                else:
                    self.items.append(Decision(target, day, 'fetch' if online else 'missing', role, path))
        except _ERRORS as exc:
            self.items.append(Decision(target, '', _problem(exc), role, path, str(exc)[:240]))

    def frank(self, args):
        from .analytical.frank_directory import _families, _FEED
        targets = _families(args.get('expected_families'))
        prefixes = {self.space.routes.resolve(t).prefix for t in targets}
        rows = tuple({'path': item.path.relative_to(self.space.root).as_posix(), 'filename': item.path.name,
                      'size': item.size} for prefix in sorted(prefixes) for item in self.scan(prefix))
        found = {}
        if rows:
            listing = invoke(self.box, 'command.publication.scan', {'index': rows}, _FEED,
                             max_items=args.get('max_files', 1000))['listing']
            for asset in listing.entries:
                if asset.source_id in targets:
                    found[asset.source_id] = asset
        for target in targets:
            if target in found:
                asset = found[target]
                self.items.append(Decision(target, asset.issue_id, 'admit', 'originals', asset.locator))
                continue
            prefix = self.space.routes.resolve(target).prefix
            refs = [r for r in self.inventory(prefix, 'originals') if r.metadata.get('target') == target]
            if refs:
                last = max(refs, key=lambda r: r.metadata.get('issue_order') or ())
                self.items.append(_known(self.space, target, last.metadata['issue'], (last,), 'reuse'))
            else:
                self.items.append(Decision(target, '', 'missing', 'originals', 'originals/' + prefix))

    def regional(self, args):
        from stratbox.actions.products.regional_mart.catalog import sheets_for, targets_for
        from stratbox.actions.products.regional_mart.profile import PROFILE_ID, SHEETS
        from ._regional import _settings
        from ._regional_prepare import _DATED, _issues
        if args.get('snapshot_id'):
            refs = self.space.store.inspect_snapshot(args['snapshot_id'])
            for ref in refs:
                if ref.role in {'originals', 'records'}:
                    self.items.append(_known(self.space, ref.metadata['target'], ref.metadata['issue'], (ref,), 'compute'))
            return
        if args.get('profile') == PROFILE_ID:
            for target in dict.fromkeys(sheet.series_id for sheet in SHEETS):
                self.source(target, manual=True, compute=True)
            return
        settings, as_of, end = _settings(args, {})
        cutoff = as_of if as_of.replace(day=1) == end + timedelta(days=1) else end + timedelta(days=7)
        for target in targets_for(sheets_for(settings['profile'])):
            self.source(target, days=_issues(target, cutoff) if target in _DATED else None, regional=cutoff,
                        manual=args.get('prepare') == 'local', refresh=args.get('prepare') == 'refresh', compute=True)

    def visit(self, plan):
        task, args = plan.task, plan.arguments
        previous = ready(self.space, task, logical(args), preview=True)
        if previous is not None:
            self.items.append(_known(self.space, task, '', previous.product_refs, 'reuse', 'Matching published edition.'))
        elif task == 'cascade.sources.refresh':
            for member in args['members']:
                action, options = self.space._child(member)
                self.visit(self.space.prepare(action, **options))
        elif task == 'universe.integrate':
            for ref in args['refs']:
                self.items.append(_known(self.space, ref.metadata['target'], ref.metadata['issue'], (ref,), 'compute'))
        elif task in {'dbf_csv', 'banking_forms'}:
            self.forms(task, args)
        elif task == 'cbr_originals':
            from .analytical.originals import _selection
            for target in _selection(self.box, args.get('source_ids')).source_ids:
                self.source(target, archiver=True)
        elif task == 'regional_mart':
            self.regional(args)
        elif task == 'kep2':
            self.source('rosstat.short_term_indicators', days={str(args['issue'])} if args.get('issue') else None,
                        manual=True, compute=True)
        elif task == 'frank_rg':
            self.frank(args)
        elif task in {'escrow_history', 'industry_apk'}:
            from .analytical.industry import SOURCES
            from .analytical.escrow import SOURCE
            families = {'escrow': SOURCE} if task == 'escrow_history' else {k: SOURCES[k] for k in args.get('series', SOURCES)}
            for family, target in families.items():
                issues = args.get('issues') or ()
                if isinstance(issues, dict):
                    issues = issues.get(family, ())
                first = args.get('date_from', '2019-02-01' if task == 'industry_apk' else None)
                self.source(target, days=set(map(str, issues)), compute=True,
                            window=(str(first or ''), str(args.get('date_to') or '9999-12-31')))
        else:
            from .space import _REFRESH
            self.source(args['target'], days={str(args['issue'])} if args.get('issue') else None,
                        compute=task in _REFRESH, asset_id=args.get('asset_id'),
                        representation='readables' if task == 'operation.dbf.export_csv' else args.get('representation'),
                        material=args.get('material') is not None)


def review(space, plan, *, discover):
    if discover and monotonic() >= space._index_until:
        space._index_pool.clear()
    with space.box() as box:
        scan = _Review(space, box, discover)
        scan.visit(plan)
    if discover and space._index_pool and monotonic() >= space._index_until:
        space._index_until = monotonic() + 60
    return SpaceReview(plan, tuple(scan.items), scan.closed)
