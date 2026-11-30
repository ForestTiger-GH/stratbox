"""Independent effect authority survives concurrency and occurrence failures."""
from concurrent.futures import ThreadPoolExecutor
from dataclasses import replace
from threading import Event

import pytest

from stratbox.core.effects.contracts import EffectScope
from stratbox.core.effects.execution import EffectOwner
from stratbox.core.effects.state import FileEffectState
from stratbox.core.observability.diagnostics import diagnostic_for, normalize_exception
from stratbox.shared.errors.failures import ExecutionFailure


def scope(identifier, *, record=None, pin=None, admit=None):
    return EffectScope(identifier, checkpoint=lambda: None,
        admit=admit or (lambda request: None), verify_providers=lambda: None,
        record=record or (lambda event, **data: None),
        failure=lambda error, **kwargs: normalize_exception(error)[-1],
        diagnostic=lambda code, stage='effect', **kwargs: diagnostic_for(code, **kwargs),
        retain=lambda occurrence: None, pin=pin or (lambda identity: None))


@pytest.mark.parametrize('persistent', (False, True))
def test_parallel_exact_consumers_have_one_mutation_and_independent_links(tmp_path, persistent):
    ledger = FileEffectState(tmp_path) if persistent else None
    owner = EffectOwner(lambda: ledger, capacity=10)
    started, finish, calls, links = Event(), Event(), [], []
    first = scope('run-one/task', pin=lambda identity: links.append(('one', identity)))
    second = scope('run-two/task', pin=lambda identity: links.append(('two', identity)))

    def action():
        calls.append('write')
        started.set()
        assert finish.wait(5)
        return {'status': 'confirmed', 'effect_id': 'one'}

    with ThreadPoolExecutor(2) as pool:
        pending = pool.submit(owner.execute, first, 'test.write', 'one', action,
                              resource='exact', intent={'bytes': 'one'})
        assert started.wait(5)
        joined = owner.execute(second, 'test.write', 'one', action,
                               resource='exact', intent={'bytes': 'one'})
        assert joined.status == 'unknown'
        assert owner.lookup('one').status == 'unknown'
        finish.set()
        confirmed = pending.result(timeout=5)
    assert confirmed.status == 'confirmed'
    assert calls == ['write'] and set(links) == {('one', 'one'), ('two', 'one')}
    assert owner.execute(second, 'test.write', 'one', action,
        resource='exact', intent={'bytes': 'one'}) == confirmed
    assert calls == ['write']


def test_conflicting_intent_is_refused_before_second_action():
    owner, calls = EffectOwner(lambda: None, capacity=10), []
    occurrence = scope('run/task')
    owner.execute(occurrence, 'test.write', 'one',
        lambda: calls.append('first') or {'status': 'confirmed'}, intent={'bytes': 'one'})
    with pytest.raises(ExecutionFailure, match='effect.identity_conflict'):
        owner.execute(occurrence, 'test.write', 'one',
            lambda: calls.append('second'), intent={'bytes': 'other'})
    assert calls == ['first']


def test_lost_response_stays_unknown_without_blind_repeat(tmp_path):
    ledger, calls = FileEffectState(tmp_path), []
    owner = EffectOwner(lambda: ledger, capacity=10)

    def uncertain():
        calls.append('external-write')
        raise OSError('reply lost after mutation')

    first = owner.execute(scope('first'), 'test.write', 'one', uncertain)
    second = owner.execute(scope('second'), 'test.write', 'one', uncertain)
    assert first.status == second.status == ledger.get('one').status == 'unknown'
    assert calls == ['external-write']
    final = owner.reconcile('one', lambda identity: {'status': 'confirmed', 'effect_id': identity})
    assert final.status == ledger.get('one').status == 'confirmed'


def test_acknowledgement_failure_keeps_actual_durable_confirmation(tmp_path, monkeypatch):
    ledger = FileEffectState(tmp_path)
    owner = EffectOwner(lambda: ledger, capacity=10)
    put = ledger.put

    def lost_reply(receipt):
        put(receipt)
        raise OSError('durable commit response lost')

    monkeypatch.setattr(ledger, 'put', lost_reply)
    receipt = owner.execute(scope('one'), 'test.write', 'one', lambda: {'status': 'confirmed'})
    assert receipt.status == ledger.get('one').status == 'confirmed'
    assert owner.statistics()['active_claims'] == 0


def test_mandatory_fact_failure_does_not_erase_effect_certainty(tmp_path):
    ledger = FileEffectState(tmp_path)
    owner = EffectOwner(lambda: ledger, capacity=10)

    def fail_fact(event, **data):
        raise OSError('mandatory journal unavailable')

    with pytest.raises(OSError, match='mandatory journal'):
        owner.execute(scope('one', record=fail_fact), 'test.write', 'one',
                      lambda: {'status': 'confirmed'})
    assert owner.lookup('one').status == ledger.get('one').status == 'confirmed'
    assert owner.statistics()['active_claims'] == 0


def test_intent_refinement_belongs_only_to_current_exact_occurrence():
    owner = EffectOwner(lambda: None, capacity=10)
    active, sibling = scope('run/task-one'), scope('run/task-two')

    def perform():
        with pytest.raises(ExecutionFailure, match='inactive_authority'):
            owner.update_intent(sibling, 'one', {'bytes': 'one', 'observed': 'exact'})
        owner.update_intent(active, 'one', {'bytes': 'one', 'observed': 'exact'})
        return {'status': 'confirmed'}

    receipt = owner.execute(active, 'test.write', 'one', perform, intent={'bytes': 'one'})
    assert receipt.status == 'confirmed' and receipt.intent['observed'] == 'exact'
    with pytest.raises(ExecutionFailure, match='inactive_authority'):
        owner.update_intent(active, 'one', receipt.intent)


def test_scope_callback_failure_releases_refinement_authority():
    owner = EffectOwner(lambda: None, capacity=10)

    def pin_failure(identity):
        raise RuntimeError('logical owner disappeared')

    with pytest.raises(RuntimeError, match='logical owner'):
        owner.execute(scope('one', pin=pin_failure), 'test.write', 'one', lambda: None)
    assert owner.lookup('one').status == 'unknown'
    assert owner.statistics()['active_claims'] == 0


def test_reconciliation_is_admitted_before_provider_lookup(tmp_path):
    ledger = FileEffectState(tmp_path)
    owner = EffectOwner(lambda: ledger, capacity=10)
    def uncertain():
        raise OSError('unknown external outcome')
    owner.execute(scope('first'), 'test.write', 'one', uncertain)
    calls = []

    def refuse(request):
        raise ExecutionFailure('effect.undeclared', context={'subject': request.kind})

    with pytest.raises(ExecutionFailure, match='effect.undeclared'):
        owner.reconcile('one', lambda identity: calls.append(identity), scope=scope('second', admit=refuse))
    assert not calls and ledger.get('one').status == 'unknown'
