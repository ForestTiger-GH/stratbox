"""Composition rollback and finite invocation/result capabilities."""
from dataclasses import replace

import pytest

from plan_helpers import authored_plan
from stratbox.actions.catalog import ActionCatalog, DomainCatalog
from stratbox.actions.model import CommandDefinition, LogicalOutputPolicy, MethodRef, PortContract
from stratbox.actions.plan.models import BoundCommand, CommandTask, PreparedPlan, ValueRef
from stratbox.actions.plan.seal import seal_plan, verify_plan
from stratbox.core.execution.service import ExecutionService
from stratbox.shared.errors.failures import ExecutionFailure
from stratbox.sdk import StrategyBox


CAPTURED = []


def capture(inputs, settings, context):
    CAPTURED.append(context)
    return {'value': inputs['value']}


def test_context_and_results_expose_only_scoped_runtime_capabilities():
    CAPTURED.clear()
    command = BoundCommand('command.fixture.capabilities', MethodRef(__name__ + ':capture'), {},
        {'value': PortContract('integer', int)}, {'value': PortContract('integer', int)})
    plan = authored_plan(PreparedPlan('capabilities', (CommandTask('work', command, {'value': 7}),), (),
        {'value': ValueRef('work')}, 'capabilities', 'test'))
    with ExecutionService() as service:
        handle = service.submit(plan)
        with handle.result(3) as result:
            snapshot = handle.snapshot()
            original_snapshot = handle.snapshot()
            for key in ('tasks', 'scopes', 'resources', 'waiting_tickets'):
                snapshot[key].clear()
                snapshot[key]['injected'] = 'client mutation'
            assert handle.snapshot() == original_snapshot
            context = CAPTURED.pop()
            assert result.output() == 7
            for obj in (context, handle, result):
                assert all(not hasattr(obj, name) for name in ('service', '_service', 'run', '_run', 'task', '_task'))
            assert context.run_id == handle.run_id == result.run_id
            assert context.task_id == 'work'
            run = service._coordinator._runs[result.run_id]
        assert handle.snapshot()['done']
        assert service.statistics()['open_runs'] == 0
        # Terminal handles preserve status without holding rich acceptance data.
        assert all(not task.output_records and not task.output_uses for task in run.tasks.values())


def test_composition_failure_releases_created_pool_and_staging(monkeypatch):
    from stratbox.core.execution import scheduling
    from stratbox.core.execution.graph import engine
    from stratbox.core.storage import staged_values
    pools, stores = [], []
    original_scheduling, original_store = scheduling.Scheduling, staged_values.StagedValueStore

    def schedule(settings):
        value = original_scheduling(settings)
        pools.append(value.pool)
        return value

    def stage(**options):
        value = original_store(**options)
        stores.append(value)
        return value

    def reject_graph(**ports):
        raise RuntimeError('controlled composition failure')

    monkeypatch.setattr(scheduling, 'Scheduling', schedule)
    monkeypatch.setattr(staged_values, 'StagedValueStore', stage)
    monkeypatch.setattr(engine, 'GraphEngine', reject_graph)
    with pytest.raises(RuntimeError, match='controlled composition failure'):
        ExecutionService()
    assert len(pools) == len(stores) == 1
    assert pools[0]._shutdown
    assert stores[0].status()['draining']
    assert not stores[0].directory.exists()


@pytest.mark.parametrize('field', ('logical_output', 'qualified_method'))
def test_resealed_policy_or_method_authority_cannot_override_selected_catalog(field):
    definition = CommandDefinition('command.fixture.policy_seal', method=MethodRef(__name__ + ':capture'),
        inputs={'value': PortContract('integer', int)}, outputs={'value': PortContract('integer', int)})
    with StrategyBox(catalog=ActionCatalog({definition.id: definition}), domains=DomainCatalog({})) as box:
        original = box.prepare(definition.id, inputs={'value': 3})
        task = original.tasks[0]
        changed = replace(task.command, **{field: LogicalOutputPolicy(authority='validation')
            if field == 'logical_output' else not task.command.qualified_method})
        altered = replace(original, tasks=(replace(task, command=changed),))
        with pytest.raises(ValueError, match='plan.identity_mismatch'):
            verify_plan(altered)
        altered = seal_plan(altered)
        assert altered.fingerprint != original.fingerprint
        with pytest.raises(ExecutionFailure, match='plan.catalog_mismatch'):
            box.run(altered)
