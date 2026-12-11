"""A control receipt is a boundary between graph evaluation and new work."""

from threading import Event

import pytest

from plan_helpers import authored_plan
from stratbox.actions.model import Condition, MethodRef, PortContract
from stratbox.actions.plan.models import (
    BoundCommand, CommandTask, MapTask, PreparedPlan, PreparedScope, TemplateInput, ValueRef,
)
from stratbox.core.execution.service import ExecutionService
from stratbox.core.storage.evidence.store import StateEvidenceStore
from stratbox.shared.errors import StratboxValueError


def echo(inputs, settings, context):
    return {'value': inputs['value']}


def mapped():
    port = PortContract('value')
    command = BoundCommand('command.fixture.gc_state', MethodRef(__name__ + ':echo'), {},
        {'value': port}, {'value': port})
    member = CommandTask('echo', command, {'value': TemplateInput('item')})
    template = PreparedPlan('fixture.gc_template', (member,), (), {'value': ValueRef('echo')},
        'template', 'build')
    task = MapTask('map', template, (12, 12), item_output='value', window=1, scope_id='batch')
    plan = PreparedPlan('fixture.gc_state', (task,), (), {'items': ValueRef('map', 'items')}, 'plan', 'build')
    return authored_plan(plan)


@pytest.mark.parametrize('point', ['reserve', 'append'])
@pytest.mark.parametrize('scope_id', [None, 'batch'])
def test_control_cancellation_cannot_apply_a_pending_receipt(monkeypatch, point, scope_id):
    entered, resume = Event(), Event()

    def gate():
        entered.set()
        assert resume.wait(5)

    with StateEvidenceStore.memory() as store, ExecutionService(store=store) as service:
        append = store._backend.append
        reserve = store._backend.reserve_work

        def append_control(**record):
            if point == 'append' and record['kind'] == 'graph.control_decided':
                gate()
            return append(**record)

        def reserve_control(lease_id, **capacity):
            result = reserve(lease_id, **capacity)
            if point == 'reserve' and lease_id.startswith('control:'):
                gate()
            return result

        monkeypatch.setattr(store._backend, 'append', append_control)
        monkeypatch.setattr(store._backend, 'reserve_work', reserve_control)
        handle = service.submit(mapped())
        try:
            assert entered.wait(5)
            assert handle.snapshot()['tasks'] == {'map': 'pending'}
            assert handle.workload_snapshot().workload.registered_commands == 0
            assert handle.cancel(scope_id)
        finally:
            resume.set()

        with handle.result(5) as result:
            assert result.outcome == ('cancelled' if scope_id is None else 'failed')
            assert handle.snapshot()['tasks'] == {'map': 'cancelled'}
            snapshot = handle.workload_snapshot()
            assert snapshot.expansion.registered_map_members == snapshot.expansion.known_map_members == 0
            facts = service.journal.read(run_id=handle.run_id)
            assert sum(fact.kind == 'graph.control_decided' for fact in facts) == (point == 'append')
            assert not any(fact.kind in {'instance.admitted', 'work.started'} for fact in facts)
        assert store.usage()['work_reservations'] == 0
        assert service.value_statistics()['owners'] == 0


@pytest.mark.parametrize('oversized', [False, True])
def test_control_append_refusal_preserves_terminal_fact(monkeypatch, oversized):
    with StateEvidenceStore.memory() as store, ExecutionService(store=store) as service:
        append = store._backend.append

        def append_control(**record):
            if record['kind'] == 'graph.control_decided':
                if oversized:
                    raise StratboxValueError('journal.record_limit', context={'actual_bytes': 1200, 'limit_bytes': 1000})
                raise OSError('fixture refused the control receipt')
            return append(**record)

        monkeypatch.setattr(store._backend, 'append', append_control)
        handle = service.submit(mapped())
        with handle.result(5) as result:
            assert result.outcome == 'failed'
            assert handle.workload_snapshot().workload.registered_commands == 0
            expected = 'graph.control_limit' if oversized else 'journal.publication_failed'
            assert expected in result.diagnostic_codes
            if oversized:
                finding = next(item for item in result.diagnostics if item.code == expected)
                assert finding.context['dimension'] == 'decision_bytes'
                assert finding.context['current'] == 1200
                assert finding.context['limit'] == 1000
        facts = service.journal.read(run_id=handle.run_id)
        assert facts[-1].kind == 'run.finished'
        assert facts[-1].data['journal_failed'] is (not oversized)
        assert not any(fact.kind in {'graph.control_decided', 'instance.admitted', 'work.started'} for fact in facts)
        assert store.usage()['work_reservations'] == 0
        assert service.value_statistics()['owners'] == 0


def test_scope_only_control_can_be_cancelled_during_finalization(monkeypatch):
    entered, resume = Event(), Event()
    scope = PreparedScope('outer', 'fixture.scope', 'operation', None, {'value': 1},
        {'value': PortContract('value')}, condition=Condition(True))
    plan = authored_plan(PreparedPlan('fixture.scope', (), (scope,), {'value': 1}, 'plan', 'build'))

    with StateEvidenceStore.memory() as store, ExecutionService(store=store) as service:
        append = store._backend.append

        def append_control(**record):
            if record['kind'] == 'graph.control_decided':
                entered.set()
                assert resume.wait(5)
            return append(**record)

        monkeypatch.setattr(store._backend, 'append', append_control)
        handle = service.submit(plan)
        try:
            assert entered.wait(5)
            assert handle.workload_snapshot().phase == 'finishing'
            assert handle.cancel()
        finally:
            resume.set()

        with handle.result(5) as result:
            assert result.outcome == 'cancelled'
            assert not result.outputs
        facts = service.journal.read(run_id=handle.run_id)
        assert any(fact.kind == 'graph.control_decided' for fact in facts)
        assert not any(fact.kind == 'acceptance.committed' for fact in facts)
        assert store.usage()['work_reservations'] == 0


def test_control_capacity_refusal_preserves_the_run_terminal_reserve():
    with StateEvidenceStore.memory(capacity=4) as store, ExecutionService(store=store) as service:
        handle = service.submit(mapped())
        with handle.result(5) as result:
            assert result.outcome == 'failed'
            assert {'journal.capacity_exhausted', 'evidence.capacity_exhausted'}.intersection(result.diagnostic_codes)
            assert handle.workload_snapshot().workload.registered_commands == 0
        facts = service.journal.read(run_id=handle.run_id)
        assert facts[-1].kind == 'run.finished'
        assert not facts[-1].data['journal_failed']
        assert not any(fact.kind == 'graph.control_decided' for fact in facts)
        assert store.usage()['work_reservations'] == 0


def test_confirmed_control_receipt_and_distinct_members_remain_linked_after_reopen(tmp_path):
    directory = tmp_path / 'evidence'
    with StateEvidenceStore.open(directory) as store, ExecutionService(store=store) as service:
        handle = service.submit(mapped())
        with handle.result(5) as result:
            assert result.outcome == 'succeeded'
            assert result.output('items') == (12, 12)
        assert store.usage()['work_reservations'] == 0

    with StateEvidenceStore.open(directory) as store:
        facts = store.journal.read(run_id=handle.run_id)
        receipt, = (fact for fact in facts if fact.kind == 'graph.control_decided')
        instances = tuple(fact for fact in facts if fact.kind == 'instance.admitted')
        completed, = (fact for fact in facts if fact.kind == 'map.completed')
        assert store.evidence.resolve_fact(receipt) == receipt
        assert 'details_ref' not in receipt.data
        assert receipt.scope_id == completed.scope_id == 'batch'
        assert receipt.data['kind'] == 'map' and receipt.data['task_id'] == 'map'
        assert len(instances) == receipt.data['selection']['count'] == 2
        assert completed.data['decision_id'] == receipt.data['decision_id']
        assert all(receipt.sequence < instance.sequence < completed.sequence for instance in instances)
        assert all(instance.data['decision_id'] == receipt.data['decision_id'] for instance in instances)
        assert tuple(instance.data['member_index'] for instance in instances) == (0, 1)
        assert len({instance.data['member_binding_identity'] for instance in instances}) == 2
