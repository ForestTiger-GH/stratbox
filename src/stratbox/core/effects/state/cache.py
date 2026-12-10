"""Bounded receipts backed by one immutable ledger authority."""
from collections import OrderedDict
from dataclasses import replace
from threading import RLock
from uuid import uuid4

from stratbox.shared.errors.failures import ExecutionFailure
from stratbox.core.effects.contracts import EffectGrant, EffectReceipt
from stratbox.core.effects.evidence import same_effect_intent, valid_intent_update
from stratbox.core.effects.state.retention_basis import BASIS_LIMIT, capacity_error, decode_basis


class EffectState:
    """Serialize claims and receipt transitions, never external provider actions."""

    def __init__(self, state_provider, capacity):
        self._state_provider = state_provider
        self.capacity = capacity
        # Ledger operations serialize under the protocol lock. Coordinator
        # observations use only the short publication lock, which is never held
        # during provider I/O or application callbacks.
        self.lock = RLock()
        self._cache_lock = RLock()
        self._receipts = OrderedDict()
        self._retention_bases = {}
        self._retention_basis_bytes = 0
        self._authority = None
        self._provider = None
        self._pins = {}
        self._reconciling = set()
        self._reconciliation_scopes = {}
        self._active = {}
        self._closing = set()
        self._resources = {}
        self._resource_count = 0

    def _bound_provider(self):
        provider = self._state_provider()
        from stratbox.core.runtime.capabilities import CapabilityRequirement, ProviderBinding, select_provider
        if isinstance(provider, ProviderBinding):
            selected = select_provider(CapabilityRequirement('effect_state'), (provider,))
            provider = selected.provider
            binding = ('durable', selected.provider_id,
                       selected.scope_id or getattr(provider, 'scope_id', None) or id(provider))
        else:
            binding = ('memory',) if provider is None else (
                'durable', getattr(provider, 'provider_id', type(provider).__qualname__),
                getattr(provider, 'scope_id', None) or id(provider))
        if self._authority is None:
            self._authority = binding
        elif self._authority != binding:
            raise ExecutionFailure('effect.authority_changed')
        changed = provider is not self._provider
        self._provider = provider
        return provider, changed

    def _slot(self, effect_id, *, required, durable):
        with self._cache_lock:
            if effect_id in self._receipts or len(self._receipts) < self.capacity:
                return True
            if durable:
                pinned = set(self._reconciling)
                pinned.update(key[1] for key in self._active)
                for values in self._pins.values():
                    pinned.update(values)
                victim = next((key for key, receipt in self._receipts.items()
                    if receipt.status in {'confirmed', 'rejected', 'failed'} and key not in pinned), None)
                if victim is not None:
                    self._receipts.pop(victim)
                    return True
        if required:
            raise ExecutionFailure('effect.state_capacity_exhausted')
        return False

    def _remember(self, receipt):
        with self._cache_lock:
            self._receipts[receipt.effect_id] = receipt
            self._receipts.move_to_end(receipt.effect_id)

    def pin(self, scope_id, effect_id):
        with self._cache_lock:
            self._pins.setdefault(scope_id, set()).add(effect_id)

    def release_scope(self, scope_id):
        with self._cache_lock:
            self._pins.pop(scope_id, None)

    def release_scopes(self, prefix):
        with self._cache_lock:
            for scope_id in tuple(self._pins):
                if scope_id.startswith(prefix):
                    self._pins.pop(scope_id, None)

    def cached(self, effect_id):
        """Return only an already observed immutable receipt, without provider I/O."""
        with self._cache_lock:
            return self._receipts.get(effect_id)

    def lookup(self, effect_id):
        with self.lock:
            provider, changed = self._bound_provider()
            with self._cache_lock:
                current = self._receipts.get(effect_id)
                if current is not None and current.status == 'confirmed' and not changed:
                    self._receipts.move_to_end(effect_id)
                    return current
            if provider is not None:
                authoritative = provider.get(effect_id)
                if authoritative is None and current is not None:
                    raise ExecutionFailure('effect.authority_disappeared')
                if authoritative is not None:
                    current = authoritative
                    if self._slot(effect_id, required=False, durable=True):
                        self._remember(current)
            return current

    def save(self, receipt):
        with self.lock:
            provider, _ = self._bound_provider()
            cacheable = self._slot(receipt.effect_id, required=provider is None, durable=provider is not None)
            if provider is not None:
                receipt = provider.put(receipt)
            if cacheable:
                self._remember(receipt)
            return receipt

    def retention_basis_limit(self):
        with self.lock:
            provider, _ = self._bound_provider()
            return getattr(provider, 'max_retention_basis_bytes', BASIS_LIMIT)

    def read_retention_basis(self, effect_id, *, max_bytes=BASIS_LIMIT):
        if type(max_bytes) is not int or max_bytes <= 0:
            raise ExecutionFailure('effect.retention_basis_invalid')
        with self.lock:
            provider, _ = self._bound_provider()
            if provider is None:
                receipt = self.lookup(effect_id)
                reference = receipt.retention_basis if receipt is not None else None
                body = self._retention_bases.get(reference.sha256) if reference is not None else None
        if provider is not None:
            read = getattr(provider, 'read_retention_basis', None)
            if not callable(read):
                raise ExecutionFailure('effect.retention_basis_invalid')
            return read(effect_id, max_bytes=max_bytes)
        if body is None:
            raise ExecutionFailure('effect.retention_basis_invalid')
        if reference.size > max_bytes:
            raise capacity_error('effect.retention_basis_size_limit', current=0, required=reference.size, limit=max_bytes)
        return decode_basis(body, reference)

    @staticmethod
    def _same_request(receipt, kind, resource, intent):
        if (receipt.kind != kind or receipt.resource != resource
                or not same_effect_intent(receipt.intent, intent)):
            raise ExecutionFailure('effect.identity_conflict')

    def begin(self, scope_id, kind, effect_id, resource, intent, *, retention_basis=None):
        """Return (receipt, claimed); unknown is never a fresh mutation grant."""
        with self.lock:
            previous = self.lookup(effect_id)
            if previous is not None:
                self._same_request(previous, kind, resource, intent)
                if previous.status in {'confirmed', 'unknown'}:
                    self.pin(scope_id, effect_id)
                    return previous, False
            provider, _ = self._bound_provider()
            self._slot(effect_id, required=True, durable=provider is not None)
            ref = retention_basis.reference if retention_basis is not None else None
            if previous is not None and previous.retention_basis is not None:
                ref, intent = previous.retention_basis, previous.intent
            proposed = EffectReceipt(effect_id, kind, 'unknown', resource=resource, intent=intent, retention_basis=ref)
            begin = getattr(provider, 'begin', None)
            if ref is not None and provider is not None:
                if not callable(begin) or not callable(getattr(provider, 'read_retention_basis', None)):
                    raise ExecutionFailure('effect.retention_basis_invalid')
                receipt, claimed = begin(proposed, retention_basis=retention_basis)
                self._same_request(receipt, kind, resource, intent)
                self._remember(receipt)
            elif callable(begin):
                receipt, claimed = begin(proposed)
                self._same_request(receipt, kind, resource, intent)
                self._remember(receipt)
            else:
                if ref is not None and ref.sha256 not in self._retention_bases:
                    current, required = self._retention_basis_bytes, ref.size
                    if current + required > BASIS_LIMIT:
                        raise capacity_error('effect.retention_basis_capacity_exhausted',
                            current=current, required=required, limit=BASIS_LIMIT)
                    self._retention_bases[ref.sha256] = retention_basis.body
                    self._retention_basis_bytes += required
                receipt, claimed = self.save(proposed), True
            with self._cache_lock:
                self.pin(scope_id, effect_id)
                if claimed:
                    self._active[(scope_id, effect_id)] = uuid4().hex
            return receipt, claimed

    def finish(self, scope_id, effect_id):
        with self.lock:
            with self._cache_lock:
                lease_id = self._active.pop((scope_id, effect_id), None)
                self._closing.discard((scope_id, effect_id, lease_id))

    def update_intent(self, scope_id, effect_id, intent):
        with self.lock:
            with self._cache_lock:
                lease_id = self._active.get((scope_id, effect_id))
                if lease_id is None or (scope_id, effect_id, lease_id) in self._closing:
                    raise ExecutionFailure('effect.inactive_authority')
            previous = self.lookup(effect_id)
            if previous is None or previous.status != 'unknown':
                raise ExecutionFailure('effect.intent_already_settled')
            if (not valid_intent_update(previous.intent, intent)
                    or previous.retention_basis is not None and previous.intent != intent):
                raise ExecutionFailure('effect.intent_update_conflict')
            return self.save(replace(previous, intent=intent))

    def active_claims(self, scope_id):
        with self._cache_lock:
            return frozenset(EffectGrant(effect_id, self._receipts[effect_id].kind, lease_id,
                    self._receipts[effect_id].resource, self._receipts[effect_id].intent)
                for (selected_scope, effect_id), lease_id in self._active.items()
                if selected_scope == scope_id and effect_id in self._receipts
                    and (scope_id, effect_id, lease_id) not in self._closing)

    def reconciling_claims(self, scope_id):
        with self._cache_lock:
            return frozenset(grant for grant in self._reconciliation_scopes.get(scope_id, {}).values()
                if (scope_id, grant.effect_id, grant.lease_id) not in self._closing)

    def register_finalizer(self, scope_id, grant, callback):
        """Retain one live provider resource until it closes or its action ends."""
        key = scope_id, grant.effect_id, grant.lease_id
        token = uuid4().hex
        with self._cache_lock:
            active = self._active.get((scope_id, grant.effect_id)) == grant.lease_id
            reconciling = self._reconciliation_scopes.get(scope_id, {}).get(grant.effect_id) == grant
            if not (active or reconciling) or key in self._closing:
                raise ExecutionFailure('effect.inactive_authority')
            if self._resource_count >= min(self.capacity, 1024):
                raise ExecutionFailure('effect.state_capacity_exhausted', context={
                    'dimension': 'objects', 'current': self._resource_count, 'required': 1,
                    'projected': self._resource_count + 1, 'limit': min(self.capacity, 1024)})
            self._resources.setdefault(key, {})[token] = callback
            self._resource_count += 1
        def release():
            with self._cache_lock:
                resources = self._resources.get(key)
                if resources is not None and resources.pop(token, None) is not None:
                    self._resource_count -= 1
                    if not resources:
                        self._resources.pop(key)
        return release

    def finalize_resources(self, scope_id, effect_id, error=None, *, reconciliation=False):
        """Revoke new mutation access, then finish owned I/O before settlement."""
        with self._cache_lock:
            if reconciliation:
                grant = self._reconciliation_scopes.get(scope_id, {}).get(effect_id)
                lease_id = grant.lease_id if grant is not None else None
            else:
                lease_id = self._active.get((scope_id, effect_id))
            key = scope_id, effect_id, lease_id
            self._closing.add(key)
            resources = tuple(self._resources.pop(key, {}).values())
            self._resource_count -= len(resources)
        failure = None
        for callback in reversed(resources):
            try:
                callback(error)
            except BaseException as caught:
                failure = failure or caught
        if failure is not None:
            raise failure

    def start_reconciliation(self, receipt, *, scope_id=None):
        effect_id = receipt.effect_id
        with self._cache_lock:
            if effect_id in self._reconciling or any(key[1] == effect_id for key in self._active):
                return False
            self._reconciling.add(effect_id)
            if scope_id is not None:
                self._reconciliation_scopes.setdefault(scope_id, {})[effect_id] = EffectGrant(
                    effect_id, receipt.kind, uuid4().hex, receipt.resource, receipt.intent, reconciliation=True)
            return True

    def finish_reconciliation(self, effect_id, *, scope_id=None):
        with self._cache_lock:
            self._reconciling.discard(effect_id)
            if scope_id in self._reconciliation_scopes:
                values = self._reconciliation_scopes[scope_id]
                completed = values.pop(effect_id, None)
                if completed is not None:
                    self._closing.discard((scope_id, effect_id, completed.lease_id))
                if not values:
                    self._reconciliation_scopes.pop(scope_id)

    def preserve_after_failure(self, receipt):
        """A durable confirmation wins over a lost acknowledgement response."""
        with self.lock:
            provider, _ = self._bound_provider()
            try:
                authoritative = provider.get(receipt.effect_id) if provider is not None else None
            except Exception:
                authoritative = None
            if authoritative is not None and authoritative.status == 'confirmed':
                receipt = authoritative
            if self._slot(receipt.effect_id, required=False, durable=provider is not None):
                self._remember(receipt)
            return receipt

    def statistics(self):
        with self._cache_lock:
            return {'cached_receipts': len(self._receipts), 'capacity': self.capacity,
                    'active_claims': len(self._active), 'reconciling': len(self._reconciling),
                    'pinned_scopes': len(self._pins), 'open_resources': self._resource_count}
