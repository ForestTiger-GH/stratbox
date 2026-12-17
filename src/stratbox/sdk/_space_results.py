"""Root-independent managed run receipts and verified result views."""
from __future__ import annotations

from dataclasses import dataclass
from datetime import date
from hashlib import sha256
from pathlib import Path
from collections.abc import Mapping
from typing import Any
from uuid import uuid4

from stratbox.shared.data.space.layout import coordinate, relative_path
from stratbox.shared.errors import StratboxError
from stratbox.shared.data.space.refs import FileRef
from .analytical._run_state import read_json, request_digest, write_json


def logical(value):
    if isinstance(value, FileRef):
        return {'source': value.key, 'sha256': value.sha256}
    if isinstance(value, Mapping):
        return {str(k): logical(v) for k, v in value.items()}
    if isinstance(value, (tuple, list)):
        return [logical(item) for item in value]
    if isinstance(value, (set, frozenset)):
        return sorted(map(logical, value), key=request_digest)
    if isinstance(value, date):
        return value.isoformat()
    if isinstance(value, Path):
        raise ValueError('Use a data-space input selector instead of a physical path.')
    if isinstance(value, bytes):
        return {'sha256': sha256(value).hexdigest(), 'size': len(value)}
    if hasattr(value, 'identity') and hasattr(value.identity, 'sha256'):
        return {'sha256': value.identity.sha256, 'size': value.identity.size}
    if value is not None and not isinstance(value, (str, int, float, bool)):
        from stratbox.shared.data.codecs.identity import fingerprint
        return {'identity': fingerprint(value)}
    return value


@dataclass(frozen=True)
class SpacePlan:
    binding: str
    task: str
    arguments: Mapping
    digest: str


@dataclass(frozen=True)
class SpaceResult:
    store: Any
    manifest_path: Path
    manifest: Mapping
    selection: tuple
    dataset: Any = None
    assessment: Any = None
    children: tuple = ()

    @property
    def outcome(self):
        return self.manifest['outcome']['execution']

    @property
    def run_id(self):
        return self.manifest['task']['run_id']

    @property
    def snapshot_id(self):
        return self.manifest['space_snapshot']

    def _members(self, role):
        return tuple(r for r in self.selection if r.role == role)

    @property
    def original_refs(self):
        return self._members('originals')

    @property
    def original_ref(self):
        (ref,) = self.original_refs
        return ref

    @property
    def readable_refs(self):
        return self._members('readables')

    @property
    def records_refs(self):
        return self._members('records')

    def table(self, name):
        (ref,) = (r for r in self.records_refs if r.member.startswith(name + '/'))
        return ref

    @property
    def product_refs(self):
        return self._members('wiki')

    def member_role(self, ref):
        """Classify a verified member without changing its storage layer."""
        if ref.role == 'readables' and ref.member.endswith('.preservation.json'):
            return 'metadata'
        return self.manifest['space_roles'].get(ref.relative_path, ref.role)

    def _file_refs(self, role):
        primary = self.product_refs or self.readable_refs or self.records_refs or self.original_refs
        if role is None:
            refs = self.selection
        elif role == 'result':
            if self.outcome not in {'succeeded', 'partial'}:
                return ()
            refs = tuple(r for r in primary if self.member_role(r) not in {'metadata', 'marker'})
        else:
            refs = tuple(r for r in self.selection if r.role == role or self.member_role(r) == role)
        return refs

    def files(self, *, role='result'):
        if role == 'report':
            return self.reports()
        return tuple(self.store.path(r) for r in self._file_refs(role))

    def reports(self):
        """Return confirmed, still intact diagnostics even for failed attempts."""
        from .analytical.workspace import _path_matches

        task = self.manifest['task']['name']
        run_id = self.manifest.get('reused_from') or self.run_id
        _validate_keys(task, run_id)
        verified = []
        for item in _reports(self.manifest):
            try:
                name = relative_path(item['name'])
                if '/' in name:
                    continue
                path = self.store.checked(f'.stratbox/deliveries/{task}/{run_id}/{name}')
                if path.is_file() and not path.is_symlink() and _path_matches(path, item):
                    verified.append(path)
            except (OSError, KeyError, TypeError, ValueError, StratboxError):
                continue
        return tuple(verified)

    def downloads(self):
        return self.files()

    def presentation(self):
        """Verify each member once, keeping companions separate from primary files."""
        paths = {ref.key: self.store.path(ref) for ref in self.selection}
        return tuple(paths.values()), tuple(paths[ref.key] for ref in self._file_refs('result'))

    def __iter__(self):
        return iter(self.selection)

    def __len__(self):
        return len(self.selection)

    def __getitem__(self, index):
        return self.selection[index]


def _reports(doc):
    return tuple(row for row in doc.get('artifacts', ())
                 if row.get('role') == 'report' and row.get('delivery') == 'confirmed')


def _report_digest(doc):
    return request_digest([doc.get('reused_from') or doc['task']['run_id'], _reports(doc)])


def _validate_keys(task, run_id):
    for key in (task, run_id):
        if not isinstance(key, str) or '/' in key or not coordinate(key.lower()):
            raise ValueError('Invalid managed run key.')


def _manifest(store, task, run_id):
    _validate_keys(task, run_id)
    return store.checked(f'.stratbox/runs/{task}/{run_id}/manifest.json')


def receipt(space, task, refs, *, manifest=None, roles=None, dataset=None, assessment=None,
            children=(), run_id=None, outcome='succeeded', request=None):
    """Only exact, verified members appear in the reopenable run receipt."""
    refs = tuple({r.key: r for r in refs}.values())
    doc = dict(manifest or {})
    access = getattr(space, '_publisher_access', None)
    if access is not None and (summary := access.summary()):
        # Cumulative within a top-level plan, including nested source tasks.
        doc['publisher_access'] = summary
    if access is not None and (failures := space._index_pool.failures()):
        doc['publisher_index_failures'] = failures
    info = doc.setdefault('task', {'name': task, 'run_id': run_id or uuid4().hex})
    doc.setdefault('outcome', {'execution': outcome})
    doc['space_id'] = space.store.space_id
    doc['routes_digest'] = space.routes.digest
    doc['space_roles'] = roles or {}
    doc['space_members'] = [r.key for r in refs]
    if request is not None:
        doc['space_request'] = logical(request)
    meta = {'task': task, 'routes': space.routes.digest, 'roles': doc['space_roles'],
            'outcome': doc['outcome']['execution']}
    if 'reuse_basis' in doc:
        meta['reuse_basis'] = request_digest(doc['reuse_basis'])
    if _reports(doc):
        meta['reports'] = _report_digest(doc)
    doc['space_snapshot'] = space.store.snapshot(refs, metadata=meta)
    path = _manifest(space.store, task, info['run_id'])
    write_json(path, doc)
    return SpaceResult(space.store, path, doc, refs, dataset, assessment, tuple(children))


def reopen(space, task, run_id, *, preview=False):
    path = _manifest(space.store, task, run_id)
    doc = read_json(path)
    if (doc['task']['name'] != task or doc['task']['run_id'] != run_id
            or doc['space_id'] != space.store.space_id):
        raise ValueError('Run does not belong to this space.')
    snapshot = doc['space_snapshot']
    refs = (space.store.inspect_snapshot if preview else space.store.load_snapshot)(snapshot)
    original = space.store.snapshot_info(snapshot)
    metadata = original['metadata']
    expected = {'task': task, 'routes': doc['routes_digest'], 'roles': doc['space_roles'],
                'outcome': doc['outcome']['execution']}
    if 'reuse_basis' in metadata:
        expected['reuse_basis'] = request_digest(doc['reuse_basis'])
    if 'reports' in metadata:
        expected['reports'] = _report_digest(doc)
    if metadata != expected or doc['space_members'] != [r.key for r in refs]:
        raise ValueError('Run differs from its verified inventory.')
    # A migrated snapshot retains immutable keys but may now present shorter paths.
    roles = doc['space_roles']
    if roles:
        doc['space_roles'] = {ref.relative_path: roles[item['relative_path']]
                              for ref, item in zip(refs, original['members']) if item['relative_path'] in roles}
    return SpaceResult(space.store, path, doc, refs)
