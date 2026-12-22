"""Immutable attempt manifests in the same durable journal as handoff receipts."""
from __future__ import annotations

from contextlib import contextmanager
from dataclasses import asdict, dataclass
from hashlib import sha256
import json
import re

from stratbox.core.effects.state.persistent import FileEffectState
from stratbox.shared.data.space.transfer import (
    LEVELS, MAX_BYTES, MAX_MEMBERS, TransferIntent, coverage_digest, handoff_id,
)
from stratbox.shared.identity import canonical_manifest_bytes
from .scratch import journal_path
from .selection import Folder

_PLAN_LIMIT = 32 * 1024**2


def check_attempt(value):
    if not isinstance(value, str) or re.fullmatch('[a-zA-Z0-9._-]{1,128}', value) is None:
        raise ValueError('A non-secret transfer attempt identifier is required.')


def _digest(value):
    return sha256(canonical_manifest_bytes(value)).hexdigest()


def _tuples(value):
    return tuple(_tuples(item) for item in value) if isinstance(value, list) else value


@dataclass(frozen=True, slots=True)
class SendPlan:
    """Pinned source coordinates, package identity and conditional recipient grants.

    Contains neither payload bytes nor temporary paths. Reopening always goes
    through catalog and selection verification, including reports and queries.
    """
    space_id: str
    run_id: str
    attempt_id: str
    journal_scope: str
    provider_scope: str
    target: str
    level: str
    atomic_batch: bool
    conditions: tuple[tuple[int, str | None, str], ...]
    selection_digest: str
    proof_root: str
    naming_policy: str
    completeness: str
    selection_mode: str
    request_keys: tuple[str, ...]
    base: str | None
    run: tuple[str, str, str] | None
    goal: str | None
    coverage: bool
    query: tuple[str, str, tuple[str, ...] | None, str] | None
    members: tuple[tuple[int, str | None, str, str, int], ...]
    mode: str
    compression: str | None
    package_digest: str
    payloads: tuple[tuple[str, str, int], ...]

    def __post_init__(self):
        check_attempt(self.attempt_id)
        if (self.level not in LEVELS or type(self.atomic_batch) is not bool
                or self.mode not in ('files', 'zip')
                or self.compression not in (('deflated', 'stored') if self.mode == 'zip' else (None,))
                or not 1 <= len(self.members) <= MAX_MEMBERS
                or len(self.conditions) != (1 if self.atomic_batch else len(self.payloads))
                or self.completeness not in ('complete', 'partial')
                or self.naming_policy != 'portable-relative'
                or self.selection_mode not in ('exact', 'tree', 'folder', 'edition', 'replay', 'query', 'group')
                or self.selection_digest != _digest([self.proof_root, self.naming_policy,
                                                     self.completeness, self.members])
                or self.package_digest != _digest([self.selection_digest, self.mode,
                                                   self.compression, self.payloads])):
            raise ValueError('Invalid transfer plan.')
        sources = tuple((name, digest, size) for _, _, name, digest, size in self.members)
        coverage_digest(sources)
        if (any(index != row[0] for index, row in enumerate(self.members))
                or self.mode == 'files' and sources != self.payloads
                or self.mode == 'zip' and (len(self.payloads) != 1
                    or self.payloads[0][0] != 'selection.zip' or not 0 < self.payloads[0][2] <= MAX_BYTES)):
            raise ValueError('Invalid transfer membership.')
        if self.mode == 'zip':
            coverage_digest(self.payloads)
        for index, (ordinal, name, token) in enumerate(self.conditions):
            if (index != ordinal or name != (None if self.atomic_batch else self.payloads[index][0])
                    or type(token) is not str or not 0 < len(token) <= 1024
                    or not token.isprintable() or not token.strip()):
                raise ValueError('Invalid transfer precondition.')

    @property
    def digest(self):
        return _digest(asdict(self))

    @property
    def names(self):
        return tuple(row[0] for row in self.payloads)

    def intents(self):
        """One intent per independent destination write, in stable order."""
        digest = self.digest
        for ordinal, member, token in self.conditions:
            covered = self.payloads if self.atomic_batch else (self.payloads[ordinal],)
            yield TransferIntent(
                self.space_id, self.attempt_id, ordinal, self.provider_scope, self.target,
                member, token, self.level, self.mode, self.selection_digest,
                self.package_digest, coverage_digest(covered), digest, len(covered),
                sum(item[2] for item in covered), self.atomic_batch,
            ), tuple(item[0] for item in covered)

    @contextmanager
    def offer(self, space, **options):
        """Reopen only the original request, then verify the exact package bytes."""
        if space.space_id != self.space_id:
            raise ValueError('Transfer space identity conflict.')
        selection = dict(mode=self.selection_mode, include_coverage=self.coverage, goal=self.goal)
        if self.run:
            task, run_id, snapshot = self.run
            source = space.open_result(task, run_id)
            if source.snapshot_id != snapshot:
                raise ValueError('Transfer run identity conflict.')
        elif self.query:
            source, specification, columns, name = self.query
            selection.update(query=json.loads(specification), columns=columns, filename=name)
        else:
            refs = tuple(space.store.member(key) for key in self.request_keys)
            if tuple(ref.key for ref in refs) != self.request_keys:
                raise ValueError('Transfer source identity conflict.')
            source = Folder(self.space_id, self.base, refs) if self.base else refs
        frozen = space.freeze(source, **selection)
        if frozen.digest != self.selection_digest:
            raise ValueError('Transfer selection changed.')
        with space.offer(frozen, operation='operation.delivery.' + self.mode,
                         compression=self.compression, **options) as lease:
            if lease.descriptor.package_digest != self.package_digest:
                raise ValueError('Transfer package changed. Reconcile the original attempt.')
            yield lease


class TransferJournal(FileEffectState):
    """Write-once plans and effect receipts share the same SQLite authority."""

    def __init__(self, root, journal, *, scratch=None, create=False):
        path = journal_path(root, journal, scratch=scratch)
        if not create and not (path / 'effects.sqlite').is_file():
            raise ValueError('Missing transfer journal.')
        if any((path / name).is_symlink() for name in (
                'effects.sqlite', 'effects.sqlite-journal', 'effects.sqlite-wal',
                'effects.sqlite-shm', 'archive')):
            raise ValueError('Transfer journal cannot follow links.')
        if create:
            path.mkdir(mode=0o700, parents=True, exist_ok=True)
        super().__init__(path)
        with self._connect() as db:
            if create:
                db.execute('''CREATE TABLE IF NOT EXISTS transfer_plans (
                    space_id TEXT NOT NULL, attempt_id TEXT NOT NULL, digest TEXT NOT NULL,
                    manifest BLOB NOT NULL, PRIMARY KEY (space_id, attempt_id))''')
            elif not db.execute("SELECT 1 FROM sqlite_master WHERE type='table' AND name='transfer_plans'").fetchone():
                raise ValueError('Missing transfer plans.')

    def save_plan(self, plan):
        raw = canonical_manifest_bytes(asdict(plan))
        if len(raw) > _PLAN_LIMIT:
            raise ValueError('Transfer plan exceeds the journal limit.')
        with self._connect() as db:
            db.execute('BEGIN IMMEDIATE')
            if not self._namespace_open(db):
                raise ValueError('Transfer journal is closed.')
            if self._row(db, handoff_id(plan.space_id, plan.attempt_id, 0)) is not None:
                raise ValueError('An existing transfer requires its original plan.')
            row = db.execute('SELECT digest FROM transfer_plans WHERE space_id=? AND attempt_id=?',
                             (plan.space_id, plan.attempt_id)).fetchone()
            digest = sha256(raw).hexdigest()
            if row:
                if row[0] != digest:
                    raise ValueError('Transfer attempt already bound.')
                return
            db.execute('INSERT INTO transfer_plans VALUES (?,?,?,?)',
                       (plan.space_id, plan.attempt_id, digest, raw))

    def load_plan(self, space_id, attempt_id, *, required=True):
        check_attempt(attempt_id)
        with self._connect() as db:
            row = db.execute('''SELECT digest, substr(manifest, 1, ?) FROM transfer_plans
                                WHERE space_id=? AND attempt_id=?''',
                             (_PLAN_LIMIT + 1, space_id, attempt_id)).fetchone()
        if row is None:
            if not required:
                return None
            raise ValueError('Missing transfer plan.')
        digest, raw = row
        if type(raw) is not bytes or len(raw) > _PLAN_LIMIT or sha256(raw).hexdigest() != digest:
            raise ValueError('Transfer manifest identity conflict.')
        try:
            plan = SendPlan(**{key: _tuples(value) for key, value in json.loads(raw).items()})
            if (plan.space_id, plan.attempt_id, plan.journal_scope, plan.digest) != (
                    space_id, attempt_id, self.scope_id, digest):
                raise ValueError('Transfer plan identity conflict.')
        except (ValueError, KeyError, TypeError, IndexError, AttributeError, RecursionError) as error:
            raise ValueError('Invalid transfer plan.') from error
        return plan
