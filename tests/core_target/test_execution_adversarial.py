"""Deterministic journal races and exact custom physical-work identities."""
from threading import Event

import pytest

from plan_helpers import authored_plan
from stratbox.actions.model import LogicalOutputPolicy, MethodRef, PortContract, ReuseContract
from stratbox.actions.plan.models import BoundCommand, CommandTask, PreparedPlan, ValueRef
from stratbox.core.execution.service import ExecutionService
from stratbox.core.observability.journal.stream import MemoryJournal
from stratbox.shared.data.materials.acquisition import RequestSpec
from stratbox.shared.data.materials.carriers import Material
from stratbox.shared.data.physical import JsonEvidence


class GateJournal(MemoryJournal):
    def __init__(self, kind):
        super().__init__()
        self.kind, self.entered, self.release = kind, Event(), Event()
        self.armed, self.once = True, False

    def append(self, **record):
        if self.armed and record['kind'] == self.kind and not self.once:
            self.once = True
            self.entered.set()
            assert self.release.wait(5), 'Controlled journal append was not released'
        return super().append(**record)


def echo(inputs, settings, context):
    return {'value': inputs['value']}


def scalar_plan(value, task='work'):
    command = BoundCommand('command.fixture.adversarial_echo', MethodRef(__name__ + ':echo'), {},
        {'value': PortContract('integer', int)}, {'value': PortContract('integer', int)},
        reuse=ReuseContract(shareable=False))
    return authored_plan(PreparedPlan('adversarial', (CommandTask(task, command, {'value': value}),), (),
        {'value': ValueRef(task)}, 'adversarial', 'test'))


def test_concurrent_submit_during_settlement_keeps_coordinator_running():
    journal = GateJournal('work.finished')
    with ExecutionService(journal=journal) as service:
        first = service.submit(scalar_plan(1, 'first'))
        try:
            assert journal.entered.wait(3)
            second = service.submit(scalar_plan(2, 'second'))
        finally:
            journal.release.set()
        with first.result(3) as left, second.result(3) as right:
            assert left.outcome == right.outcome == 'succeeded'
            assert (left.output(), right.output()) == (1, 2)
            assert service.state == 'running'


def test_result_close_during_another_runs_settlement_does_not_invalidate_iteration():
    journal = GateJournal('work.finished')
    journal.armed = False
    with ExecutionService(journal=journal) as service:
        retained = service.run(scalar_plan(1, 'retained'))
        journal.armed = True
        current = service.submit(scalar_plan(2, 'current'))
        try:
            assert journal.entered.wait(3)
            retained.close()
        finally:
            journal.release.set()
        with current.result(3) as result:
            assert result.outcome == 'succeeded', result.diagnostics
            assert result.output() == 2 and service.state == 'running'


def test_terminal_fact_reservation_refuses_a_cancellation_it_cannot_apply():
    journal = GateJournal('run.finished')
    with ExecutionService(journal=journal) as service:
        handle = service.submit(scalar_plan(3))
        try:
            assert journal.entered.wait(3)
            assert handle.cancel() is False
        finally:
            journal.release.set()
        with handle.result(3) as result:
            assert result.outcome == 'succeeded' and result.output() == 3
            terminal = [fact for fact in journal.read(run_id=result.run_id) if fact.kind == 'run.finished']
            assert len(terminal) == 1 and terminal[0].data['outcome'] == result.outcome


CALLS = []


def custom_decode(inputs, settings, context):
    selected = inputs['selector'] + (context.target or '') + context.parameters.get('source_id', '')
    CALLS.append(selected)
    return {'physical': JsonEvidence(inputs['material'], {'selected': selected})}


def custom_acquire(inputs, settings, context):
    selected = inputs['selector'] + settings.get('suffix', '') + (context.target or '') + context.parameters.get('source_id', '')
    CALLS.append(selected)
    return {'material': Material(selected.encode())}


def physical_plan(kind, selector, *, settings=None, target=None, parameters=None):
    if kind == 'material_binding':
        input_name, output_name, method = 'material', 'physical', 'custom_decode'
        inputs = {'material': Material(b'{"a":1,"b":2}'), 'selector': selector}
        ports = {'material': PortContract('material', Material), 'selector': PortContract('selector', str)}
    else:
        input_name, output_name, method = 'request', 'material', 'custom_acquire'
        inputs = {'request': RequestSpec('https://fixture.example/data', observation_id='one'), 'selector': selector}
        ports = {'request': PortContract('request', RequestSpec), 'selector': PortContract('selector', str)}
    work = BoundCommand('command.fixture.' + method, MethodRef(__name__ + ':' + method), settings or {},
        ports, {output_name: PortContract(output_name)},
        target=target, parameters=parameters or {},
        logical_output=LogicalOutputPolicy(kind, input_name, (output_name,)))
    return authored_plan(PreparedPlan('custom.physical', (CommandTask('work', work, inputs),), (),
        {'value': ValueRef('work', output_name)}, 'custom.physical', 'test'))


@pytest.mark.parametrize('kind', ('material_binding', 'acquisition'))
def test_custom_physical_policy_keeps_every_other_input_in_the_work_identity(kind):
    CALLS.clear()
    with ExecutionService() as service:
        with service.run(physical_plan(kind, 'left')) as left, service.run(physical_plan(kind, 'right')) as right:
            assert left.outcome == right.outcome == 'succeeded'
            if kind == 'material_binding':
                assert left.output().value['selected'] == 'left'
                assert right.output().value['selected'] == 'right'
            else:
                assert left.output().data == b'left'
                assert right.output().data == b'right'
        assert CALLS == ['left', 'right']


def test_custom_acquisition_settings_remain_in_the_work_identity():
    CALLS.clear()
    with ExecutionService() as service:
        with service.run(physical_plan('acquisition', 'value', settings={'suffix': '-a'})) as first, \
                service.run(physical_plan('acquisition', 'value', settings={'suffix': '-b'})) as second:
            assert first.output().data == b'value-a'
            assert second.output().data == b'value-b'
        assert CALLS == ['value-a', 'value-b']


@pytest.mark.parametrize('kind', ('material_binding', 'acquisition'))
@pytest.mark.parametrize('dimension', ('target', 'source_id'))
def test_custom_physical_policy_keeps_actual_target_and_logically_named_parameters(kind, dimension):
    CALLS.clear()
    variants = ({'target': '-a'}, {'target': '-b'}) if dimension == 'target' else (
        {'parameters': {'source_id': '-a'}}, {'parameters': {'source_id': '-b'}})
    with ExecutionService() as service:
        with service.run(physical_plan(kind, 'value', **variants[0])) as first, \
                service.run(physical_plan(kind, 'value', **variants[1])) as second:
            assert first.outcome == second.outcome == 'succeeded'
            if kind == 'material_binding':
                assert first.output().value['selected'] == 'value-a'
                assert second.output().value['selected'] == 'value-b'
            else:
                assert first.output().data == b'value-a'
                assert second.output().data == b'value-b'
        assert CALLS == ['value-a', 'value-b']
