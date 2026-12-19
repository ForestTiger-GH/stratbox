"""Explicit send with durable effect authority and exact, bounded recipient evidence."""
from __future__ import annotations

from dataclasses import asdict, dataclass
from pathlib import Path
from uuid import uuid4

from stratbox.core.effects.contracts import EffectAdmission, EffectScope
from stratbox.core.effects.execution import EffectOwner
from stratbox.core.effects.state.persistent import FileEffectState
from stratbox.core.storage.filestore import MutationRejected
from stratbox.shared.data.codecs.identity import fingerprint
from stratbox.shared.data.space.transfer import (HandoffEvidence, TransferIntent, handoff_id,
                                                  matches_acknowledgement)


@dataclass(frozen=True, slots=True)
class SendPlan:
    """Caller-owned attempt token. Persist this compact value before initiating a send."""
    attempt_id: str
    provider_scope: str
    target: str
    expected_token: str
    level: str
    selection_digest: str
    package_digest: str
    mode: str
    atomic_batch: bool
    journal_scope: str


@dataclass(frozen=True, slots=True)
class HandoffResult:
    attempt_id: str
    status: str
    confirmed: tuple[str, ...]
    remaining: tuple[str, ...]
    effect_ids: tuple[str, ...]
    finding: str | None


@dataclass(frozen=True, slots=True)
class _Diagnostic:
    code: str
    diagnostic_id: str


def _validate(plan, destination, lease):
    lease._check()
    if (not isinstance(plan, SendPlan)
            or not all(callable(getattr(destination, op, None)) for op in ('precondition', 'send', 'lookup'))
            or destination.scope_id != plan.provider_scope
            or type(destination.atomic_batch) is not bool or destination.atomic_batch != plan.atomic_batch
            or lease.selection.digest != plan.selection_digest
            or lease.descriptor.package_digest != plan.package_digest or lease.descriptor.mode != plan.mode):
        raise ValueError('Transfer target, scope, capability or selection changed.')


def plan_send(lease, destination, *, target, journal, level='accepted', attempt_id=None):
    """Preview and bind a precondition. Destination.send must enforce it atomically."""
    lease._check()
    plan = SendPlan(uuid4().hex if attempt_id is None else attempt_id, destination.scope_id, target,
                    destination.precondition(target), level, lease.selection.digest,
                    lease.descriptor.package_digest, lease.descriptor.mode, destination.atomic_batch,
                    _state(lease._root, journal).scope_id)
    _validate(plan, destination, lease)
    next(_intents(lease, plan))
    return plan


def _intents(lease, plan):
    contents = lease.identities
    groups = (tuple(contents),) if plan.atomic_batch else ((name,) for name in contents)
    for index, names in enumerate(groups):
        covered = tuple((name, contents[name].sha256, contents[name].size) for name in names)
        yield TransferIntent(lease.selection.space_id, plan.attempt_id, index, plan.provider_scope,
            plan.target, plan.expected_token, plan.level, plan.mode, plan.selection_digest,
            plan.package_digest, fingerprint(covered), len(names), sum(item[2] for item in covered),
            plan.atomic_batch), names


def _state(root, journal, *, existing=False):
    path = Path(journal).expanduser().resolve()
    root = Path(root).resolve()
    if path.is_relative_to(root) or root.is_relative_to(path):
        raise ValueError('An independent operational journal is required.')
    if existing and not (path / 'effects.sqlite').is_file():
        raise ValueError('Missing transfer journal.')
    if any((path / name).is_symlink() for name in ('effects.sqlite', 'archive')):
        raise ValueError('Transfer journal cannot follow links.')
    return FileEffectState(path)


def _observe(intent, value):
    if isinstance(value, HandoffEvidence) and value.intent == intent:
        return value.document()
    return {'status': 'unknown'}


def _scope(owner, intent, lease, plan, destination):
    """An occurrence-local authority for one host call, independent of any writer session."""
    scope_id = uuid4().hex
    expected = EffectAdmission.create(intent.effect_id, 'transfer.handoff', intent.resource, asdict(intent))
    diagnostics, events = [], []

    def admit(grant):
        if grant != expected:
            raise PermissionError('Unauthorized handoff occurrence.')

    def retain(diagnostic):
        diagnostics.append(diagnostic)

    def diagnostic(code, **details):
        return _Diagnostic(code, uuid4().hex)

    def failure(error, **details):
        reason = 'transfer.precondition_changed' if isinstance(error, MutationRejected) else 'transfer.uncertain'
        detail = diagnostic(reason)
        retain(detail)
        return detail

    def pin(effect_id):
        if effect_id != intent.effect_id:
            raise PermissionError('Unbound handoff occurrence.')
        receipt = owner.lookup(effect_id)
        if receipt is None or fingerprint(receipt.intent) != expected.intent_identity:
            raise ValueError('Transfer journal identity conflict.')

    return EffectScope(scope_id, lease._check, admit, lambda: _validate(plan, destination, lease),
                       lambda event, **fields: events.append((event, fields)),
                       failure, diagnostic, retain, pin)


class _Payload:
    """Only these staged members are readable during a single recipient invocation."""

    def __init__(self, lease, names):
        self._lease, self.names = lease, names
        self._consumed, self._active = set(), True

    def chunks(self, name):
        if not self._active or name not in self.names or name in self._consumed:
            raise ValueError('Member unavailable for this handoff.')
        for block in self._lease.chunks(name):
            if not self._active:
                raise ValueError('Handoff ended.')
            yield block
        self._consumed.add(name)

    def finish(self):
        self._active = False
        return self._consumed == set(self.names)


def _write(owner, scope, intent, names, lease, destination):
    grants = owner.active_claims(scope.scope_id)
    if len(grants) != 1 or next(iter(grants)).effect_id != intent.effect_id:
        raise PermissionError('Handoff requires an active exact grant.')
    if destination.precondition(intent.target) != intent.expected_token:
        raise MutationRejected('The destination precondition changed.')
    scope.checkpoint()
    scope.verify_providers()
    payload = _Payload(lease, names)
    try:
        value = destination.send(intent, payload)
    finally:
        consumed = payload.finish()
    return _observe(intent, value if consumed else None)


def _confirmed(intent, receipt):
    return (receipt.status == 'confirmed' and receipt.kind == 'transfer.handoff'
            and receipt.effect_id == intent.effect_id and receipt.resource == intent.resource
            and matches_acknowledgement(asdict(intent), receipt.value))


def send(lease, destination, *, plan, journal):
    """Limit exposure to one unsettled grant. Reuse confirmed members and reconcile unknown ones."""
    _validate(plan, destination, lease)
    state = _state(lease._root, journal, existing=True)
    if state.scope_id != plan.journal_scope:
        raise ValueError('Transfer journal identity conflict.')
    owner = EffectOwner(lambda: state, capacity=32)
    confirmed, effects, pending_archive = [], [], []
    finding, status = None, 'confirmed'
    try:
        for intent, names in _intents(lease, plan):
            scope = _scope(owner, intent, lease, plan, destination)
            try:
                receipt = owner.execute(scope, 'transfer.handoff', intent.effect_id,
                    lambda: _write(owner, scope, intent, names, lease, destination),
                    reconcile=lambda previous: _observe(intent, destination.lookup(intent)),
                    resource=intent.resource, intent=asdict(intent))
            finally:
                owner.release_scope(scope.scope_id)
            effects.append(receipt.effect_id)
            if not _confirmed(intent, receipt):
                status = 'rejected' if receipt.status == 'rejected' else 'unknown'
                finding = receipt.finding
                break
            confirmed.extend(names)
            pending_archive.append(receipt.effect_id)
            if len(pending_archive) == 128:
                state.archive(pending_archive)
                pending_archive.clear()
    finally:
        if pending_archive:
            state.archive(pending_archive)
    return HandoffResult(plan.attempt_id, status, tuple(confirmed), tuple(lease.identities)[len(confirmed):],
                         tuple(effects), finding)


def reconcile(space, destination, *, journal, attempt_id, ordinal=0):
    """Read or reconcile one previous claim. Never reopen or regenerate the payload here."""
    state = _state(space.root, journal, existing=True)
    owner = EffectOwner(lambda: state, capacity=2)
    effect_id = handoff_id(space.space_id, attempt_id, ordinal)
    previous = owner.lookup(effect_id)
    if previous is None or previous.kind != 'transfer.handoff':
        raise ValueError('Unknown transfer occurrence.')
    intent = TransferIntent(**previous.intent)
    if (intent.effect_id != effect_id or intent.resource != previous.resource
            or destination.scope_id != intent.provider_scope):
        raise ValueError('Transfer identity conflict.')
    if previous.status == 'unknown':
        previous = owner.reconcile(effect_id, lambda key: _observe(intent, destination.lookup(intent)))
    if previous.status == 'confirmed':
        if not _confirmed(intent, previous):
            raise ValueError('Invalid acknowledgement.')
        state.archive([effect_id])
    return previous
