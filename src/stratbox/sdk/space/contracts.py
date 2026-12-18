"""Immutable managed plans and verified result views."""
from __future__ import annotations
from dataclasses import dataclass
from pathlib import Path
from collections.abc import Mapping
from typing import Any
from stratbox.shared.data.space.layout import coordinate, relative_path
from stratbox.shared.errors import StratboxError
from stratbox.sdk._requests import request_digest


@dataclass(frozen=True)
class SpacePlan:
    binding: str
    task: str
    arguments: Mapping
    digest: str
    children: tuple = ()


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

    def actions(self):
        """Read confirmed child identities, checking any separate action inventory."""
        from stratbox.sdk.space.results.receipts import _action_rows
        return tuple(_action_rows(self.store, self.manifest))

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
        from stratbox.sdk._artifacts import _path_matches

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
