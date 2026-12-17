"""Offline reconciliation of one old publisher folder against the managed inventory."""
from __future__ import annotations

from collections import defaultdict
from dataclasses import asdict, dataclass, replace
from hashlib import sha256
import os
from pathlib import Path
import re
import stat

from stratbox.shared.data.space.layout import relative_path
from ._space_intake import Incoming, _stamp, attachment_rule, identify, issue_key
from ._space_results import receipt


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

    @property
    def unresolved(self):
        return tuple(item for item in self.items if item.status not in {'new', 'known', 'duplicate'})


def _tree(folder):
    """Bound even the entries skipped as temporary or unrelated files."""
    pending = [folder]
    visited = 0
    size = 0
    while pending:
        path = pending.pop()
        if path.resolve(strict=True) != path:
            raise ValueError('import.unsafe_directory')
        with os.scandir(path) as entries:
            for entry in entries:
                visited += 1
                if visited > 10000:
                    raise ValueError('import.inventory_limit')
                info = entry.stat(follow_symlinks=False)
                member = Path(entry.path)
                name = relative_path(member.relative_to(folder).as_posix())
                if stat.S_ISDIR(info.st_mode):
                    pending.append(member)
                elif stat.S_ISREG(info.st_mode):
                    size += info.st_size
                    if size > 16 * 1024**3:
                        raise ValueError('import.size_limit')
                    yield name, Incoming(member, None, info.st_size, _stamp(info))
                else:
                    raise ValueError('import.unsafe_member')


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


def _preview(space, target, folder, asset_id, issues):
    space._check()
    route = space.routes.resolve(target, asset_id)
    folder = Path(folder).absolute()
    if (folder.resolve(strict=True) != folder or folder.is_relative_to(space.root)
            or space.root.is_relative_to(folder) or not folder.is_dir()):
        raise ValueError('import.separate_directory_required')
    supplied = {relative_path(k): issue_key(v) for k, v in (issues or {}).items()}
    sources = dict(_tree(folder))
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
                      tuple(items)), sources


class SpaceImports:
    def import_dbf_readables(self, folder):
        """Check technical pairs against a collection report before adopting complete issues."""
        from ._space_import_dbf import import_readables
        with self._gate:
            return import_readables(self, folder)

    def plan_import(self, target, directory, *, asset_id=None, issues=None):
        """Inspect a separate single-target legacy tree without publishing or touching its files."""
        with self._gate:
            return _preview(self, target, directory, asset_id, issues)[0]

    def import_originals(self, plan, *, allow_partial=False):
        """Reconcile the plan again before the first write. Leave conflicting input unclaimed."""
        with self._gate:
            if not isinstance(plan, ImportPlan) or plan.binding != self._binding:
                raise ValueError('import.binding_changed')
            current, files = _preview(self, plan.target, plan.source, plan.asset_id, dict(plan.issues))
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
