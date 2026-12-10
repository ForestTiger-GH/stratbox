"""Claim, perform, qualify and settle one external effect occurrence."""
from dataclasses import replace

from stratbox.shared.errors.failures import ExecutionFailure
from stratbox.core.effects.contracts import EffectAdmission
from stratbox.core.effects import evidence
from stratbox.core.effects.reconciliation import reconcile_effect, reconcile_observation
from stratbox.core.effects.state.cache import EffectState
from stratbox.core.effects.state.retention_basis import prepare_basis
from stratbox.core.materials.references import same_physical_reference


class EffectOwner:
    """One protocol for memory and persistent effect authority.

    The execution coordinator supplies narrow bound ports. Provider actions,
    admission, diagnostic callbacks and mandatory facts run without effect or
    coordinator locks held by this owner.
    """

    def __init__(self, state_provider, *, capacity):
        self._state = EffectState(state_provider, capacity)

    def lookup(self, effect_id):
        return self._state.lookup(effect_id)

    def read_retention_basis(self, effect_id, *, max_bytes):
        return self._state.read_retention_basis(effect_id, max_bytes=max_bytes)

    def cached(self, effect_id):
        return self._state.cached(effect_id)

    def release_scope(self, scope_id):
        self._state.release_scope(scope_id)

    def release_scopes(self, prefix):
        self._state.release_scopes(prefix)

    def statistics(self):
        return self._state.statistics()

    def active_claims(self, scope_id):
        return self._state.active_claims(scope_id)

    def reconciling_claims(self, scope_id):
        return self._state.reconciling_claims(scope_id)

    def register_finalizer(self, scope_id, grant, callback):
        return self._state.register_finalizer(scope_id, grant, callback)

    def reconcile(self, effect_id, lookup, *, scope=None):
        if scope is not None:
            scope.checkpoint()
            scope.verify_providers()
            previous = self._state.lookup(effect_id)
            if previous is None:
                raise ExecutionFailure('effect.not_found')
            scope.admit(EffectAdmission.create(effect_id, previous.kind,
                previous.resource, previous.intent))
            self._state.pin(scope.scope_id, effect_id)
            scope.pin(effect_id)
        return reconcile_effect(self._state, effect_id, lookup, scope=scope)

    def update_intent(self, scope, effect_id, intent):
        scope.checkpoint()
        scope.verify_providers()
        receipt = self._state.update_intent(scope.scope_id, effect_id, intent)
        scope.record('effect.intent_updated', effect_id=effect_id, effect_kind=receipt.kind)
        return receipt

    def execute(self, scope, kind, effect_id, action, reconcile=None, resource=None, intent=None,
                retention_basis=None):
        scope.checkpoint()
        scope.verify_providers()
        prepared = None
        admitted_intent = intent
        if retention_basis is not None:
            if not same_physical_reference(intent, retention_basis) or kind != 'storage.write':
                raise ExecutionFailure('effect.retention_basis_invalid')
            previous = self._state.lookup(effect_id)
            if previous is not None:
                self._state._same_request(previous, kind, resource, intent)
                admitted_intent = previous.intent
            if previous is None or previous.status == 'rejected' and previous.retention_basis is None:
                prepared = prepare_basis(retention_basis, max_bytes=self._state.retention_basis_limit())
        elif reconcile is not None:
            previous = self._state.lookup(effect_id)
            if previous is not None:
                self._state._same_request(previous, kind, resource, intent)
                admitted_intent = previous.intent
        scope.admit(EffectAdmission.create(effect_id, kind, resource, admitted_intent,
            retention_basis_bytes=prepared.reference.size if prepared is not None else 0))
        previous, claimed = self._state.begin(scope.scope_id, kind, effect_id, resource, intent,
            retention_basis=prepared)
        try:
            scope.pin(effect_id)
            if not claimed:
                if previous.status == 'confirmed' or reconcile is None:
                    return previous
                return reconcile_observation(self._state, previous,
                    lambda: reconcile(previous), scope=scope)
            try:
                scope.checkpoint()
                scope.verify_providers()
                try:
                    value = action()
                except BaseException as error:
                    self._state.finalize_resources(scope.scope_id, effect_id, error)
                    raise
                else:
                    self._state.finalize_resources(scope.scope_id, effect_id)
                action_error = None
            except Exception as error:
                from stratbox.core.storage.filestore import MutationRejected
                status = 'rejected' if isinstance(error, MutationRejected) else 'unknown'
                occurrence = scope.failure(error, stage='effect')
                action_error = (status, occurrence)
            latest = self._state.lookup(effect_id)
            if latest is None:
                raise ExecutionFailure('effect.authority_disappeared')
            if latest.status == 'confirmed':
                return latest
            if action_error is None:
                admitted = evidence.admit_evidence(latest, value, source='action')
                receipt = replace(latest,
                    status=admitted.outcome if admitted.outcome in {'confirmed', 'rejected'} else 'unknown',
                    value=admitted.value, finding=admitted.finding,
                    evidence=evidence.evidence_summary(admitted.evidence))
            else:
                occurrence = action_error[1]
                receipt = replace(latest, status=action_error[0], value=None, finding=occurrence.code,
                    diagnostic_refs=(occurrence.diagnostic_id,), evidence=None)
            try:
                receipt = self._state.save(receipt)
            except Exception as error:
                cause = scope.failure(error, stage='effect_persistence')
                occurrence = scope.diagnostic('effect.acknowledgement_persistence_failed',
                    stage='effect_persistence', cause_refs=(cause.diagnostic_id,), outcome='unknown')
                scope.retain(occurrence)
                receipt = self._state.preserve_after_failure(replace(latest,
                    status='unknown', value=None, finding=occurrence.code,
                    diagnostic_refs=(occurrence.diagnostic_id,), evidence=None))
            event = ('effect.settled' if receipt.status == 'confirmed' else
                     'effect.rejected' if receipt.status == 'rejected' else 'effect.unknown')
            scope.record(event, effect_id=effect_id, effect_kind=kind, outcome=receipt.status,
                         diagnostic_refs=receipt.diagnostic_refs)
            return receipt
        finally:
            self._state.finish(scope.scope_id, effect_id)
