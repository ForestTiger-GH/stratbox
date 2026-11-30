"""Reconcile exact uncertain occurrences through the same evidence boundary."""
from dataclasses import replace

from stratbox.shared.errors.failures import ExecutionFailure
from stratbox.core.effects import evidence


def reconcile_observation(state, previous, lookup, *, scope=None):
    effect_id = previous.effect_id
    scope_id = scope.scope_id if scope is not None else None
    if not state.start_reconciliation(effect_id, scope_id=scope_id, kind=previous.kind):
        return previous
    try:
        try:
            observation = lookup()
        except BaseException as error:
            if scope_id is not None:
                state.finalize_resources(scope_id, effect_id, error, reconciliation=True)
            raise
        else:
            if scope_id is not None:
                state.finalize_resources(scope_id, effect_id, reconciliation=True)
        with state.lock:
            current = state.lookup(effect_id)
            if current is not None and current.status == 'confirmed':
                return current
            previous = current or previous
            admitted = evidence.admit_evidence(previous, observation, source='lookup')
            if admitted.outcome in {'confirmed', 'rejected'}:
                recovered = state.save(replace(previous, status=admitted.outcome,
                    value=admitted.value, finding=admitted.finding,
                    evidence=evidence.evidence_summary(admitted.evidence)))
            else:
                recovered = None
        if recovered is None:
            if scope is not None and admitted.finding:
                scope.retain(scope.diagnostic(admitted.finding, stage='effect'))
            return previous
        if scope is not None:
            scope.record('effect.settled' if recovered.status == 'confirmed' else 'effect.rejected',
                effect_id=effect_id, effect_kind=previous.kind, outcome=recovered.status, reconciled=True)
        return recovered
    finally:
        state.finish_reconciliation(effect_id, scope_id=scope_id, kind=previous.kind)


def reconcile_effect(state, effect_id, lookup, *, scope=None):
    previous = state.lookup(effect_id)
    if previous is None:
        raise ExecutionFailure('effect.not_found')
    if previous.status == 'confirmed':
        return previous
    return reconcile_observation(state, previous, lambda: lookup(effect_id), scope=scope)
