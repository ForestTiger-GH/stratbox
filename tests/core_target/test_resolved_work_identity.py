"""A physical key contains actual bound values, never unresolved graph syntax."""
from plan_helpers import authored_plan
from dataclasses import replace
from threading import Event, current_thread

import pytest

from stratbox.actions.model import (
    Applicability, LogicalOutputPolicy, MethodRef, ParameterContract, PortContract, ReuseContract, WorkDependency,
)
from stratbox.actions.plan.models import BoundCommand, CommandTask, PreparedPlan, ValueRef
from stratbox.core.execution import ExecutionService
from stratbox.shared.data.datasets.models import SourceDataset
from stratbox.shared.data.materials.carriers import Material
from stratbox.shared.data.physical import JsonEvidence


ENTERED, RELEASE = Event(), Event()
CALLS = []
AMBIENT = {'coefficient': 2}


def source(inputs, settings, context):
    return {'value': inputs['value']}


def consume_parameter(inputs, settings, context):
    value = context.parameters['selected']
    CALLS.append(value)
    if value == 1:
        ENTERED.set()
        assert RELEASE.wait(3)
    return {'value': value}


def constant(inputs, settings, context):
    return {'value': 7}


def apply_snapshot(inputs, settings, context):
    value = inputs['value']
    snapshot = settings.get('coefficients')
    coefficient = snapshot[str(value)] if snapshot is not None else 1
    scale = context.parameters['scale']
    CALLS.append((value, coefficient, scale))
    return {'value': value * coefficient * scale}


def use_ambient(inputs, settings, context):
    coefficient = AMBIENT['coefficient']
    CALLS.append(coefficient)
    return {'value': inputs['value'] * coefficient}


def fixture_mode(inputs, settings, context):
    return {'value': context.provider('secrets').get_secret('RT01_FIXTURE_MODE') == 'enabled'}


def prepared(value):
    integer = PortContract('number', int)
    producer = BoundCommand('command.test.parameter_source', MethodRef(__name__ + ':source'), {},
        {'value': integer}, {'value': integer})
    consumer = BoundCommand('command.test.parameter_consumer',
        MethodRef(__name__ + ':consume_parameter', work_dependencies=()), {},
        {}, {'value': integer}, parameters={'selected': ValueRef('source')},
        reuse=ReuseContract.deterministic_work(completed=True))
    return authored_plan(PreparedPlan('test', (CommandTask('source', producer, {'value': value}),
        CommandTask('consumer', consumer, {})), (), {'value': ValueRef('consumer')}, 'test', 'test'))


@pytest.mark.parametrize('completed', (False, True))
def test_changed_resolved_parameter_never_reuses_or_joins_the_previous_value(completed):
    ENTERED.clear(); RELEASE.clear(); CALLS.clear()
    with ExecutionService() as service:
        first = service.submit(prepared(1))
        try:
            assert ENTERED.wait(2)
            if completed:
                RELEASE.set()
                assert first.result(2).output() == 1
            with service.submit(prepared(2)).result(2) as second:
                assert second.outcome == 'succeeded', second.diagnostics
                assert second.output() == 2
                counts = second.work_accounting.total.counts
                assert counts.invocations_started == counts.invocations_finished == 2
                assert counts.joined_consumers == counts.cache_hits == 0
            assert CALLS == [1, 2]
        finally:
            RELEASE.set()
            first.result(3).close()
        assert service.physical_work_accounting().invocations_finished == 4


def test_settings_parameters_and_fallback_target_keys_use_admitted_descriptors(monkeypatch):
    import stratbox.shared.data.codecs.identity as identities
    original = identities.exact_fingerprint
    seen = []
    def measured(value, **kwargs):
        if isinstance(value, SourceDataset): seen.append(current_thread().name)
        return original(value, **kwargs)
    monkeypatch.setattr(identities, 'exact_fingerprint', measured)
    payload = SourceDataset('fixture', tuple({'value': index} for index in range(128)))
    command = BoundCommand('command.test.parameter_identity', MethodRef(__name__ + ':constant',
        work_dependencies=(WorkDependency('literal', 'parameter', 'literal'),)), payload,
        {}, {'value': PortContract('number', int)},
        parameter_contracts={'literal': ParameterContract(SourceDataset, default=payload)},
        reuse=ReuseContract.deterministic_work(completed=True))
    plan = authored_plan(PreparedPlan('test', (CommandTask('work', command, {}),), (),
        {'value': ValueRef('work')}, 'test', 'test', target=payload))
    with ExecutionService() as service:
        for expected_work in ('work.started', 'work.reused'):
            with service.run(plan) as result:
                assert result.outcome == 'succeeded', result.diagnostics
                assert result.output() == 7
                assert any(fact.kind == expected_work for fact in service.journal.read(run_id=result.run_id))
    assert seen and 'stratbox-coordinator' not in seen


def one(command, *, value):
    return authored_plan(PreparedPlan('test', (CommandTask('work', command, {'value': value}),),
        (), {'value': ValueRef('work')}, 'test', 'test'))


def test_stable_secret_provider_does_not_version_dynamic_values(monkeypatch):
    port = PortContract('flag', bool)
    command = BoundCommand('command.test.fixture_mode',
        MethodRef(__name__ + ':fixture_mode', work_dependencies=()), {},
        {'value': port}, {'value': port}, optional_providers=frozenset({'secrets'}),
        reuse=ReuseContract.deterministic_work(completed=True))
    plan = one(command, value=True)
    with ExecutionService(provider_discovery=False) as service:
        for value, expected in (('enabled', True), ('disabled', False)):
            monkeypatch.setenv('STRATBOX_RT01_FIXTURE_MODE', value)
            with service.run(plan) as result:
                assert result.outcome == 'succeeded', result.diagnostics
                assert result.output() is expected
                facts = service.journal.read(run_id=result.run_id)
                assert any(fact.kind == 'work.started' for fact in facts)
                assert not any(fact.kind == 'work.reused' for fact in facts)


def test_dependency_snapshot_and_effective_parameter_default_determine_work():
    CALLS.clear()
    port = PortContract('number', int)
    command = BoundCommand('command.test.snapshot_coefficient',
        MethodRef(__name__ + ':apply_snapshot', work_dependencies=(
            WorkDependency('input_value', 'input', 'value'),
            WorkDependency('reference_coefficients', 'setting', 'coefficients'),
            WorkDependency('scale_factor', 'parameter', 'scale'),
        )),
        {'coefficients': {'3': 2}}, {'value': port}, {'value': port},
        parameter_contracts={'scale': ParameterContract(int, default=3)},
        reuse=ReuseContract.deterministic_work(completed=True))
    explicit = replace(command, parameters={'scale': 3})
    changed = replace(command, settings={'coefficients': {'3': 4}})
    explicit_none = replace(command, settings={'coefficients': None})
    missing = replace(command, settings={})
    with ExecutionService() as service:
        for candidate, expected_result, expected_work in (
                (command, 18, 'work.started'), (explicit, 18, 'work.reused'),
                (changed, 36, 'work.started'), (explicit_none, 9, 'work.started'),
                (explicit_none, 9, 'work.reused'), (missing, 9, 'work.started'), (missing, 9, 'work.started')):
            with service.run(one(candidate, value=3)) as result:
                assert result.outcome == 'succeeded', result.diagnostics
                assert result.output() == expected_result
                assert any(fact.kind == expected_work for fact in service.journal.read(run_id=result.run_id))
    assert CALLS == [(3, 2, 3), (3, 4, 3), (3, 1, 3), (3, 1, 3), (3, 1, 3)]


@pytest.mark.parametrize(('profile', 'dependencies'), (
    (ReuseContract(), ()),
    (ReuseContract.deterministic_work(completed=True), None),
    (ReuseContract.deterministic_work(completed=True), (WorkDependency('missing', 'setting', 'snapshot'),)),
), ids=('default-policy', 'unconfirmed-dependencies', 'unavailable-setting'))
def test_unqualified_ambient_dependency_leaves_execution_independent(monkeypatch, profile, dependencies):
    CALLS.clear()
    port = PortContract('number', int)
    command = BoundCommand('command.test.ambient_coefficient',
        MethodRef(__name__ + ':use_ambient', work_dependencies=dependencies),
        {}, {'value': port}, {'value': port}, reuse=profile)
    with ExecutionService() as service:
        for coefficient in (2, 3):
            monkeypatch.setitem(AMBIENT, 'coefficient', coefficient)
            with service.run(one(command, value=3)) as result:
                assert result.outcome == 'succeeded', result.diagnostics
                assert result.output() == 3 * coefficient
                facts = service.journal.read(run_id=result.run_id)
                assert any(fact.kind == 'work.started' for fact in facts)
                assert not any(fact.kind in {'work.joined', 'work.reused'} for fact in facts)
    assert CALLS == [2, 3]


@pytest.mark.parametrize(('invalid', 'expected_code'), (
    (7, 'parameter.type_mismatch'),
    ('csv', 'applicability.format'),
))
def test_neutral_parameter_still_requires_runtime_validation_before_cache_lookup(invalid, expected_code):
    command = BoundCommand('command.test.neutral_parameter',
        MethodRef('stratbox.core.commands.decoding:json_decode', work_dependencies=()), {},
        {'material': PortContract('material', Material)}, {'physical': PortContract('physical', JsonEvidence)},
        parameters={'format': 'json'}, parameter_contracts={'format': ParameterContract(str)},
        applicability=Applicability(formats={'json'}),
        logical_output=LogicalOutputPolicy('material_binding', 'material', ('physical',), neutral_parameters=('format',)),
        reuse=ReuseContract.deterministic_work(completed=True))
    task = CommandTask('work', command, {'material': Material(b'{"value":7}')})
    draft = PreparedPlan('test', (task,), (), {'physical': ValueRef('work', 'physical')}, 'test', 'test')
    invalid_plan = authored_plan(replace(draft, tasks=(replace(task,
        command=replace(command, parameters={'format': invalid})),)))
    with ExecutionService() as service:
        with service.run(authored_plan(draft)) as admitted:
            assert admitted.outcome == 'succeeded', admitted.diagnostics
        with service.run(invalid_plan) as rejected:
            assert rejected.outcome == 'failed', rejected.diagnostics
            assert expected_code in rejected.diagnostic_codes
            facts = service.journal.read(run_id=rejected.run_id)
            assert any(fact.kind == 'work.started' for fact in facts)
            assert not any(fact.kind in {'work.joined', 'work.reused'} for fact in facts)
