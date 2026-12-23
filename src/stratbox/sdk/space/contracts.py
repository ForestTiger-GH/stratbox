"""Immutable managed plans and verified result views."""
from __future__ import annotations
from dataclasses import dataclass
from pathlib import Path
from collections.abc import Mapping
from typing import Any
from stratbox.shared.data.space.layout import relative_path
from stratbox.sdk.space.results.lineage import _action_rows, _validate_keys
from stratbox.shared.errors import StratboxError
from stratbox.sdk._requests import request_digest


@dataclass(frozen=True)
class SpacePlan:
    binding: str
    task: str
    arguments: Mapping
    digest: str
    children: tuple = ()
    goals: tuple = ()
    policy: object = None
    catalog_identity: str = ''
    placement_identity: str = ''


@dataclass(frozen=True)
class SpaceResult:
    store: Any
    manifest_path: Path
    manifest: Mapping
    selection: tuple
    dataset: Any = None
    assessment: Any = None
    children: tuple = ()
    values: Mapping | None = None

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
    def technical_refs(self):
        return self._members('technical')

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
        if ref.role == 'technical' and ref.member.endswith('.preservation.json'):
            return 'metadata'
        return self.manifest['space_roles'].get(ref.relative_path, ref.role)

    def output_uses(self, goal=None, *, child=None, purpose=None):
        """Return verified logical uses, retaining all repeated child assignments."""
        from stratbox.sdk.space.results.uses import check_outputs
        check_outputs(self.manifest, self.selection, self.store.snapshot_info(self.snapshot_id))
        return tuple(dict(row) for row in self.manifest['output_uses']
                     if (goal is None or row['goal_id'] == str(goal))
                     and (child is None or row['child'][:1] == [child])
                     and (purpose is None or row['purpose'] == purpose))

    def members(self, *, position=None, goal=None, purpose=None, child=None):
        """Project explicit membership, independently of public filenames."""
        if goal is None and purpose is None and child is None:
            return tuple(r for r in self.selection if position is None or r.role == position)
        by_key = {r.key: r for r in self.selection}
        keys = dict.fromkeys(row['key'] for row in self.output_uses(goal, child=child, purpose=purpose)
                             if row['key'] is not None and (position is None or row['position'] == position))
        return tuple(by_key[key] for key in keys)

    def primary(self, goal=None, *, child=None):
        if self.outcome not in {'succeeded', 'partial'} and self.manifest['task']['name'] != 'statistical.goals':
            return ()
        if self.manifest['task']['name'] == 'sources_batch' and child is not None:
            branches = [c for c in self.children if c.manifest['space_lineage']['ordinal'] == child]
            if branches:
                return branches[0].primary(goal)
            if any(row['key'] is None for row in self.output_uses(goal, child=child, purpose='primary')):
                raise ValueError('Open this value with space.open_batch_child(run_id, ordinal).')
        if 'value_proof' in self.manifest:
            ports = self.output_uses(goal, child=child, purpose='primary')
            if ports and not self.values:
                raise ValueError('This result had session-only values. Its verified proof is retained.')
            from stratbox.shared.data.codecs.identity import fingerprint
            if any(row['port'] not in self.values or fingerprint(self.values[row['port']]) != row['sha256']
                   for row in ports):
                raise ValueError('A returned value differs from its accepted output.')
            return tuple(self.values[row['port']] for row in ports)
        return self.members(goal=goal, child=child, purpose='primary')

    def evidence(self, goal=None):
        return self.output_uses(goal, purpose='evidence')

    def coverage(self, goal=None):
        if 'goals' in self.manifest:
            return tuple(dict(item) for item in self.manifest['goals']
                         if goal is None or str(item['goal_id']) == str(goal))
        return self.manifest.get('coverage', self.manifest['outcome'].get('coverage',
                                 getattr(self.assessment, 'status', None)))

    def _file_refs(self, role):
        if role is None:
            return self.selection
        if role == 'result':
            if self.outcome not in {'succeeded', 'partial'}:
                return ()
            return self.members(purpose='primary')
        return tuple(r for r in self.selection if r.role == role or self.member_role(r) == role)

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
