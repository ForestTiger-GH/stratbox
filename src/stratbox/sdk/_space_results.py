"""Root-independent managed run receipts and verified result views."""
from __future__ import annotations

from dataclasses import dataclass
from datetime import date
from hashlib import sha256
from pathlib import Path
from collections.abc import Mapping
from typing import Any
from uuid import uuid4

from stratbox.shared.data.space.layout import coordinate
from stratbox.shared.data.space.refs import FileRef
from .analytical._run_state import read_json, request_digest, write_json


def logical(value):
    if isinstance(value, FileRef):
        return {'source': value.relative_path, 'sha256': value.sha256}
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

    def files(self, *, role='result'):
        primary = self.product_refs or self.readable_refs or self.records_refs or self.original_refs
        if role is None:
            refs = self.selection
        elif role == 'result':
            if self.outcome not in {'succeeded', 'partial'}:
                return ()
            refs = tuple(r for r in primary if self.manifest['space_roles'].get(r.relative_path) not in {'metadata', 'marker'})
        else:
            refs = tuple(r for r in self.selection if r.role == role
                         or self.manifest['space_roles'].get(r.relative_path) == role)
        return tuple(self.store.path(r) for r in refs)

    def downloads(self):
        return self.files()

    def presentation(self):
        return self.files(role=None), self.files()

    def __iter__(self):
        return iter(self.selection)

    def __len__(self):
        return len(self.selection)

    def __getitem__(self, index):
        return self.selection[index]


def _manifest(store, task, run_id):
    for key in (task, run_id):
        if not isinstance(key, str) or '/' in key or not coordinate(key.lower()):
            raise ValueError('Invalid managed run key.')
    return store.checked(f'.stratbox/runs/{task}/{run_id}/manifest.json')


def receipt(space, task, refs, *, manifest=None, roles=None, dataset=None, assessment=None,
            children=(), run_id=None, outcome='succeeded', request=None):
    """Only exact, verified members appear in the reopenable run receipt."""
    refs = tuple({r.relative_path: r for r in refs}.values())
    doc = dict(manifest or {})
    info = doc.setdefault('task', {'name': task, 'run_id': run_id or uuid4().hex})
    doc.setdefault('outcome', {'execution': outcome})
    doc['space_id'] = space.store.space_id
    doc['routes_digest'] = space.routes.digest
    doc['space_roles'] = roles or {}
    doc['space_members'] = [r.relative_path for r in refs]
    if request is not None:
        doc['space_request'] = logical(request)
    meta = {'task': task, 'routes': space.routes.digest, 'roles': doc['space_roles'],
            'outcome': doc['outcome']['execution']}
    doc['space_snapshot'] = space.store.snapshot(refs, metadata=meta)
    path = _manifest(space.store, task, info['run_id'])
    write_json(path, doc)
    return SpaceResult(space.store, path, doc, refs, dataset, assessment, tuple(children))


def reopen(space, task, run_id):
    path = _manifest(space.store, task, run_id)
    doc = read_json(path)
    if (doc['task']['name'] != task or doc['task']['run_id'] != run_id
            or doc['space_id'] != space.store.space_id):
        raise ValueError('Run does not belong to this space.')
    snapshot = doc['space_snapshot']
    refs = space.store.load_snapshot(snapshot)
    metadata = space.store.snapshot_info(snapshot)['metadata']
    if (metadata != {'task': task, 'routes': doc['routes_digest'], 'roles': doc['space_roles'],
                     'outcome': doc['outcome']['execution']}
            or doc['space_members'] != [r.relative_path for r in refs]):
        raise ValueError('Run differs from its verified inventory.')
    return SpaceResult(space.store, path, doc, refs)
