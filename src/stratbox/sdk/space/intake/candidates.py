"""Inspect and admit exact managed publication candidates."""
from __future__ import annotations
from collections import defaultdict
from hashlib import sha256
import re
from stratbox.shared.data.space.publication import folder as source_folder
from stratbox.sdk.space.intake.recognition import attachment_rule, identify, issue_key, kep_workbook, native_issue, scan


class CandidateAccess:
    def inspect(self, target, *, issue=None, asset_id=None, max_files=10000):
        """Candidates only. Inspection cannot change a publication decision."""
        self._check()
        route = self.routes.resolve(target, asset_id)
        return self._scan_collection(route.prefix, issue=issue_key(issue), max_files=max_files)

    def _scan_collection(self, prefix, **options):
        roots = {source_folder(self.routes, route) for route in self.routes.by_prefix[prefix]}
        items = []
        for directory in sorted(roots):
            folder = self.store.incoming(directory, create=False)
            if folder.exists():
                items.extend(item for item in scan(folder, domain=directory.count('/') == 2, **options)
                             if not self.store.is_projection(item.path, item.stamp))
                if len(items) > options.get('max_files', 10000):
                    raise ValueError('intake.limit: incomplete inventory')
        return tuple(items)

    def candidates(self, target, *, issue=None, asset_id=None):
        """Identify exact, stable copies. Conflicting revisions require explicit selection."""
        return self._candidates(target, issue=issue, asset_id=asset_id)

    def _candidates(self, target, *, issue=None, asset_id=None, inspected=None, with_path=False, locators=False, originals=None):
        from stratbox.sdk.space.acquisition.sources import matches_publisher
        route = self.routes.resolve(target, asset_id)
        day = issue_key(issue)
        candidates = defaultdict(dict)
        slots = {r.slot for r in self.routes.by_prefix[route.prefix]}
        inspected_bytes = 0
        kept_inputs = None
        if inspected is None:
            inspected = self.inspect(target, issue=day, asset_id=asset_id)
        directory = source_folder(self.routes, route)
        root = self.store.incoming(directory, create=False)
        siblings = {self.store.incoming(source_folder(self.routes, entry), create=False)
                    for entry in self.routes.by_prefix[route.prefix]} - {root}
        for item in inspected:
            if (not item.path.is_relative_to(root) or
                    any(p.is_relative_to(root) and item.path.is_relative_to(p) for p in siblings)):
                if any(item.path.is_relative_to(p) for p in siblings):
                    continue
                raise ValueError("An inspected file belongs to another collection.")
            if day is not None and item.declared is not None and item.declared != day:
                continue
            suffix = item.path.suffix[1:].lower()
            if route.formats and suffix not in route.formats:
                continue
            attachment = attachment_rule(self._catalog, route, item.path.name)
            if attachment and attachment.source_id != target:
                continue
            if (len(slots) > 1 or directory.count('/') == 2) and not attachment and not route.slot.startswith('form-0409'):
                # A collection with multiple eligible workbooks needs positive evidence.
                allowed = {route.slot, route.asset_id, *route.aliases} - {'main'}
                if (item.path.stem.lower().replace('_', '-') not in allowed
                        and not native_issue(route, item.path.name)
                        and not (route.partition == 'capture' and re.fullmatch(
                            r'c[0-9]{8}t[0-9]{6}(?:-[0-9]{6})?z', item.path.stem, re.I))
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
                refs = self.inventory(target, asset_id=asset_id) if originals is None else originals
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
            if locators:
                yield key, item, digest
                continue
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
