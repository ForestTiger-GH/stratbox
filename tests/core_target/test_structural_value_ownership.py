"""Incremental structural capture preserves stage leases and exact cleanup."""
from dataclasses import replace
from threading import Event

import pytest

from plan_helpers import authored_plan
from stratbox.actions.model import MethodRef, PortContract, ReuseContract, SemanticPredicate
from stratbox.actions.plan.models import BoundCommand, CommandTask, MapTask, PreparedPlan, PreparedScope, RepeatTask, TemplateInput, ValueRef
from stratbox.core.execution.service import ExecutionService
from stratbox.core.execution.contracts import ExecutionSettings
from stratbox.core.storage.staged_values import StagedValueStore
from stratbox.shared.data.materials.carriers import StagedMaterialRef
from stratbox.shared.errors import DiagnosticContract, ErrorRef, StratboxValueError


CAPTURED, CALLS = [], []
ENTERED, RELEASE = Event(), Event()


@pytest.fixture(autouse=True)
def reset_capture():
    CAPTURED.clear()
    CALLS.clear()
    ENTERED.clear()
    RELEASE.clear()
    yield
    RELEASE.set()


def stage_member(inputs, settings, context):
    ordinal = inputs['item']
    CALLS.append(ordinal)
    if settings.get('read_previous') and ordinal == 1:
        # A previous map member is outside this invocation's declared inputs.
        with context.open_material(CAPTURED[0][1]) as reader:
            reader.read()
    if ordinal == settings.get('gate'):
        ENTERED.set()
        while not RELEASE.wait(.002):
            context.checkpoint()
    if ordinal == settings.get('failure'):
        raise StratboxValueError('http.forbidden', context={'status_code': 403})
    with context.stage() as writer:
        writer.write(('member:' + str(ordinal)).encode())
        reference = writer.seal()
    CAPTURED.append((ordinal, reference))
    return {'value': reference}


def repeat_stage(inputs, settings, context):
    state = inputs['state']
    number = state['number']
    if state['material'] is not None:
        with context.open_material(state['material']) as reader:
            assert reader.read() == str(number).encode()
    with context.stage() as writer:
        writer.write(str(number + 1).encode())
        reference = writer.seal()
    return {'state': {'number': number + 1, 'material': reference}}


def require_member(inputs, settings, context):
    if inputs['item'] == 2:
        raise StratboxValueError('http.forbidden', context={'status_code': 403})
    return {'value': inputs['material']}


def await_nested_reader(inputs, settings, context):
    ENTERED.set()
    while not RELEASE.wait(.002):
        context.checkpoint()
    return {'ready': True}


def read_nested_stage(inputs, settings, context):
    with context.open_material(inputs['bundle'][0]['material']) as reader:
        return {'value': reader.read()}


def plan(tasks, outputs):
    return authored_plan(PreparedPlan('structural.ownership', tuple(tasks), (), outputs,
        'structural.ownership', 'test'))


def mapped(*, failure=None, gate=None, read_previous=False):
    work = BoundCommand('command.fixture.stage_member', MethodRef(__name__ + ':stage_member'),
        {'failure': failure, 'gate': gate, 'read_previous': read_previous},
        {'item': PortContract('ordinal', int)}, {'value': PortContract('staged', StagedMaterialRef)},
        reuse=ReuseContract(shareable=False, completed=False),
        diagnostic_contract=DiagnosticContract(direct_errors=(ErrorRef('http.forbidden'),),
            system_errors=(ErrorRef('provider.undeclared'),)))
    template = plan((CommandTask('make', work, {'item': TemplateInput('item')}),), {'value': ValueRef('make')})
    task = MapTask('map', template, tuple(range(5)), item_output='value', window=1,
        completion='eligible_subset' if failure is not None else 'all_selected')
    return plan((task,), {'items': ValueRef('map', 'items'), 'outcomes': ValueRef('map', 'outcomes')})


def assert_captured(service, expected):
    # The test host can inspect the stage store while later work is pending.
    # A descriptor in CAPTURED does not itself pin its producer or grant a reader.
    assert tuple(ordinal for ordinal, _ in CAPTURED) == expected
    for ordinal, reference in CAPTURED:
        with service.staging.open(reference) as reader:
            assert reader.read() == ('member:' + str(ordinal)).encode()


def assert_released(service):
    status, values = service.staging.status(), service.value_statistics()
    assert status['objects'] == status['readers'] == status['live_bytes'] == 0
    assert values['resident_bytes'] == values['working_bytes'] == values['owners'] == 0


@pytest.mark.parametrize('failure', (None, 2))
def test_map_captures_each_staged_result_once_and_keeps_earlier_members_readable(failure):
    with ExecutionService(settings=ExecutionSettings(max_workers=1)) as service:
        expected = tuple(index for index in range(5) if index != failure)
        handle = service.submit(mapped(failure=failure, gate=4))
        try:
            assert ENTERED.wait(3)
            # With window=1 all previous producers have already released their leases.
            assert_captured(service, expected[:-1])
        finally:
            RELEASE.set()
        with handle.result(5) as result:
            assert result.outcome == 'succeeded', result.diagnostics
            values = result.output('items')
            assert len(values) == len(expected)
            for index, reference in zip(expected, values):
                with service.staging.open(reference) as reader:
                    assert reader.read() == ('member:' + str(index)).encode()
            assert [item.outcome for item in result.output('outcomes')] == [
                'failed' if index == failure else 'succeeded' for index in range(5)]
            assert service.staging.status()['objects'] == len(expected)
        assert_released(service)


def test_staged_map_member_cannot_open_an_undeclared_sibling_descriptor():
    with ExecutionService(settings=ExecutionSettings(max_workers=1)) as service:
        with service.run(mapped(read_previous=True), timeout=5) as result:
            assert result.outcome == 'failed'
            refusal, = (item for item in result.diagnostics if item.code == 'provider.undeclared')
            assert refusal.context['subject'] == 'material.reader'
            assert 'diagnostic.contract_violation' not in result.diagnostic_codes
            first, second = result.output('outcomes')[:2]
            assert (first.outcome, second.outcome) == ('succeeded', 'failed')
            with service.staging.open(CAPTURED[0][1]) as reader:
                assert reader.read() == b'member:0'
        assert_released(service)


def test_cancelled_map_retains_completed_stage_members_and_releases_every_owner():
    with ExecutionService(settings=ExecutionSettings(max_workers=1)) as service:
        handle = service.submit(mapped(gate=2))
        try:
            assert ENTERED.wait(3)
            assert_captured(service, (0, 1))
            assert handle.cancel()
            with handle.result(3) as result:
                assert result.outcome == 'cancelled'
                assert CALLS == [0, 1, 2]
                assert len(result.output('items')) == 2
                assert [item.outcome for item in result.output('outcomes')] == [
                    'succeeded', 'succeeded', 'cancelled', 'cancelled', 'cancelled']
                for index, reference in enumerate(result.output('items')):
                    with service.staging.open(reference) as reader:
                        assert reader.read() == ('member:' + str(index)).encode()
        finally:
            RELEASE.set()
        assert_released(service)


def test_failed_members_report_keeps_its_earlier_accepted_stage_readable():
    create = BoundCommand('command.fixture.stage_member', MethodRef(__name__ + ':stage_member'), {},
        {'item': PortContract('ordinal', int)}, {'value': PortContract('staged', StagedMaterialRef)},
        reuse=ReuseContract(shareable=False, completed=False), data_stages={'value': 'physical'})
    require = BoundCommand('command.fixture.require_member', MethodRef(__name__ + ':require_member'), {},
        {'item': PortContract('ordinal', int), 'material': PortContract('staged', StagedMaterialRef)},
        {'value': PortContract('staged', StagedMaterialRef)}, reuse=ReuseContract(shareable=False, completed=False))
    template = plan((CommandTask('make', create, {'item': TemplateInput('item')}),
        CommandTask('check', require, {'item': TemplateInput('item'), 'material': ValueRef('make')}, deps=('make',))),
        {'value': ValueRef('check')})
    mapped = MapTask('map', template, tuple(range(5)), item_output='value', window=1, completion='eligible_subset')
    with ExecutionService(settings=ExecutionSettings(max_workers=1)) as service:
        with service.run(plan((mapped,), {'items': ValueRef('map', 'items'),
                'outcomes': ValueRef('map', 'outcomes')}), timeout=5) as result:
            assert result.outcome == 'succeeded', result.diagnostics
            assert len(result.output('items')) == 4
            report = result.output('outcomes')[2]
            assert report.outcome == 'failed' and 'physical' in report.available_stages
            assert len(report.references) == 1
            with service.staging.open(report.references[0]) as reader:
                assert reader.read() == b'member:2'
            assert service.staging.status()['objects'] == 5
        assert_released(service)


def test_repeat_captures_next_staged_state_before_its_child_owner_is_released():
    work = BoundCommand('command.fixture.repeat_stage', MethodRef(__name__ + ':repeat_stage'), {},
        {'state': PortContract('state')}, {'state': PortContract('state')},
        reuse=ReuseContract(shareable=False, completed=False))
    template = plan((CommandTask('next', work, {'state': TemplateInput('state')}),), {'state': ValueRef('next', 'state')})
    repeat = RepeatTask('repeat', template, {'number': 0, 'material': None},
        stop=SemanticPredicate('number', 'minimum', 4), max_passes=5)
    with ExecutionService(settings=ExecutionSettings(max_workers=1)) as service:
        with service.run(plan((repeat,), {'state': ValueRef('repeat', 'state')}), timeout=5) as result:
            assert result.outcome == 'succeeded', result.diagnostics
            state = result.output('state')
            assert state['number'] == 4
            with service.staging.open(state['material']) as reader:
                assert reader.read() == b'4'
            assert service.staging.status()['objects'] == 1
        assert_released(service)


def test_sealed_nested_scope_and_pending_input_refs_keep_their_producers_alive():
    staged = PortContract('staged', StagedMaterialRef)
    work = BoundCommand('command.fixture.stage_member', MethodRef(__name__ + ':stage_member'), {},
        {'item': PortContract('ordinal', int)}, {'value': staged},
        reuse=ReuseContract(shareable=False, completed=False))
    gate = BoundCommand('command.fixture.nested_gate', MethodRef(__name__ + ':await_nested_reader'), {},
        {}, {'ready': PortContract('ready', bool)}, reuse=ReuseContract(shareable=False, completed=False))
    read = BoundCommand('command.fixture.nested_reader', MethodRef(__name__ + ':read_nested_stage'), {},
        {'bundle': PortContract('bundle'), 'ready': PortContract('ready', bool)},
        {'value': PortContract('bytes', bytes)}, reuse=ReuseContract(shareable=False, completed=False))
    tasks = (CommandTask('inner/source0', work, {'item': 0}, scope_id='inner'),
        CommandTask('inner/source1', work, {'item': 1}, deps=('inner/source0',), scope_id='inner'),
        CommandTask('gate', gate, {}, deps=('inner/source1',)),
        CommandTask('read', read, {'bundle': ({'material': ValueRef('inner/source1')},),
            'ready': ValueRef('gate', 'ready')}, deps=('inner/source1', 'gate')))
    scope = PreparedScope('inner', 'operation.fixture.nested_stage', 'operation', 'root',
        {'bundle': {'rows': (ValueRef('inner/source0'),)}}, {'bundle': PortContract('bundle')},
        required_tasks=('inner/source0', 'inner/source1'))
    root = PreparedScope('root', 'operation.fixture.nested_reader', 'operation', None,
        {'value': ValueRef('read')}, {'value': PortContract('bytes', bytes)},
        required_tasks=('gate', 'read'), required_scopes=('inner',))
    prepared = authored_plan(PreparedPlan('structural.nested', tasks, (root, scope),
        {'value': ValueRef('read')}, 'structural.nested', 'test'))
    with ExecutionService(settings=ExecutionSettings(max_workers=1)) as service:
        handle = service.submit(prepared)
        try:
            assert ENTERED.wait(3)
            # The first producer is retained only by a nested scope output;
            # the second is retained by a nested input of the pending reader.
            assert service.staging.status()['objects'] == 2
            assert_captured(service, (0, 1))
            RELEASE.set()
            with handle.result(3) as result:
                assert result.outcome == 'succeeded', result.diagnostics
                assert result.output('value') == b'member:1'
                assert any(fact.kind == 'acceptance.committed' and fact.scope_id == 'inner'
                    and any(record['output_name'] == 'bundle' for record in service.evidence.acceptance_records(fact))
                    for fact in service.journal.read())
        finally:
            RELEASE.set()
        assert_released(service)


def test_additive_stage_pins_validate_the_whole_delta_before_mutating_ownership():
    store = StagedValueStore()
    try:
        with store.builder('first-builder') as writer:
            writer.write(b'first')
            first = writer.seal()
        with store.builder('second-builder') as writer:
            writer.write(b'second')
            second = writer.seal()
        store.pin(first, 'captured')
        store.release('first-builder')
        with pytest.raises(ValueError, match='descriptor_mismatch'):
            store.pin((second, replace(first, metadata={'forged': True})), 'captured', extend=True)
        store.release('second-builder')
        with store.open(first) as reader:
            assert reader.read() == b'first'
        with pytest.raises(ValueError, match='expired_reference'):
            with store.open(second):
                pass
        store.release('captured')
        assert store.status()['objects'] == 0
    finally:
        store.close()
