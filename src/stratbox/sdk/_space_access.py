"""Physical publication binding, exact role reads and manual intake."""
from __future__ import annotations

from collections import defaultdict
from datetime import datetime, timezone
from hashlib import sha256
from pathlib import Path
import re

from stratbox.shared.data.space.layout import SOURCE_ROLES, coordinate, relative_path
from stratbox.shared.data.space.refs import FileRef
from ._space_intake import attachment_rule, identify, issue_key, kep_workbook, native_issue, partition, scan
from ._space_naming import ProductAliases, readable_names, record_names
from .analytical._run_state import request_digest


class SpaceAccess:
    def incoming(self, target, issue=None, *, asset_id=None, create=True):
        """Prepare just this drop location, or preview it without creating directories."""
        self._check()
        issue = issue_key(issue)
        if (issue and target.startswith('cbr.reporting_forms.')
                and re.fullmatch(r'[0-9]{4}-[0-9]{2}-[0-9]{2}', issue)):
            # Form carriers already encode the full reporting date.
            issue = datetime.fromisoformat(issue).strftime('%Y')
        if asset_id is None:
            prefixes = {r.prefix for r in self.routes.entries if r.target == target}
            if len(prefixes) == 1:
                return self.store.incoming(prefixes.pop(), issue=issue, create=create)
        route = self.routes.resolve(target, asset_id)
        return self.store.incoming(route.prefix, issue=issue, create=create)

    def inspect(self, target, *, issue=None, asset_id=None, max_files=10000):
        """Candidates only. Inspection cannot change a publication decision."""
        self._check()
        route = self.routes.resolve(target, asset_id)
        return self._scan_collection(route.prefix, issue=issue_key(issue), max_files=max_files)

    def _scan_collection(self, prefix, **options):
        folder = self.store.incoming(prefix, create=False)
        if not folder.exists():
            return ()
        return tuple(item for item in scan(folder, **options)
                     if not self.store.is_projection(item.path, item.stamp))

    def candidates(self, target, *, issue=None, asset_id=None):
        """Identify exact, stable copies. Conflicting revisions require explicit selection."""
        return self._candidates(target, issue=issue, asset_id=asset_id)

    def _candidates(self, target, *, issue=None, asset_id=None, inspected=None, with_path=False):
        from ._space_sources import matches_publisher
        route = self.routes.resolve(target, asset_id)
        day = issue_key(issue)
        candidates = defaultdict(dict)
        slots = {r.slot for r in self.routes.by_prefix[route.prefix]}
        inspected_bytes = 0
        kept_inputs = None
        if inspected is None:
            inspected = self.inspect(target, issue=day, asset_id=asset_id)
        root = self.store.incoming(route.prefix, create=False)
        for item in inspected:
            if not item.path.is_relative_to(root):
                raise ValueError("An inspected file belongs to another collection.")
            if day is not None and item.declared is not None and item.declared != day:
                continue
            suffix = item.path.suffix[1:].lower()
            if route.formats and suffix not in route.formats:
                continue
            attachment = attachment_rule(self._catalog, route, item.path.name)
            if attachment and attachment.source_id != target:
                continue
            if len(slots) > 1 and not attachment and not route.slot.startswith('form-0409'):
                # A collection with multiple eligible workbooks needs positive evidence.
                allowed = {route.slot, route.asset_id, *route.aliases} - {'main'}
                if (item.path.stem.lower().replace('_', '-') not in allowed
                        and not native_issue(route, item.path.name)
                        and not matches_publisher(self._catalog, route, item.path.name)
                        and not (route.slot == 'main-workbook' and (
                            re.fullmatch(r'[0-9]{4}-[0-9]{2}', item.path.stem)
                            or kep_workbook(route, item.path.stem)))):
                    continue
            inspected_bytes += item.size
            if inspected_bytes > 16 * 1024**3:
                raise ValueError('intake.limit: narrow the issue selection')
            data = item.bytes()
            digest = sha256(data).hexdigest()
            # A renamed manual upload stays on disk. A later query cannot turn
            # those unchanged bytes into a different release.
            if kept_inputs is None:
                kept_inputs = {}
                refs = self.inventory(target, asset_id=asset_id)
                order = self.store.delivery_order(refs)
                for ref in sorted(refs, key=lambda x: order.get(x.key, 0)):
                    filename = ref.metadata.get('filename')
                    if (filename and ref.member.startswith('source.')
                            and ref.metadata.get('naming_method', 'original') != 'original'):
                        kept_inputs[filename, ref.metadata['issue']] = ref.sha256
                        kept_inputs[filename, None] = ref.sha256
            if kept_inputs.get((item.path.name, item.declared)) == digest:
                continue
            found = identify(route, item, data, requested=day, attachment=attachment)
            if found is not None:
                candidates[found][digest] = item
        for key in sorted(candidates):
            options = candidates[key]
            if len(options) != 1:
                names = ', '.join(item.path.name for item in options.values())
                raise ValueError(f'selection.ambiguous_revision: {target} {key}: {names}')
        # Reopen only the selected inputs, one at a time. Reject replacement
        # between identification and publication, even at the same path.
        for key in sorted(candidates):
            digest, item = next(iter(candidates[key].items()))
            data = item.bytes()
            if sha256(data).hexdigest() != digest:
                raise ValueError('intake.pending')
            yield key, (item.path.relative_to(self.root).as_posix() if with_path else item.path.name), data

    def admit(self, target, *, issue=None, asset_id=None):
        """Accept manual originals. The source issue is not inferred from a search query."""
        return self._admit(target, issue=issue, asset_id=asset_id)

    def _admit(self, target, *, issue=None, asset_id=None, inspected=None):
        """Share a scan within one collection. Each selected file is still reopened and verified."""
        self._check()
        refs = []
        for day, filename, data in self._candidates(target, issue=issue, asset_id=asset_id, inspected=inspected):
            refs.extend(self.capture(target, day, data, asset_id=asset_id, filename=filename,
                                     metadata={'channel': 'incoming'}))
        return tuple(refs)

    def capture(self, target, issue, payload=None, *, asset_id=None, filename=None,
                metadata=None, role='originals', members=None, parent=None, basis=None):
        """Publish one verified representation. The receipt is returned before downstream work."""
        self._check()
        route = self.routes.resolve(target, asset_id)
        if role not in SOURCE_ROLES or (members is None) == (payload is None):
            raise ValueError('Specify one source representation or one complete member mapping.')
        day = issue_key(issue) or ''
        info = dict(metadata or {})
        if (role == 'records' and target == 'cbr.service_network.bank_offices'
                and info.get('schema') == 'regional-archive.v1' and info.get('date_basis') == 'archive'):
            # A supplied archive date is not a UTC capture instant.
            from dataclasses import replace
            route = replace(route, partition='day')
        key = '/'.join((route.prefix, partition(route, day), route.slot))
        for field in ('original_names', 'record_names', 'readable_names', 'naming_method'):
            info.pop(field, None)
        if role != 'originals':
            info.pop('member_filenames', None)
        if role == 'records':
            from ._space_sources_tables import record_table
            primary_table = record_table(target)
        if parent is not None:
            if parent.prefix != key or parent.metadata.get('issue') != day:
                raise ValueError('Parent refers to a different source revision.')
            self.store.path(parent)
            info.setdefault('source_sha256', parent.metadata.get('source_sha256', parent.sha256))
        if filename is not None:
            relative_path(filename)
            if '/' in filename:
                raise ValueError('Only a filename may be supplied as publication metadata.')
        if payload is not None:
            filename = filename or (payload.name if isinstance(payload, Path) else None)
            ext = Path(filename or '').suffix[1:].lower() or info.get('format', '')
            if not ext and len(route.formats) == 1:
                ext = route.formats[0]
            if not re.fullmatch('[a-z0-9]{1,12}', ext):
                raise ValueError('A carrier extension is required.')
            if role == 'originals':
                if ext == 'htm' and 'html' in route.formats:
                    ext = 'html'
                if route.formats and ext not in route.formats:
                    raise ValueError(f'Unsupported carrier for {target}: {ext}')
                member = 'source.' + ext
            elif role == 'records':
                member = coordinate(info.get('table', primary_table)) + '/part-0001.' + ext
            else:
                member = 'publication.' + ext
            members = {member: payload}
            if isinstance(payload, bytes) and role == 'originals':
                info.setdefault('source_sha256', sha256(payload).hexdigest())
        if filename:
            info['filename'] = filename
        display = None
        if role == 'originals':
            # Store a leaf name separately from the immutable revision key.
            names = {}
            for member in members:
                if member.startswith('source.') and '/' not in member:
                    leaf = info.get('filename') or (route.slot + Path(member).suffix)
                    if '/' in relative_path(leaf) or leaf.startswith('.'):
                        raise ValueError('Expected a portable publisher filename.')
                    leaf, method = self._naming.carrier(route, day, leaf)
                    if method != 'original':
                        info['naming_method'] = method
                else:
                    leaf = info.get('member_filenames', {}).get(member, Path(member).name)
                if '/' in relative_path(leaf) or leaf.startswith('.'):
                    raise ValueError('Expected a portable publisher filename.')
                names[member] = leaf
            if self.extracted_naming == 'dated':
                extracted = [key for key in members if key.startswith('members/') and key.lower().endswith('.dbf')]
                names.update(readable_names(route, day, extracted, extracted=info.get('member_filenames', {})))
            info['original_names'] = names
        elif role == 'readables':
            display = readable_names(route, day, members)
        elif role == 'records':
            info['record_names'] = record_names(self.routes, route, day, members, primary_table)
        info.update(target=target, publication_id=route.publication_id, asset_id=route.asset_id,
                    issue=day, issue_id=day, slot=route.slot)
        info.setdefault('received_at', datetime.now(timezone.utc).isoformat())
        stable = {k: v for k, v in info.items() if k not in {
            'received_at', 'filename', 'channel', 'run_id', 'source_path', 'member_sha256'}}
        identity = request_digest([key, role, day, basis, parent.key if parent else None, stable])
        return self.store.publish(role, key, members, metadata=info, basis=identity, parent=parent, display=display)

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
                     if r.prefix.endswith('/' + route.slot)
                     and (day is None or r.metadata['issue'] == day))

    def resolve(self, target, role='originals', issue=None, *, asset_id=None, table=None,
                member=None, revision=None, build=None, snapshot_id=None):
        """Pick one member within one edition. A missing table never falls back to an older build."""
        self._check()
        refs = self.inventory(target, role=role, issue=issue, asset_id=asset_id)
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
        raise FileNotFoundError(f'{role}: {target} {issue or ""} {member or table or ""} '
                                f'({self.incoming(target, asset_id=asset_id, create=False)})')

    def read(self, ref_or_target, **selection):
        self._check()
        if isinstance(ref_or_target, FileRef):
            if selection:
                raise ValueError('A pinned reference cannot be reselected.')
            return self.store.read(ref_or_target)
        return self.store.read(self.resolve(ref_or_target, **selection))

    def audit_layout(self):
        """Read-only inventory of managed and unregistered files in the four public layers."""
        from ._space_layout import audit
        with self._gate:
            self._check()
            return audit(self)

    def migrate_layout(self, *, apply=False):
        """Review registered legacy paths. Only apply a fully verified plan on explicit request."""
        from ._space_layout import migration
        with self._gate:
            self._check()
            return migration(self, apply=apply)

    def publish_product(self, target, scope, members, *, parents=(), metadata=None):
        self._check()
        slug = self.routes.products[target]
        label = coordinate(scope).removesuffix('-partial')
        if ('/' in label or label in {'incoming', 'rolling', 'partial', 'issues', 'deliveries'}
                or re.fullmatch(r'[reb][0-9]{6,}', label)):
            raise ValueError('Expected one non-reserved product scope token.')
        info = dict(metadata or {})
        limited = info.get('status') == 'partial' or info.get('coverage') in ('partial', 'unknown')
        if limited and not scope.endswith('-partial'):
            scope += '-partial'
        info.update(target=target, scope=scope)
        if slug == 'regional-mart' and scope.removesuffix('-partial') in {'ru-core', 'ru-macro'}:
            from ._regional_publication import identities
            info['member_sha256'] = identities(members, scope, info)
        if parents:
            info['inputs'] = self.store.snapshot(tuple(parents), metadata={'target': target, 'scope': scope})
        with self._gate:
            aliases = ProductAliases(self.store.list('wiki', slug))
            display = aliases.names(slug, scope, members, issue=info.get('issue'))
            return self.store.publish('wiki', slug + '/' + scope, members, metadata=info,
                                      basis=request_digest(info), display=display)

    def open_edition(self, target, scope, edition=None):
        self._check()
        prefix = self.routes.products[target] + '/' + coordinate(scope)
        found = [r for r in self.store.list('wiki', prefix) if r.prefix == prefix
                 and (edition is None or r.build == edition)]
        if not found:
            raise FileNotFoundError(prefix)
        refs = tuple(r for r in found if r.build == found[-1].build)
        for ref in refs:
            self.store.path(ref)
        return refs

    def folder(self, path):
        from ._space_export import folder
        self._check()
        return folder(self, path)

    def export_zip(self, selection, **options):
        from ._space_export import export_zip
        self._check()
        return export_zip(self, selection, **options)
