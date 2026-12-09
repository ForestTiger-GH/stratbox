"""Durable effect I/O cannot stall unrelated coordinator observations."""
from concurrent.futures import ThreadPoolExecutor
from threading import Event

from plan_helpers import authored_plan

from stratbox.actions.model import MethodRef, PortContract, ReuseContract
from stratbox.actions.plan.models import BoundCommand, CommandTask, PreparedPlan, ValueRef
from stratbox.core.effects.state import FileEffectState
from stratbox.core.execution.contracts import ExecutionSettings
from stratbox.core.execution.service import ExecutionService


GATES = {}


def settled_then_wait(inputs, settings, context):
    receipt = context.effect('test.write', 'completed',
        lambda: {'status': 'confirmed', 'effect_id': 'completed'})
    assert receipt.status == 'confirmed'
    GATES['effect_ready'].set()
    assert GATES['finish_effect'].wait(5)
    return {'value': 1}


def unrelated_wait(inputs, settings, context):
    GATES['other_ready'].set()
    assert GATES['finish_other'].wait(5)
    context.checkpoint()
    return {'value': 2}


def plan(handler, *, effects=()):
    command = BoundCommand('command.fixture.' + handler, MethodRef(__name__ + ':' + handler), {}, {},
        {'value': PortContract('integer', int)}, effects=frozenset(effects),
        reuse=ReuseContract(shareable=False))
    return authored_plan(PreparedPlan('effects-observation', (CommandTask('work', command, {}),), (),
        {'value': ValueRef('work', 'value')}, 'effects-observation', 'fixture-build'))


def test_blocked_ledger_lookup_leaves_unrelated_status_cancel_and_metrics_responsive(tmp_path, monkeypatch):
    GATES.clear()
    GATES.update({key: Event() for key in ('effect_ready', 'finish_effect', 'other_ready', 'finish_other')})
    ledger = FileEffectState(tmp_path / 'effects')
    ledger_entered, ledger_release, settlement_observed = Event(), Event(), Event()
    original_get = ledger.get

    def blocked_get(identity):
        if identity == 'blocked-observation':
            ledger_entered.set()
            assert ledger_release.wait(5)
        return original_get(identity)

    monkeypatch.setattr(ledger, 'get', blocked_get)
    with ExecutionService(settings=ExecutionSettings(max_workers=2), providers={'effect_state': ledger}) as service:
        with ThreadPoolExecutor(2) as pool:
            try:
                first = service.submit(plan('settled_then_wait', effects=('test.write',)))
                assert GATES['effect_ready'].wait(5)
                other = service.submit(plan('unrelated_wait'))
                assert GATES['other_ready'].wait(5)
                lookup = pool.submit(service.lookup_effect, 'blocked-observation')
                assert ledger_entered.wait(5)
                owner = service._coordinator.effects
                original_cached = owner.cached

                def observed_cache(identity):
                    if identity == 'completed':
                        settlement_observed.set()
                    return original_cached(identity)

                monkeypatch.setattr(owner, 'cached', observed_cache)
                GATES['finish_effect'].set()
                assert settlement_observed.wait(5)

                def observe_and_cancel():
                    snapshot = other.snapshot()
                    other.cancel()
                    metrics = service.statistics()
                    with first.result(2) as result:
                        assert result.outcome == 'succeeded'
                        assert result.effects['completed'].status == 'confirmed'
                    return snapshot, metrics

                snapshot, metrics = pool.submit(observe_and_cancel).result(timeout=2)
                assert 'running' in snapshot['tasks'].values()
                assert metrics['effects']['cached_receipts'] == 1
                assert not ledger_release.is_set() and not lookup.done()
            finally:
                ledger_release.set()
                for gate in GATES.values():
                    gate.set()
            assert lookup.result(timeout=2) is None
            with other.result(2) as result:
                assert result.outcome == 'cancelled'


def test_progress_reports_settled_commands_while_an_effect_receipt_is_being_verified(monkeypatch):
    GATES.clear()
    GATES.update({key: Event() for key in ('effect_ready', 'finish_effect')})
    lookup_entered, lookup_release = Event(), Event()

    with ExecutionService() as service, ThreadPoolExecutor(1) as pool:
        handle = service.submit(plan('settled_then_wait', effects=('test.write',)))
        try:
            assert GATES['effect_ready'].wait(5)
            owner = service._coordinator.effects
            cached = owner.cached

            def unavailable_receipt(identity):
                assert identity == 'completed'
                lookup_entered.set()
                assert lookup_release.wait(5)
                raise OSError('The effect evidence provider did not respond')

            monkeypatch.setattr(owner, 'cached', lambda identity: None if identity == 'completed' else cached(identity))
            monkeypatch.setattr(owner, 'lookup', unavailable_receipt)
            GATES['finish_effect'].set()
            assert lookup_entered.wait(5)
            finishing = pool.submit(handle.progress, group_by='command').result(2)
            assert finishing.phase == 'finishing' and finishing.finalization_status == 'in_progress'
            assert finishing.run_outcome is None and not handle.done()
            assert finishing.total.succeeded_fraction == finishing.total.settled_fraction == 1
            assert finishing.rows[0].counts == finishing.total
        finally:
            GATES['finish_effect'].set()
            lookup_release.set()
        with handle.result(3) as result:
            assert result.outcome == 'unknown'
            assert result.unresolved_effect_ids == ('completed',)
            assert 'effect.lookup_unavailable' in result.diagnostic_codes
            terminal = handle.progress(group_by='command')
            assert terminal.phase == terminal.finalization_status == 'finished'
            assert terminal.run_outcome == 'unknown' and terminal.total == finishing.total

