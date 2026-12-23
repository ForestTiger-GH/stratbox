"""Offline reconciliation of one old publisher folder against the managed inventory."""
from __future__ import annotations

from collections import defaultdict
from dataclasses import asdict, dataclass, replace
from hashlib import sha256
from pathlib import Path
import re

from stratbox.shared.data.space.layout import relative_path
from stratbox.sdk.space.intake.recognition import attachment_rule, identify, issue_key
from stratbox.sdk.space.results.receipts import receipt
from stratbox.sdk.space.intake.tree import _tree


@dataclass(frozen=True)
class ImportItem:
    name: str
    size: int
    sha256: str
    issue: str | None
    status: str


@dataclass(frozen=True)
class ImportPlan:
    binding: str
    target: str
    asset_id: str | None
    source: Path
    issues: tuple
    items: tuple[ImportItem, ...]
    paths: tuple[str, ...] | None = None

    @property
    def unresolved(self):
        return tuple(item for item in self.items if item.status not in {'new', 'known', 'duplicate'})


def _classify(catalog, route, item, name, declared):
    path = item.path
    suffix = path.suffix[1:].lower()
    skipped = (path.name.startswith(('.', '~$')) or suffix in ('part', 'tmp', 'crdownload')
               or route.formats and suffix not in route.formats)
    if skipped or item.size > 256 * 1024**2:
        return ImportItem(name, item.size, '', None, 'unsupported' if skipped else 'too_large')
    data = item.bytes()
    digest = sha256(data).hexdigest()
    if declared is None and '/' in name and re.fullmatch(
            r'[0-9]{4}(?:-[0-9]{2}(?:-[0-9]{2})?|-q[1-4])?', path.parent.name):
        declared = path.parent.name
    try:
        issue = identify(route, replace(item, declared=declared), data,
                         attachment=attachment_rule(catalog, route, path.name))
    except (ValueError, KeyError, TypeError, OverflowError):
        return ImportItem(name, item.size, digest, declared, 'invalid_or_undated')
    return ImportItem(name, item.size, digest, issue, 'candidate' if issue is not None else 'unmatched')


def _preview(space, target, folder, asset_id, issues, paths=None):
    space._check()
    route = space.routes.resolve(target, asset_id)
    folder = Path(folder).absolute()
    if (folder.resolve(strict=True) != folder or folder.is_relative_to(space.root)
            or space.root.is_relative_to(folder) or not folder.is_dir()):
        raise ValueError('import.separate_directory_required')
    supplied = {relative_path(k): issue_key(v) for k, v in (issues or {}).items()}
    sources = dict(_tree(folder))
    if paths is not None:
        paths = tuple(sorted({relative_path(name) for name in paths}))
        if not paths or set(paths) - sources.keys():
            raise ValueError('import.inventory_mismatch')
        sources = {name: sources[name] for name in paths}
    if not sources or supplied.keys() - sources.keys():
        raise ValueError('import.inventory_mismatch')
    available = defaultdict(set)
    for ref in space.inventory(target, asset_id=asset_id):
        if ref.member.startswith('source.'):
            available[ref.metadata['issue']].add(ref.sha256)
    items = [_classify(space._catalog, route, item, name, supplied.get(name)) for name, item in sorted(sources.items())]
    versions = defaultdict(set)
    for item in items:
        if item.status == 'candidate':
            versions[item.issue].add(item.sha256)
    accepted = set()
    for i, item in enumerate(items):
        if item.status != 'candidate':
            continue
        if len(versions[item.issue]) > 1:
            status = 'ambiguous'
        elif item.issue in accepted:
            status = 'duplicate'
        elif item.sha256 in available[item.issue]:
            status = 'known'
        elif available[item.issue]:
            status = 'different_revision'
        else:
            status = 'new'
        items[i] = replace(item, status=status)
        accepted.add(item.issue)
    return ImportPlan(space._binding, target, asset_id, folder, tuple(sorted(supplied.items())),
                      tuple(items), paths), sources


class SpaceImports:
    def migrate_dbf_technical(self, refs, *, policy=None, apply=False):
        """Verify one legacy DBF edition. Copy to technical storage only on request."""
        from stratbox.sdk.space.acquisition.dbf import verify_edition, verified_technical
        from stratbox.shared.data.codecs.identity import fingerprint
        with self._gate:
            self._check()
            selected = tuple(refs)
            if (type(apply) is not bool or not selected
                    or any(r.role != 'readables' for r in selected)
                    or not self.store.check_members(selected)):
                raise ValueError('dbf.import_incomplete_issue')
            old = verify_edition(self, selected, policy, dry_run=True, _role="readables")
            if not old:
                raise ValueError('dbf.import_incompatible_policy')
            meta = dict(old[0].metadata)
            asset, day = meta['asset_id'], meta['issue']
            hashes = {ref.member: ref.sha256 for ref in old}
            existing = verified_technical(self, asset[-3:], day, policy, dry_run=True)
            if existing and {r.member: r.sha256 for r in existing} != hashes:
                raise ValueError('dbf.import_different_revision')
            if not apply or existing:
                return existing or old
            meta.update(member_sha256=hashes, dbf_inventory=fingerprint(hashes))
            return self.capture(meta['target'], day, asset_id=asset, role='technical',
                                members={r.member: self.store.path(r) for r in old},
                                metadata=meta, basis=meta['dbf_inventory'])

    def import_dbf_technical(self, folder):
        """Check technical pairs against a collection report before adopting complete issues."""
        from stratbox.sdk.space.intake.dbf import import_technical
        with self._gate:
            return import_technical(self, folder)

    def plan_import(self, target, directory, *, asset_id=None, issues=None, paths=None):
        """Inspect a separate single-target legacy tree without publishing or touching its files."""
        with self._gate:
            return _preview(self, target, directory, asset_id, issues, paths)[0]

    def import_originals(self, plan, *, allow_partial=False):
        """Reconcile the plan again before the first write. Leave conflicting input unclaimed."""
        with self._gate:
            if not isinstance(plan, ImportPlan) or plan.binding != self._binding:
                raise ValueError('import.binding_changed')
            current, files = _preview(self, plan.target, plan.source, plan.asset_id, dict(plan.issues), plan.paths)
            if current != plan:
                raise ValueError('import.inventory_changed')
            if plan.unresolved and not allow_partial:
                raise ValueError('import.unresolved')
            refs = []
            for item in plan.items:
                if item.status not in {'new', 'known'}:
                    continue
                if item.status == 'known':
                    ref = next(r for r in self.inventory(plan.target, asset_id=plan.asset_id, issue=item.issue)
                               if r.member.startswith('source.') and r.sha256 == item.sha256)
                else:
                    data = files[item.name].bytes()
                    if sha256(data).hexdigest() != item.sha256:
                        raise ValueError('import.inventory_changed')
                    ref, = self.capture(plan.target, item.issue, data, asset_id=plan.asset_id,
                                        filename=Path(item.name).name, metadata={'channel': 'import'})
                self.store.verify(ref)
                if (ref.sha256, ref.size) != (item.sha256, item.size):
                    raise ValueError('import.identity_mismatch')
                refs.append(ref)
            if not refs:
                raise ValueError('import.no_ready_files')
            return receipt(self, 'import.originals', refs, outcome='partial' if plan.unresolved else 'succeeded',
                           request={'target': plan.target, 'asset_id': plan.asset_id},
                           manifest={'reconciliation': [asdict(item) for item in plan.items]})
