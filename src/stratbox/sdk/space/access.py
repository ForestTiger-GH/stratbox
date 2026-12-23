"""Managed inventory, delivery paths and verified reads."""
from __future__ import annotations
from datetime import datetime
import re
from stratbox.shared.data.space.publication import folder as source_folder
from stratbox.shared.data.space.layout import SOURCE_ROLES, coordinate
from stratbox.shared.data.space.refs import FileRef
from stratbox.sdk.space.intake.recognition import identify, issue_key, partition
from stratbox.sdk.space.intake.candidates import CandidateAccess
from stratbox.sdk.space.execution.publication import PublicationAccess


class TransferAccess:
    def folder(self, path):
        from stratbox.sdk.space.results.selection import folder
        with self._gate:
            self._check()
            return folder(self, path)

    def freeze(self, selection, **options):
        """Freeze an exact, folder, edition, replay or query selection by value."""
        from stratbox.sdk.space.results.selection import freeze
        with self._gate:
            self._check()
            return freeze(self, selection, **options)

    def offer(self, selection, **options):
        """Open an independent, bounded host lease for files or a temporary ZIP."""
        from stratbox.sdk.space.results.export import offer
        self._check()
        return offer(self, selection, **options)

    def export_files(self, selection, **options):
        from stratbox.sdk.space.results.export import export_files
        self._check()
        return export_files(self, selection, **options)

    def export_zip(self, selection, **options):
        from stratbox.sdk.space.results.export import export_zip
        self._check()
        return export_zip(self, selection, **options)

    def transfer_plan(self, destination, **options):
        """Read a verified, durable handoff plan by journal and attempt ID."""
        from stratbox.sdk.space.results.handoff import load_plan
        self._check()
        return load_plan(self, destination, **options)

    def resume_transfer(self, destination, **options):
        """Reconcile first and send only proven outstanding members of a pinned plan."""
        from stratbox.sdk.space.results.handoff import resume
        self._check()
        return resume(self, destination, **options)

    def reconcile_transfer(self, destination, **options):
        from stratbox.sdk.space.results.handoff import reconcile
        self._check()
        return reconcile(self, destination, **options)

    def clean_transfers(self, *, scratch=None):
        """Reclaim expired staging only after checking owner and lease locks."""
        from stratbox.sdk.space.results.scratch import sweep
        self._check()
        return sweep(self.root, self.space_id, scratch=scratch)


class SpaceAccess(CandidateAccess, PublicationAccess, TransferAccess):
    def incoming(self, target, issue=None, *, asset_id=None, create=True):
        """Prepare just this drop location, or preview it without creating directories."""
        self._check()
        issue = issue_key(issue)
        if (issue and target.startswith('cbr.reporting_forms.')
                and re.fullmatch(r'[0-9]{4}-[0-9]{2}-[0-9]{2}', issue)):
            # Form carriers already encode the full reporting date.
            issue = datetime.fromisoformat(issue).strftime('%Y')
        if asset_id is None:
            prefixes = {source_folder(self.routes, r) for r in self.routes.entries if r.target == target}
            if len(prefixes) == 1:
                return self.store.incoming(prefixes.pop(), issue=issue, create=create)
        route = self.routes.resolve(target, asset_id)
        return self.store.incoming(source_folder(self.routes, route), issue=issue, create=create)

    def inventory(self, target, *, role='originals', issue=None, asset_id=None):
        """Chronological members of a registered physical source, including prior builds."""
        self._check()
        route = self.routes.resolve(target, asset_id)
        if role not in SOURCE_ROLES:
            raise ValueError('Expected a source role.')
        day = issue_key(issue)
        # Narrow the SQLite range before constructing references. Office
        # archives may use calendar days as well as native capture instants.
        prefix = route.prefix
        if route.partition == "rolling" or (day and route.partition != "capture"):
            try:
                prefix = "/".join((route.prefix, partition(route, day), route.slot))
            except ValueError:
                return ()
        return tuple(r for r in self.store.list(role, prefix)
                     if (r.prefix.endswith('/' + route.slot) or role == 'records'
                         and '/'+route.slot+'/profiles/' in r.prefix
                         and r.metadata.get('target') == target and r.metadata.get('asset_id') == route.asset_id)
                     and (day is None or r.metadata['issue'] == day
                          or (day == 'rolling' and route.partition == 'rolling' and not r.metadata['issue'])))

    def retain_records(self, *, profile, selection, dataset=None, group=None, asset_id=None,
                       expected_generation='', purpose='source'):
        """Publish a validated table or a sealed group. The empty generation is create-only."""
        from stratbox.sdk.space.acquisition.groups import retain
        self._check()
        with self._gate:
            return retain(self, profile=profile, selection=selection, dataset=dataset, group=group,
                      asset_id=asset_id, expected_generation=expected_generation, purpose=purpose)

    def open_records(self, reference, *, profile=None, selection=None, purpose='source'):
        """Read verified rows, or supply profile and selection for a qualified dataset."""
        from stratbox.sdk.space.acquisition.groups import reopen
        self._check()
        return reopen(self, reference, profile, selection, purpose)

    def transcribe(self, target, issue=None, **options):
        """Generate a draft using a configured local provider and explicit profile."""
        from stratbox.sdk.space.acquisition.transcription import generate
        self._check()
        with self._gate:
            return generate(self, target, issue, **options)

    def retain_readable(self, publication, *, claim, review):
        """Store an independently reviewed transcription without retaining its source."""
        from stratbox.sdk.space.acquisition.transcription import retain
        self._check()
        with self._gate:
            return retain(self, publication, claim, review)

    def open_readable(self, reference):
        """Reopen a reviewed rendition without its provider, network or original."""
        from stratbox.sdk.space.acquisition.transcription import reopen
        self._check()
        return reopen(self, reference)

    def open_original(self, target, issue=None, **options):
        """Read a pinned original or select the registered local occurrence."""
        from stratbox.sdk.space.acquisition.sources import open_original
        return open_original(self, target, issue, **options)

    def retain_original(self, target, issue=None, **options):
        """Publish an already supplied material under the managed naming profile."""
        from stratbox.sdk.space.acquisition.sources import retain_original
        with self._gate:
            return retain_original(self, target, issue, **options)

    def process_original(self, target, issue=None, **options):
        """Share a carrier between interpretation and independently requested retention."""
        from stratbox.sdk.space.execution.series import process_original
        with self._gate:
            return process_original(self, target, issue, **options)

    def inspect_inventory(self, target, *, issues=(), roles=('originals', 'records'), asset_id=None,
                          profile='', selection='', table='', edition='', purpose='source', verify=False, limit=256, cursor='',
                          processing=None):
        """Return a local evidence cut without creating folders, repairing files or contacting publishers."""
        from stratbox.shared.data.space.inventory import InventoryCandidate
        from stratbox.sdk.space.acquisition.sources import invoke

        self._check()
        route = self.routes.resolve(target, asset_id)
        if isinstance(issues, str) or isinstance(roles, str) or type(verify) is not bool:
            raise ValueError('inventory.invalid_query')
        roles = tuple(roles)
        issues = tuple(issue_key(value) for value in issues)
        if set(roles) - set(SOURCE_ROLES) or not roles or len(roles) > len(SOURCE_ROLES) or len(issues) > 4096:
            raise ValueError('inventory.invalid_query')
        candidates = []
        for role in roles:
            for ref in self.inventory(target, role=role, asset_id=route.asset_id):
                meta = ref.metadata
                day = meta.get('issue', '')
                if not day and route.partition == 'rolling' and 'rolling' in issues:
                    day = 'rolling'
                if issues and day not in issues:
                    continue
                if role == 'originals' and meta.get('target') != target:
                    owner = self.routes.resolve(meta.get('target'), route.asset_id, purpose='originals')
                    if (owner.prefix, owner.slot, owner.publication_id, owner.partition) != (
                            route.prefix, route.slot, route.publication_id, route.partition):
                        raise ValueError('inventory.scope_conflict')
                elif meta.get('target') != target:
                    continue
                if meta.get('asset_id', route.asset_id) != route.asset_id:
                    raise ValueError('inventory.scope_conflict')
                try:
                    state = self.store.probe(ref) if verify else 'indexed'
                except PermissionError:
                    state = 'inaccessible'
                candidates.append(InventoryCandidate(
                    target, route.asset_id, day, role, ref.key, ref.sha256, ref.size, state,
                    meta.get('profile_id', meta.get('schema', '')), meta.get('selection_id', ''),
                    meta.get('descriptor', {}).get('table', ''),
                    ref.sha256 if role == 'originals' else meta.get('descriptor', {}).get('edition', '')))
                if len(candidates) > 100_000:
                    raise ValueError('space.inventory_limit')
        query = dict(target=target, asset=route.asset_id, issues=issues, roles=roles, profile=profile,
                     selection=selection, table=table, edition=edition, purpose=purpose, closed=True, limit=limit, cursor=cursor)
        options = {} if processing is None else dict(processing)
        if {'candidates', 'query'} & options.keys():
            raise ValueError('inventory.scope_conflict')
        with self.box() as box:
            return invoke(box, 'operation.inventory.inspect',
                          dict(options, candidates=tuple(candidates), query=query))

    def resolve(self, target, role='originals', issue=None, *, asset_id=None, table=None,
                member=None, revision=None, build=None, snapshot_id=None,
                profile=None, selection=None, edition=None):
        """Pick one member within one edition. A missing table never falls back to an older build."""
        self._check()
        refs = self.inventory(target, role=role, issue=issue, asset_id=asset_id)
        if edition is not None:
            refs = tuple(r for r in refs if (r.metadata.get('descriptor', {}).get('edition')
                         if role == 'records' else r.sha256) == edition)
        if profile is not None or selection is not None:
            if role != 'records' or not profile or not selection:
                raise ValueError('records.selection_mismatch')
            if (edition is None and revision is None and build is None and snapshot_id is None
                    and table is not None):
                # Determine the edition before filtering by the requested role.
                # A partial correction must not resurrect one superseded tab.
                latest = {}
                for ref in refs:
                    meta = ref.metadata
                    if meta.get('known_at') and meta.get('selection_id') == selection and meta.get('descriptor'):
                        latest[meta['issue']] = meta['descriptor']['edition']
                refs = tuple(r for r in refs if r.metadata.get('issue') not in latest or
                             r.metadata.get('descriptor', {}).get('edition') == latest[r.metadata['issue']])
            version = getattr(profile, 'identity', None)
            if isinstance(profile, str) and profile in self._catalog.statistics.record_profiles:
                version = self._catalog.statistics.record_profiles[profile].identity
            refs = tuple(r for r in refs if r.metadata.get('profile_id') == getattr(profile, 'id', profile)
                         and (version is None or r.metadata['descriptor']['profile_identity'] == version)
                         and r.metadata.get('selection_id') == selection
                         and (table is None or r.metadata['descriptor']['table'] == table))
            if len({r.metadata['descriptor']['table'] for r in refs}) > 1:
                raise ValueError('records.table_required')
            if len({r.metadata['descriptor']['profile_identity'] for r in refs}) > 1:
                raise ValueError('records.profile_version_required')
            table = None
        elif role == 'records':
            refs = tuple(r for r in refs if 'group_identity' not in r.metadata)
        if snapshot_id is not None:
            allowed = {ref.key for ref in self.store.load_snapshot(snapshot_id)}
            refs = tuple(r for r in refs if r.key in allowed)
        candidates = [r for r in refs if (revision is None or r.revision == revision)
                      and (build is None or r.build == build)]
        if candidates:
            route = self.routes.resolve(target, asset_id)
            # Revision numbers identify bytes. A repeated delivery can put
            # earlier bytes back in force without changing a pinned selection.
            order = (self.store.delivery_order(candidates)
                     if snapshot_id is None and revision is None else {})

            def precedence(r):
                return (r.metadata['issue'] if route.partition in {'day','month','year','quarter','capture'}
                        else '', order.get(r.key, 0), r.revision, r.build)
            head = max(reversed(candidates), key=precedence)
            matches = [r for r in candidates if (r.prefix, r.revision, r.build) ==
                       (head.prefix, head.revision, head.build)
                       and (table is None or r.member.split('/')[0] == table)
                       and (member is None or r.member == member)]
            if role == 'originals' and member is None and table is None:
                # A source container and independently retained extracted
                # members can share the same source revision.
                matches = [r for r in matches if r.member.startswith('source.')]
            if len(matches) > 1:
                raise ValueError(f'selection.member_required: {target} {role}')
            if matches:
                return matches[0]
        if profile is not None:
            raise FileNotFoundError('records.no_qualified_occurrence')
        raise FileNotFoundError(f'{role}: {target} {issue or ""} {member or table or ""} '
                                f'({self.incoming(target, asset_id=asset_id, create=False)})')

    def read(self, ref_or_target, **selection):
        self._check()
        if isinstance(ref_or_target, FileRef):
            if selection:
                raise ValueError('A pinned reference cannot be reselected.')
            return self.store.read(ref_or_target)
        return self.store.read(self.resolve(ref_or_target, **selection))

    def audit_observations(self, *, apply=False):
        """Inspect missing publication proofs. Repair only from verified journal entries."""
        from stratbox.sdk.space.acquisition.retention import audit
        if type(apply) is not bool:
            raise ValueError('apply must be a boolean.')
        with self._gate:
            self._check()
            return audit(self, apply=apply)

    def audit_layout(self):
        """Read-only inventory of managed and unregistered files in the four public layers."""
        from stratbox.sdk.space.layout.audit import audit
        with self._gate:
            self._check()
            return audit(self)

    def migrate_layout(self, *, apply=False):
        """Review registered legacy paths. Only apply a fully verified plan on explicit request."""
        from stratbox.sdk.space.layout.audit import migration
        with self._gate:
            self._check()
            return migration(self, apply=apply)

    def open_edition(self, target, scope, edition=None):
        self._check()
        prefix = self.routes.products[target] + '/' + coordinate(scope)
        found = [r for r in self.store.list('wiki', prefix) if r.prefix == prefix
                 and (edition is None or r.build == edition)]
        if not found:
            raise FileNotFoundError(prefix)
        refs = tuple(r for r in found if r.build == found[-1].build)
        from stratbox.actions.products.regional_mart.contracts import PERIOD_PROFILES
        if target == 'regional_mart' and scope.removesuffix('-partial') in PERIOD_PROFILES:
            from stratbox.actions.products.regional_mart.periods.publication import check_edition
            check_edition(self.store, refs)
        for ref in refs:
            self.store.path(ref)
        return refs

    @classmethod
    def read_only(cls, root, *, snapshot=None):
        """Open an idle, consistent data space without writer bootstrap or repair."""
        from stratbox.sdk.space.results.reader import TransferReader
        return TransferReader(root, snapshot=snapshot)

    def density_model(self, **options):
        from stratbox.sdk.space.comparison import density_model
        self._check()
        return density_model(self, **options)
