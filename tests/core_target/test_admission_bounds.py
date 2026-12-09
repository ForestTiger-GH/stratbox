"""Admission owns bounded immutable plans before publishing any accepted run."""
from plan_helpers import authored_plan
from concurrent.futures import ThreadPoolExecutor
from dataclasses import replace
from threading import Event

import pandas as pd
import pytest

from stratbox.actions.model import MethodRef,PortContract,ReuseContract,SemanticPredicate
from stratbox.actions.plan.models import (
    BoundCommand, CommandTask, DispatchTask, MapTask, PreparedPlan, RepeatTask, TemplateInput, ValueRef,
)
from stratbox.core.execution.admission.binding import assess_constraints
from stratbox.core.execution.service import ExecutionService
from stratbox.core.execution.contracts import CommandCompletion, ExecutionSettings
from stratbox.core.storage.evidence.store import StateEvidenceStore
from stratbox.shared.errors.failures import ExecutionFailure

ENTERED=Event()
RELEASE=Event()


def blocked(inputs,settings,context):
    ENTERED.set()
    assert RELEASE.wait(3)
    return {'value':inputs['value']}


def blocked_unknown(inputs, settings, context):
    ENTERED.set()
    assert RELEASE.wait(5)
    return CommandCompletion({}, 'unknown')


def echo(inputs,settings,context): return {'value':inputs['value']}


def object_cell(inputs,settings,context): return {'value':inputs['value'].iat[0,0][0]}


def task(name='echo',value=1,*,task_id='work',resources=None):
    command=BoundCommand('command.test.'+name,MethodRef(__name__+':'+name),None,
        {'value':PortContract('value')},{'value':PortContract('value')},
        resources=resources or {'cpu':1},reuse=ReuseContract(shareable=False,completed=False))
    return CommandTask(task_id,command,{'value':value})


def plan(*tasks):
    return authored_plan(PreparedPlan('test.admission',tasks,(),{'value':ValueRef(tasks[-1].task_id)},'plan','build'))


@pytest.fixture(autouse=True)
def gates():
    ENTERED.clear();RELEASE.clear()
    yield
    RELEASE.set()


def test_graph_count_limit_precedes_snapshot_and_journal(monkeypatch):
    import stratbox.core.execution.coordinator.engine as module
    oversized=plan(*(task(task_id='node'+str(index)) for index in range(6)))
    with ExecutionService(settings=ExecutionSettings(max_plan_nodes=5)) as service:
        monkeypatch.setattr(module,'snapshot_plan',lambda _:pytest.fail('An oversized plan was copied'))
        with pytest.raises(ExecutionFailure,match='admission.plan_nodes'):service.submit(oversized)
        assert not service._coordinator._runs and not service.journal.read()
        assert service._coordinator.admission.plan_bytes==service._coordinator.admission.plan_nodes==service._coordinator._admitting==0


def test_literal_byte_limit_precedes_retention_and_journal():
    with ExecutionService(settings=ExecutionSettings(max_plan_bytes=10000)) as service:
        with pytest.raises(ExecutionFailure,match='admission.plan_bytes'):service.submit(plan(task(value=b'x'*20000)))
        assert not service._coordinator._runs and not service.journal.read()


@pytest.mark.parametrize('factory',(lambda data:memoryview(data),lambda data:bytearray(data)))
def test_buffer_storage_cannot_hide_behind_a_small_view(factory):
    with ExecutionService(settings=ExecutionSettings(max_plan_bytes=10000)) as service:
        with pytest.raises(ExecutionFailure,match='admission.plan_bytes'):
            service.submit(plan(task(value=factory(b'x'*20000))))
        assert not service.journal.read()


def test_slot_payload_storage_is_included_before_copy():
    class Carrier:
        __slots__=('buffer',)
        def __init__(self,data):self.buffer=data
    with ExecutionService(settings=ExecutionSettings(max_plan_bytes=10000)) as service:
        with pytest.raises(ExecutionFailure,match='admission.plan_bytes'):
            service.submit(plan(task(value=Carrier(b'x'*20000))))
        assert not service.journal.read()


def test_nested_templates_count_even_before_any_dynamic_expansion():
    nested=plan(*(task(task_id='nested'+str(index)) for index in range(8)))
    mapped=MapTask('map',nested,(1,),item_output='value')
    with ExecutionService(settings=ExecutionSettings(max_plan_nodes=5)) as service:
        with pytest.raises(ExecutionFailure,match='admission.plan_nodes'):service.submit(plan(mapped))
        assert not service.journal.read()


def test_pending_limit_rejects_atomically_then_releases():
    with ExecutionService(settings=ExecutionSettings(active_runs=1,max_pending_runs=1)) as service:
        running=service.submit(plan(task('blocked')))
        assert ENTERED.wait(1)
        queued=service.submit(plan(task(value=2)))
        before=service.journal.read()
        with pytest.raises(ExecutionFailure,match='admission.pending_runs'):service.submit(plan(task(value=3)))
        assert service.journal.read()==before
        RELEASE.set()
        assert running.result(2).outcome==queued.result(2).outcome=='succeeded'


def test_aggregate_plan_bytes_include_queued_literals():
    settings=ExecutionSettings(active_runs=1,max_pending_runs=20,max_admitted_plan_bytes=24000)
    with ExecutionService(settings=settings) as service:
        running=service.submit(plan(task('blocked')))
        assert ENTERED.wait(1)
        handles=[]
        for index in range(20):
            before=service.journal.read()
            try:handles.append(service.submit(plan(task(value=b'x'*8000))))
            except ExecutionFailure as error:
                assert error.code=='admission.total_plan_bytes'
                assert service.journal.read()==before
                break
        else:pytest.fail('Queued payloads were not bounded')
        assert handles and service._coordinator.admission.plan_bytes<=24000
        RELEASE.set()
        running.result(2).close()
        for handle in handles:handle.result(2).close()
        assert service._coordinator.admission.plan_bytes==service._coordinator.admission.plan_nodes==0


def test_completed_open_results_also_bound_service_owners():
    with ExecutionService(settings=ExecutionSettings(max_open_runs=2)) as service:
        first=service.run(plan(task(value=1)));second=service.run(plan(task(value=2)))
        before=service.journal.read()
        with pytest.raises(ExecutionFailure,match='admission.open_runs'):service.submit(plan(task(value=3)))
        assert service.journal.read()==before
        first.close()
        assert service.run(plan(task(value=3))).output()==3
        second.close()


def test_queued_scientific_payload_is_detached_including_object_cells():
    frame=pd.DataFrame({'data':pd.Series([[7]],dtype=object)})
    queued_plan=plan(task('object_cell',frame))
    with ExecutionService(settings=ExecutionSettings(active_runs=1)) as service:
        running=service.submit(plan(task('blocked')))
        assert ENTERED.wait(1)
        queued=service.submit(queued_plan)
        queued_plan.tasks[0].inputs['value'].iat[0,0][0]=999
        RELEASE.set()
        assert running.result(2).outcome=='succeeded'
        assert queued.result(2).output()==7


def test_dynamic_slice_limit_inserts_no_partial_children():
    template=plan(task(value=TemplateInput('item'),task_id='first'),task(value=1,task_id='second'))
    mapped=MapTask('map',template,(1,),item_output='value')
    with ExecutionService(settings=ExecutionSettings(max_plan_nodes=6)) as service:
        prepared=authored_plan(replace(plan(mapped),outputs={'items':ValueRef('map','items')}))
        handle=service.submit(prepared);result=handle.result(2)
        assert result.outcome=='failed'
        assert 'admission.plan_nodes' in result.diagnostic_codes
        assert tuple(handle.snapshot()['tasks'])==('map',)


def dynamic_plan(kind, handler='echo'):
    template = plan(task(handler, value=TemplateInput('item'), task_id='first'),
                    task(value=ValueRef('first'), task_id='second'))
    if kind == 'map':
        structural = MapTask('map', template, (1, 2), item_output='value', window=1, scope_id='batch')
        step, output = 'item0', 'items'
    elif kind == 'repeat':
        structural = RepeatTask('repeat', template, 1, state_input='item', state_output='value',
                                stop=SemanticPredicate('', 'minimum', 2), max_passes=2, scope_id='batch')
        step, output = 'pass1', 'state'
    else:
        structural = DispatchTask('dispatch', 'fixture.dat', {'file': template}, input_name='item',
                                  output_port='value', selector_kind='acquisition_kind', scope_id='batch')
        step, output = 'file', 'value'
    children = tuple(f'{kind}/{step}/{name}' for name in ('first', 'second'))
    prepared = authored_plan(replace(plan(structural), outputs={'value': ValueRef(kind, output)}))
    return prepared, children


@pytest.mark.parametrize('kind', ['map', 'repeat', 'dispatch'])
@pytest.mark.parametrize('scope_id', [None, 'batch'])
@pytest.mark.parametrize('point', ['guard', 'reservation', 'append'])
def test_dynamic_slice_cancellation_has_one_registration_boundary(monkeypatch, kind, scope_id, point):
    entered, release = Event(), Event()
    prepared, children = dynamic_plan(kind)

    def gate():
        entered.set()
        assert release.wait(5), 'Controlled instance admission was not released'

    def guard(context):
        if point == 'guard' and context.phase == 'instance':
            gate()
        return assess_constraints(context)

    with StateEvidenceStore.memory() as journal, ExecutionService(store=journal, admission_guard=guard) as service:
        append = journal._backend.append
        reserve = journal._backend.reserve_work

        def append_instance(**record):
            if point == 'append' and record['kind'] == 'instance.admitted':
                gate()
            return append(**record)

        def reserve_instance(lease_id, **capacity):
            result = reserve(lease_id, **capacity)
            if point == 'reservation' and lease_id.startswith('instance:'):
                gate()
            return result

        monkeypatch.setattr(journal._backend, 'append', append_instance)
        monkeypatch.setattr(journal._backend, 'reserve_work', reserve_instance)
        handle = service.submit(prepared)
        visible_children = children if point == 'append' else ()
        registered = len(visible_children)
        known = 4 if kind == 'map' else 2
        try:
            assert entered.wait(3)
            snapshot = handle.snapshot()
            assert tuple(snapshot['tasks']) == (kind, *visible_children)
            assert snapshot['tasks'][kind] == ('expanding' if point == 'append' else 'pending')
            assert all(snapshot['tasks'][child] == 'pending' for child in visible_children)
            workload = service.workload_snapshot(handle.run_id).workload
            assert workload.known_commands == known
            assert workload.pending == workload.registered_commands == registered
            assert workload.known_unregistered_commands == known - registered
            assert handle.cancel(scope_id)
        finally:
            release.set()
        with handle.result(3) as result:
            assert result.outcome == ('cancelled' if scope_id is None else 'failed'), result.diagnostics
            terminal = handle.snapshot()['tasks']
            assert tuple(terminal) == (kind, *visible_children)
            assert set(terminal.values()) == {'cancelled'}
            counts = handle.workload_snapshot()
            assert counts.cancel_requested is (scope_id is None)
            assert counts.workload.registered_commands == counts.workload.outcomes.cancelled == registered
            assert counts.workload.known_commands == known
            assert counts.workload.known_unregistered_commands == counts.expansion.open_structures == 0
            assert counts.workload.closed_unregistered_commands == known - registered
            assert counts.workload.total_status == ('incomplete' if kind == 'repeat' else 'exact')
            assert counts.expansion.closed_unresolved_structures == (kind == 'repeat')
            facts = journal.journal.read(run_id=handle.run_id)
            assert sum(fact.kind == 'instance.admitted' for fact in facts) == (point == 'append')
            assert not any(fact.kind in {'work.started', 'acceptance.committed'} for fact in facts)
            assert journal.usage()['work_reservations'] == 0
        stats = service.statistics()
        assert stats['admitted_nodes'] == stats['admitted_plan_bytes'] == stats['active_physical_work'] == 0
        values = service.value_statistics()
        assert values['owners'] == values['live_values'] == values['working_bytes'] == 0


@pytest.mark.parametrize('kind', ['repeat', 'dispatch'])
@pytest.mark.parametrize('scope_id', [None, 'batch'])
@pytest.mark.parametrize('child_outcome', ['unknown', 'cancelled'])
def test_cancellation_waits_for_the_registered_structural_branch(kind, scope_id, child_outcome):
    handler = 'blocked_unknown' if child_outcome == 'unknown' else 'blocked'
    prepared, (first, second) = dynamic_plan(kind, handler)

    with ExecutionService() as service:
        handle = service.submit(prepared)
        try:
            assert ENTERED.wait(3)
            before = handle.snapshot()
            assert before['tasks'] == {kind: 'expanding', first: 'running', second: 'pending'}
            assert handle.cancel(scope_id)
            during = handle.snapshot()
            assert tuple(during['tasks']) == (kind, first, second)
            assert (during['tasks'][kind], during['tasks'][first]) == ('expanding', 'running')
            assert not during['done']
        finally:
            RELEASE.set()

        with handle.result(5) as result:
            expected = 'failed' if child_outcome == 'cancelled' and scope_id is not None else child_outcome
            assert result.outcome == expected, result.diagnostics
            assert not result.outputs
            terminal = handle.snapshot()
            assert terminal['done']
            assert terminal['tasks'] == {kind: child_outcome, first: child_outcome, second: 'cancelled'}
            facts = service.journal.read(run_id=handle.run_id)
            for name in ('instance.admitted', 'work.started', 'work.finished'):
                assert sum(fact.kind == name for fact in facts) == 1
            assert not any(fact.kind == 'iteration.assessed' for fact in facts)
            assert service.store.usage()['work_reservations'] == 0

        stats = service.statistics()
        assert stats['admitted_nodes'] == stats['admitted_plan_bytes'] == stats['active_physical_work'] == 0
        values = service.value_statistics()
        assert values['owners'] == values['live_values'] == values['working_bytes'] == 0


@pytest.mark.parametrize('point', ['reservation', 'append'])
def test_failed_instance_evidence_preserves_the_known_slice_before_and_after_registration(monkeypatch, point):
    prepared, children = dynamic_plan('map')
    with StateEvidenceStore.memory() as journal, ExecutionService(store=journal) as service:
        append = journal._backend.append
        reserve = journal._backend.reserve_work

        def append_instance(**record):
            if record['kind'] == 'instance.admitted':
                raise OSError('fixture refused the registered instance fact')
            return append(**record)

        def reserve_instance(lease_id, **capacity):
            if lease_id.startswith('instance:'):
                raise OSError('fixture refused the instance publication reservation')
            return reserve(lease_id, **capacity)

        if point == 'append':
            monkeypatch.setattr(journal._backend, 'append', append_instance)
        else:
            monkeypatch.setattr(journal._backend, 'reserve_work', reserve_instance)
        handle = service.submit(prepared)
        with handle.result(3) as result:
            assert result.outcome == 'failed'
            if point == 'append':
                assert 'journal.publication_failed' in result.diagnostic_codes
                assert handle.snapshot()['tasks'] == dict.fromkeys(('map', *children), 'blocked')
            else:
                assert handle.snapshot()['tasks'] == {'map': 'failed'}
            registered = len(children) if point == 'append' else 0
            counts = handle.workload_snapshot()
            assert counts.phase == 'finished' and counts.run_outcome == 'failed'
            assert counts.workload.outcomes.blocked == counts.workload.registered_commands == registered
            assert counts.workload.total_commands == 4
            assert counts.workload.closed_unregistered_commands == 4 - registered
            assert counts.expansion.known_map_members == 2
            assert counts.expansion.registered_map_members == int(point == 'append')
            assert counts.expansion.closed_unregistered_map_members == 2 - counts.expansion.registered_map_members
            command = handle.progress(group_by='command', key='command.test.echo')
            parent = handle.progress(group_by='scope', key='batch')
            assert command.rows[0].counts == parent.rows[0].counts == command.total
            assert command.total.settled_fraction == registered / 4
            assert command.total.remaining_known_commands == command.total.succeeded_fraction == 0
            facts = journal.journal.read(run_id=handle.run_id)
            assert not any(fact.kind in {'instance.admitted', 'work.started'} for fact in facts)
            assert journal.usage()['work_reservations'] == 0
        assert service.value_statistics()['owners'] == 0


def test_close_during_snapshot_never_publishes_partial_admission(monkeypatch):
    import stratbox.core.execution.coordinator.engine as module
    started,release=Event(),Event()
    original=module.snapshot_plan
    def delayed(value, **kwargs):
        started.set();assert release.wait(2)
        return original(value, **kwargs)
    with (StateEvidenceStore.memory() as store,
          ExecutionService(settings=ExecutionSettings(max_pending_runs=1), store=store) as service,
          ThreadPoolExecutor(1) as pool):
        monkeypatch.setattr(module,'snapshot_plan',delayed)
        pending=pool.submit(service.submit,plan(task()))
        assert started.wait(1)
        with pytest.raises(ExecutionFailure,match='admission.pending_runs'):service.submit(plan(task()))
        service.close(wait=False)
        assert service.wait_closed(1)
        release.set()
        with pytest.raises(ExecutionFailure,match='service_closed'):pending.result(2)
        assert not service.journal.read() and not service._coordinator._runs
        assert service._coordinator.admission.plan_bytes==service._coordinator.admission.plan_nodes==service._coordinator._admitting==0
