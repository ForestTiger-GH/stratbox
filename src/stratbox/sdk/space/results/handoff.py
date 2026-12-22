"""Explicit send with durable effect authority and exact, bounded recipient evidence."""
from __future__ import annotations

from dataclasses import asdict, dataclass
from itertools import islice
from uuid import uuid4

from stratbox.core.effects.contracts import EffectAdmission, EffectScope
from stratbox.core.effects.execution import EffectOwner
from stratbox.core.storage.filestore import MutationRejected
from stratbox.shared.data.codecs.identity import fingerprint
from stratbox.shared.data.space.transfer import (
    LEVELS, HandoffEvidence, TransferDestination, matches_acknowledgement,
)
from .transfer_events import TransferObserver, notify
from .transfer_journal import SendPlan, TransferJournal, check_attempt


@dataclass(frozen=True, slots=True)
class HandoffResult:
    attempt_id: str
    status: str
    confirmed: tuple[str, ...]
    remaining: tuple[str, ...]
    effect_ids: tuple[str, ...]
    finding: str | None
    confirmed_level: str | None


@dataclass(frozen=True, slots=True)
class _Diagnostic:
    code: str
    diagnostic_id: str


def _check_destination(destination, level):
    if (not isinstance(destination, TransferDestination)
            or not all(callable(getattr(destination, op, None)) for op in ('precondition', 'send', 'lookup'))
            or type(destination.atomic_batch) is not bool
            or not isinstance(destination.supported_levels, frozenset)
            or not destination.supported_levels <= LEVELS or level not in destination.supported_levels
            or type(destination.scope_id) is not str or not destination.scope_id.strip()
            or len(destination.scope_id) > 1024 or not destination.scope_id.isprintable()):
        raise ValueError('Recipient lacks the required delivery guarantee.')


def _validate(plan, destination, lease=None):
    if type(plan) is not SendPlan:
        raise ValueError('An exact transfer plan is required.')
    _check_destination(destination, plan.level)
    if destination.scope_id != plan.provider_scope or destination.atomic_batch != plan.atomic_batch:
        raise ValueError('Transfer target, scope or capability changed.')
    if lease is not None:
        lease._check()
        if (lease.selection.space_id != plan.space_id or lease.selection.digest != plan.selection_digest
                or lease.descriptor.package_digest != plan.package_digest or lease.descriptor.mode != plan.mode):
            raise ValueError('Transfer selection changed. Reconcile the original attempt.')


def _require_plan(state, space_id, plan):
    if type(plan) is not SendPlan or plan.journal_scope != state.scope_id:
        raise ValueError('Transfer journal identity conflict.')
    stored = state.load_plan(space_id, plan.attempt_id)
    if stored.digest != plan.digest:
        raise ValueError('Transfer plan identity conflict.')
    return stored


def _check_observer(observer):
    if observer is not None and not isinstance(observer, TransferObserver):
        raise ValueError('Expected a bounded TransferObserver.')


def plan_send(lease, destination, *, target, journal, level='accepted', attempt_id=None):
    """Persist all preconditions before allowing any recipient mutation."""
    lease._check()
    attempt_id = uuid4().hex if attempt_id is None else attempt_id
    check_attempt(attempt_id)
    _check_destination(destination, level)
    if type(target) is not str or not target.strip() or not target.isprintable() or len(target) > 1024:
        raise ValueError('Expected a non-secret recipient target.')
    selection = lease.selection
    if selection.mode == 'leased':
        raise ValueError('transfer.durable_members_required')
    state = TransferJournal(lease._root, journal, scratch=lease._scratch, create=True)
    existing = state.load_plan(selection.space_id, attempt_id, required=False)
    if existing is not None:
        _validate(existing, destination, lease)
        if existing.target != target or existing.level != level:
            raise ValueError('Transfer attempt already bound.')
        return existing
    scope_id, atomic = destination.scope_id, destination.atomic_batch
    payloads = tuple((name, unit.sha256, unit.size) for name, unit in lease.identities.items())
    members = tuple((index, row.source.key if row.source else None, row.name,
                     row.identity.sha256, row.identity.size)
                    for index, row in enumerate(selection.entries))
    conditions = []
    for index, name in enumerate((None,) if atomic else tuple(row[0] for row in payloads)):
        lease._check()
        token = destination.precondition(target, name)
        conditions.append((index, name, token))
    request = selection._request
    plan = SendPlan(selection.space_id, lease.run_id, attempt_id, state.scope_id, scope_id, target,
                    level, atomic, tuple(conditions), selection.digest, selection.proof_root,
                    selection.naming_policy, selection.completeness, selection.mode,
                    tuple(ref.key for ref in request.members), request.base, request.run, request.goal,
                    request.coverage, request.query, members, lease.descriptor.mode, lease.compression,
                    lease.descriptor.package_digest, payloads)
    _validate(plan, destination, lease)
    state.save_plan(plan)
    return plan


def load_plan(space, destination, *, journal, attempt_id, target=None):
    """Recover a pinned attempt without staging files or performing a write."""
    state = TransferJournal(space.root, journal)
    plan = state.load_plan(space.space_id, attempt_id)
    _validate(plan, destination)
    if target is not None and target != plan.target:
        raise ValueError('Transfer destination changed.')
    return plan


def _observe(intent, value, *, read_back=False):
    if type(value) is HandoffEvidence and value.intent == intent:
        return value.document(read_back=read_back)
    return {'status': 'unknown'}


def _lookup(destination, intent):
    try:
        value = destination.lookup(intent)
        if destination.scope_id == intent.provider_scope:
            return _observe(intent, value, read_back=True)
    except Exception:
        # Even a failed lookup reporting rejection cannot prove a non-write.
        return {'status': 'unknown'}
    return {'status': 'unknown'}


def _scope(owner, intent, lease, plan, destination):
    """An occurrence-local authority for one host call, independent of any writer session."""
    scope_id = uuid4().hex
    expected = EffectAdmission.create(intent.effect_id, 'transfer.handoff', intent.resource, asdict(intent))

    def admit(grant):
        if grant != expected:
            raise PermissionError('Unauthorized handoff occurrence.')

    def retain(diagnostic):
        # Durable findings are attached to the receipt by EffectOwner.
        return diagnostic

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
                       lambda event, **fields: None,
                       failure, diagnostic, retain, pin)


class _Payload:
    """Only these staged members are readable during a single recipient invocation."""

    def __init__(self, lease, names):
        self._lease, self._names = lease, names
        self._available, self._consumed = set(names), set()
        self._streams, self._active = set(), True

    @property
    def names(self):
        return self._names

    def chunks(self, name):
        if not self._active or name not in self._available:
            raise ValueError('Member unavailable for this handoff.')
        self._available.remove(name)
        stream = self._lease.chunks(name)
        self._streams.add(stream)
        try:
            for block in stream:
                if not self._active:
                    raise ValueError('Handoff ended.')
                yield block
            if self._active:
                self._consumed.add(name)
        finally:
            self._streams.discard(stream)
            stream.close()

    def finish(self):
        self._active = False
        for stream in self._streams:
            stream.close()
        return self._consumed == set(self._names)


def _write(owner, scope, intent, names, lease, destination):
    grants = owner.active_claims(scope.scope_id)
    if len(grants) != 1 or next(iter(grants)).effect_id != intent.effect_id:
        raise PermissionError('Handoff requires an active exact grant.')
    if destination.precondition(intent.target, intent.member) != intent.expected_token:
        raise MutationRejected('The destination precondition changed.')
    scope.checkpoint()
    scope.verify_providers()
    payload = _Payload(lease, names)
    try:
        value = destination.send(intent, payload)
    finally:
        consumed = payload.finish()
    if (not consumed or type(value) is not HandoffEvidence or value.intent != intent
            or destination.scope_id != intent.provider_scope):
        return {'status': 'unknown'}
    if intent.level == 'stored':
        # Compare an independent read-back, including its stable receipt ID.
        # A failed verification after send can never authorize a fresh write.
        observed = _lookup(destination, intent)
        if observed != value.document(read_back=True):
            return {'status': 'unknown'}
        return observed
    return _observe(intent, value)


def _confirmed(intent, receipt):
    return (receipt.status == 'confirmed' and receipt.kind == 'transfer.handoff'
            and receipt.effect_id == intent.effect_id and receipt.resource == intent.resource
            and matches_acknowledgement(asdict(intent), receipt.value))


def _outcome(plan, confirmed, effects, receipt):
    if receipt.status == 'confirmed':
        status = 'confirmed'
    else:
        status = 'rejected' if receipt.status == 'rejected' else 'unknown'
    return HandoffResult(plan.attempt_id, status, tuple(confirmed), plan.names[len(confirmed):],
                         tuple(effects), receipt.finding, plan.level if confirmed else None)


def send(lease, destination, *, plan, journal, observer=None):
    """Expose one unsettled grant at a time. Unknown claims permit only lookup."""
    _check_observer(observer)
    _validate(plan, destination, lease)
    state = TransferJournal(lease._root, journal, scratch=lease._scratch)
    plan = _require_plan(state, lease.selection.space_id, plan)
    owner = EffectOwner(lambda: state, capacity=32)
    confirmed, effects, pending_archive = [], [], []
    try:
        for intent, names in plan.intents():
            scope = _scope(owner, intent, lease, plan, destination)
            try:
                receipt = owner.execute(scope, 'transfer.handoff', intent.effect_id,
                    lambda: _write(owner, scope, intent, names, lease, destination),
                    reconcile=lambda previous: _lookup(destination, intent),
                    resource=intent.resource, intent=asdict(intent))
            finally:
                owner.release_scope(scope.scope_id)
            effects.append(receipt.effect_id)
            if receipt.status == 'confirmed' and not _confirmed(intent, receipt):
                raise ValueError('Invalid acknowledgement.')
            notify(observer, plan, intent, receipt)
            if receipt.status != 'confirmed':
                break
            confirmed.extend(names)
            pending_archive.append(receipt.effect_id)
            if len(pending_archive) == 128:
                state.archive(pending_archive)
                pending_archive.clear()
    finally:
        if pending_archive:
            state.archive(pending_archive)
    return _outcome(plan, confirmed, effects, receipt)


def _recover(state, owner, destination, plan, intent, observer):
    _validate(plan, destination)
    previous = owner.lookup(intent.effect_id)
    if previous is None:
        return None
    if (previous.kind != 'transfer.handoff' or previous.resource != intent.resource
            or fingerprint(previous.intent) != fingerprint(asdict(intent))):
        raise ValueError('Transfer identity conflict.')
    if previous.status == 'unknown':
        previous = owner.reconcile(intent.effect_id, lambda key: _lookup(destination, intent))
    if previous.status == 'confirmed':
        if not _confirmed(intent, previous):
            raise ValueError('Invalid acknowledgement.')
        state.archive([intent.effect_id])
    notify(observer, plan, intent, previous)
    return previous


def reconcile(space, destination, *, journal, attempt_id, ordinal=0, plan=None, target=None, observer=None):
    """Check one saved claim and its original plan without opening a payload."""
    _check_observer(observer)
    state = TransferJournal(space.root, journal)
    plan = (state.load_plan(space.space_id, attempt_id) if plan is None
            else _require_plan(state, space.space_id, plan))
    if (attempt_id != plan.attempt_id or target is not None and target != plan.target
            or type(ordinal) is not int or not 0 <= ordinal < len(plan.conditions)):
        raise ValueError('Transfer identity conflict.')
    owner = EffectOwner(lambda: state, capacity=2)
    intent, _ = next(islice(plan.intents(), ordinal, ordinal + 1))
    receipt = _recover(state, owner, destination, plan, intent, observer)
    if receipt is None:
        raise ValueError('Unknown transfer occurrence.')
    return receipt


def resume(space, destination, *, journal, plan, observer=None, **options):
    """Resolve the original attempt before any restaging or additional write."""
    _check_observer(observer)
    state = TransferJournal(space.root, journal)
    plan = _require_plan(state, space.space_id, plan)
    owner = EffectOwner(lambda: state, capacity=32)
    confirmed, effects = [], []
    for intent, names in plan.intents():
        previous = _recover(state, owner, destination, plan, intent, observer)
        if previous is None or previous.status == 'rejected':
            with plan.offer(space, **options) as lease:
                return send(lease, destination, journal=journal, plan=plan, observer=observer)
        effects.append(intent.effect_id)
        if previous.status != 'confirmed':
            break
        confirmed.extend(names)
    return _outcome(plan, confirmed, effects, previous)
