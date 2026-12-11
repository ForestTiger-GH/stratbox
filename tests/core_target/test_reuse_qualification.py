"""Shared physical work respects the qualification visible to its handler."""
from dataclasses import replace
from datetime import datetime, timezone
from threading import Event, Lock
from time import monotonic, sleep

import pytest

from plan_helpers import authored_plan
from stratbox.actions.model import EvidenceRequirement, LogicalOutputPolicy, MethodRef, PortContract, ReuseContract
from stratbox.actions.plan.models import BoundCommand, CommandTask, PreparedPlan, ValueRef
from stratbox.core.execution.contracts import ExecutionSettings
from stratbox.core.execution.service import ExecutionService
from stratbox.shared.data.assessment import Assessment
from stratbox.shared.data.materials.acquisition import FetchEvidence, RequestSpec
from stratbox.shared.data.materials.attribution import IdentifiedMaterial, SourceClaim
from stratbox.shared.data.materials.carriers import Material
from stratbox.shared.data.materials.inspection import MaterialInspection
from stratbox.shared.data.physical import JsonEvidence
from stratbox.shared.data.source_context import SourceCoordinate, SourceUse


ENTERED, RELEASE, LOCK = Event(), Event(), Lock()
CALLS = []


@pytest.fixture(autouse=True)
def isolated_gate():
    ENTERED.clear()
    RELEASE.clear()
    CALLS.clear()
    yield
    RELEASE.set()


def acquire(inputs, settings, context):
    return {'value': FetchEvidence('request', datetime(2026, 1, 1, tzinfo=timezone.utc),
        200, inputs['material'].identity)}


def identify(inputs, settings, context):
    material = inputs['material']
    source = settings['source']
    use = SourceUse(SourceCoordinate(source, issue_id='2026-01', asset_id='table',
        material_identity=material.identity), 'material', 'verified')
    return {'value': IdentifiedMaterial(material, SourceClaim(source, '2026-01', 'table', 'verified'),
        Assessment(qualifications=frozenset({'verified_source'})), (use,))}


def probe(inputs, settings, context):
    value = inputs['material']
    material = value.material if isinstance(value, JsonEvidence) else value
    qualified = context.verify_source_use(material.source_uses[0])
    with LOCK:
        CALLS.append(('semantic', qualified))
    if settings.get('gated'):
        ENTERED.set()
        while not RELEASE.wait(.002):
            context.checkpoint()
    return {'value': qualified}


def physical_probe(inputs, settings, context):
    material = inputs['material']
    evidence = {'qualified': context.verify_source_use(material.source_uses[0]),
        'accepted': context.accepted_input('material') is not None}
    with LOCK:
        CALLS.append(('physical', evidence))
    if settings.get('gated'):
        ENTERED.set()
        while not RELEASE.wait(.002):
            context.checkpoint()
    return {'physical': JsonEvidence(material, evidence)}


def physical_acquire(inputs, settings, context):
    use = SourceUse(SourceCoordinate('ambient.source'), 'material', 'verified')
    evidence = {'qualified': context.verify_source_use(use),
        'accepted': context.accepted_input('request') is not None}
    with LOCK:
        CALLS.append(('acquisition', evidence))
    return {'material': Material(b'fixed physical bytes', metadata=evidence),
        'request': inputs['request']}


def qualified_payload(inputs, settings, context):
    original = inputs.get('material', inputs.get('request'))
    source = original.source_id
    with LOCK:
        CALLS.append(('qualified', source))
    return ({'physical': JsonEvidence(original, {'source': source})} if 'material' in inputs
        else {'material': Material(source.encode())})


def inspect(inputs, settings, context):
    return {'value': MaterialInspection(inputs['material'].identity, 'csv')}


def probe_inspection(inputs, settings, context):
    result = context.verify_material_inspection(inputs['inspection'], inputs['material'])
    with LOCK:
        CALLS.append(('inspection', result))
    return {'value': result}


def command(method, *, authority='none', inputs=None, outputs=None, settings=None, reuse=False):
    operations = {'probe': ('source_use', ('material',)), 'physical_probe': ('source_use', ('material',)),
        'probe_inspection': ('inspection', ('inspection',))}
    requirement = operations.get(method)
    return BoundCommand('command.fixture.reuse_' + method + '.' + authority,
        MethodRef(__name__ + ':' + method, work_dependencies=() if reuse else None), settings or {}, inputs or {},
        outputs or {'value': PortContract('value')}, resources={'cpu': 1},
        reuse=ReuseContract.deterministic_work(completed=True) if reuse else ReuseContract(),
        evidence_requirements=(EvidenceRequirement(*requirement),) if requirement else (),
        logical_output=LogicalOutputPolicy(authority=authority))


def plan(tasks, outputs):
    return authored_plan(PreparedPlan('qualification.reuse', tuple(tasks), (), outputs,
        'qualification.reuse', 'test'))


def producing_tasks(qualified, *, sources=('fixture.source', 'fixture.source')):
    material = Material(b'published table')
    material_port = {'material': PortContract('material', Material)}
    tasks = []
    for index, (trusted, source) in enumerate(zip(qualified, sources)):
        name = 'input-' + str(index)
        inputs = {'material': material}
        dependencies = ('input-' + str(index - 1),) if index else ()
        ports = material_port
        if trusted:
            acquisition = name + '-acquisition'
            tasks.append(CommandTask(acquisition, command('acquire', authority='acquisition',
                inputs=material_port), inputs, deps=dependencies))
            inputs = {**inputs, 'evidence': ValueRef(acquisition)}
            ports = {**ports, 'evidence': PortContract('evidence', FetchEvidence)}
            dependencies = (acquisition,)
        work = command('identify', authority='identification' if trusted else 'none',
            inputs=ports, settings={'source': source})
        tasks.append(CommandTask(name, replace(work, qualified_method=trusted), inputs,
            deps=dependencies))
    return tasks


def wait_for_consumer(handle, task_id):
    deadline = monotonic() + 3
    while monotonic() < deadline:
        state = handle.snapshot()['tasks'].get(task_id)
        if state in {'running', 'waiting_shared', 'awaiting_acceptance', 'succeeded'}:
            return state
        if handle.done():
            pytest.fail('Controlled consumer settled before reaching its handler')
        sleep(.002)
    pytest.fail('Controlled consumer did not become runnable')


def run_pair(service, qualified, *, concurrent):
    tasks = producing_tasks(qualified)
    work = command('probe', inputs={'material': PortContract('identified', IdentifiedMaterial)},
        settings={'gated': concurrent}, reuse=True)
    for index in range(2):
        tasks.append(CommandTask('probe-' + str(index), work,
            {'material': ValueRef('input-' + str(index))},
            deps=('input-1', 'probe-0') if index and not concurrent else ('input-1',)))
    prepared = plan(tasks, {str(index): ValueRef('probe-' + str(index)) for index in range(2)})
    handle = service.submit(prepared)
    if concurrent:
        try:
            assert ENTERED.wait(3)
            wait_for_consumer(handle, 'probe-1')
        finally:
            RELEASE.set()
    return handle.result(5)


@pytest.mark.parametrize('trusted_first', (False, True))
@pytest.mark.parametrize('concurrent', (False, True), ids=('completed', 'concurrent'))
def test_semantic_reuse_distinguishes_qualified_and_unqualified_equal_payloads(trusted_first, concurrent):
    expected = (trusted_first, not trusted_first)
    with ExecutionService(settings=ExecutionSettings(max_workers=4, capacities={'cpu': 4})) as service:
        with run_pair(service, expected, concurrent=concurrent) as result:
            assert result.outcome == 'succeeded', result.diagnostics
            assert tuple(result.output(str(index)) for index in range(2)) == expected
            assert len(CALLS) == 2
            assert not any(fact.kind in {'work.reused', 'work.joined'}
                for fact in service.journal.read(run_id=result.run_id))


@pytest.mark.parametrize('qualified', (False, True))
@pytest.mark.parametrize('concurrent', (False, True), ids=('completed', 'concurrent'))
def test_distinct_logical_producers_with_equal_qualification_still_share(qualified, concurrent):
    with ExecutionService(settings=ExecutionSettings(max_workers=4, capacities={'cpu': 4})) as service:
        with run_pair(service, (qualified, qualified), concurrent=concurrent) as result:
            assert result.outcome == 'succeeded', result.diagnostics
            assert result.output('0') is qualified and result.output('1') is qualified
            assert CALLS == [('semantic', qualified)]
            expected = 'work.joined' if concurrent else 'work.reused'
            assert any(fact.kind == expected
                for fact in service.journal.read(run_id=result.run_id))


@pytest.mark.parametrize('concurrent', (False, True), ids=('completed', 'concurrent'))
def test_physical_material_binding_shares_neutral_context_and_keeps_logical_evidence(concurrent):
    tasks = producing_tasks((True, False), sources=('fixture.A', 'fixture.B'))
    work = replace(command('physical_probe', inputs={'material': PortContract('material', IdentifiedMaterial)},
        outputs={'physical': PortContract('physical', JsonEvidence)}, settings={'gated': concurrent}, reuse=True),
        logical_output=LogicalOutputPolicy('material_binding', 'material', ('physical',)))
    check = command('probe', inputs={'material': PortContract('physical', JsonEvidence)})
    for index in range(2):
        tasks.append(CommandTask('decode-' + str(index), work,
            {'material': ValueRef('input-' + str(index))},
            deps=('input-1', 'decode-0') if index and not concurrent else ('input-1',)))
        tasks.append(CommandTask('check-' + str(index), check,
            {'material': ValueRef('decode-' + str(index), 'physical')}, deps=('decode-' + str(index),)))
    prepared = plan(tasks, {**{str(index): ValueRef('decode-' + str(index), 'physical') for index in range(2)},
        **{'qualified-' + str(index): ValueRef('check-' + str(index)) for index in range(2)}})
    with ExecutionService(settings=ExecutionSettings(max_workers=4, capacities={'cpu': 4})) as service:
        handle = service.submit(prepared)
        if concurrent:
            try:
                assert ENTERED.wait(3)
                wait_for_consumer(handle, 'decode-1')
            finally:
                RELEASE.set()
        with handle.result(5) as result:
            assert result.outcome == 'succeeded', result.diagnostics
            assert [item for item in CALLS if item[0] == 'physical'] == [
                ('physical', {'qualified': False, 'accepted': False})]
            for index, source in enumerate(('fixture.A', 'fixture.B')):
                assert result.output(str(index)).material.claim.source_id == source
                assert result.output(str(index)).value == {'qualified': False, 'accepted': False}
            assert result.output('qualified-0') is True
            assert result.output('qualified-1') is False
            expected = 'work.joined' if concurrent else 'work.reused'
            assert any(fact.kind == expected and fact.command_id == work.id
                for fact in service.journal.read(run_id=result.run_id))


def test_semantic_reuse_also_distinguishes_whole_value_inspection_authority():
    material = Material(b'a,b\n1,2\n')
    material_port = {'material': PortContract('material', Material)}
    tasks = [CommandTask('trusted', command('inspect', authority='inspection', inputs=material_port),
        {'material': material}), CommandTask('asserted', command('inspect', inputs=material_port),
        {'material': material}, deps=('trusted',))]
    work = command('probe_inspection', inputs={**material_port,
        'inspection': PortContract('inspection', MaterialInspection)}, reuse=True)
    for name in ('trusted', 'asserted'):
        tasks.append(CommandTask('check-' + name, work,
            {'material': material, 'inspection': ValueRef(name)},
            deps=('asserted', 'check-trusted') if name == 'asserted' else ('asserted',)))
    with ExecutionService() as service:
        with service.run(plan(tasks, {name: ValueRef('check-' + name) for name in ('trusted', 'asserted')})) as result:
            assert result.outcome == 'succeeded', result.diagnostics
            assert result.output('trusted') is True and result.output('asserted') is False
            assert CALLS == [('inspection', True), ('inspection', False)]


def test_mutable_projection_claims_cannot_change_canonical_authority_or_reuse_basis():
    class State:
        present = False

        def has_source_use(self, identity):
            return self.present

    state = State()
    material = identify({'material': Material(b'published table')}, {'source': 'fixture.source'}, None)['value']
    work = command('probe', inputs={'material': PortContract('identified', IdentifiedMaterial)}, reuse=True)
    prepared = plan((CommandTask('probe', work, {'material': material}),), {'value': ValueRef('probe')})
    with ExecutionService(providers={'source_state': state}) as service:
        with service.run(prepared) as before:
            assert before.outcome == 'succeeded', before.diagnostics
            assert before.output() is False
        state.present = True
        with service.run(prepared) as after:
            assert after.outcome == 'succeeded', after.diagnostics
            assert after.output() is False
    assert CALLS == [('semantic', False)]


def test_unretained_acquisition_keeps_neutral_sharing_with_a_source_state_provider():
    class State:
        calls = 0

        def has_source_use(self, identity):
            self.calls += 1
            return True

    state = State()
    work = replace(command('physical_acquire', inputs={'request': PortContract('request', RequestSpec)},
        outputs={'material': PortContract('material', Material), 'request': PortContract('request', RequestSpec)},
        reuse=True), logical_output=LogicalOutputPolicy('acquisition', 'request', ('material',),
            'request', authority='acquisition'))
    tasks = tuple(CommandTask('fetch-' + source, work,
        {'request': RequestSpec('https://example.invalid/fixed', source_id=source)},
        deps=('fetch-A',) if source == 'B' else ()) for source in ('A', 'B'))
    with ExecutionService(providers={'source_state': state}) as service:
        with service.run(plan(tasks, {source: ValueRef('fetch-' + source, 'material')
                for source in ('A', 'B')})) as result:
            assert result.outcome == 'succeeded', result.diagnostics
            assert CALLS == [('acquisition', {'qualified': False, 'accepted': False})]
            assert state.calls == 0
            for source in ('A', 'B'):
                assert result.output(source).source_id == source
                assert result.output(source).metadata == {'qualified': False, 'accepted': False}
            assert any(fact.kind == 'work.reused' and fact.command_id == work.id
                for fact in service.journal.read(run_id=result.run_id))


@pytest.mark.parametrize('kind', ('material_binding', 'acquisition'))
def test_qualified_methods_keep_full_material_or_request_source_identity(kind):
    if kind == 'material_binding':
        input_name, output_name, output_type = 'material', 'physical', JsonEvidence
        inputs = tuple(Material(b'same bytes', source_id=source) for source in ('A', 'B'))
    else:
        input_name, output_name, output_type = 'request', 'material', Material
        inputs = tuple(RequestSpec('https://example.invalid/fixed', source_id=source) for source in ('A', 'B'))
    work = replace(command('qualified_payload', inputs={input_name: PortContract('input')},
        outputs={output_name: PortContract('output', output_type)}, reuse=True), qualified_method=True,
        logical_output=LogicalOutputPolicy(kind, input_name, (output_name,)))
    tasks = tuple(CommandTask(source, work, {input_name: value}, deps=('A',) if source == 'B' else ())
        for source, value in zip(('A', 'B'), inputs))
    with ExecutionService() as service:
        with service.run(plan(tasks, {source: ValueRef(source, output_name) for source in ('A', 'B')})) as result:
            assert result.outcome == 'succeeded', result.diagnostics
            assert CALLS == [('qualified', 'A'), ('qualified', 'B')]
            for source in ('A', 'B'):
                if kind == 'material_binding':
                    assert result.output(source).value == {'source': source}
                else:
                    assert result.output(source).data == source.encode()
            assert not any(fact.kind in {'work.reused', 'work.joined'}
                for fact in service.journal.read(run_id=result.run_id))
