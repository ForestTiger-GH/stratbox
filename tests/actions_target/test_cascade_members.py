"""Frozen cascade membership distinguishes required and optional unit outcomes."""
from dataclasses import replace

import pytest

from stratbox.actions.model.invocation import ExecutionConstraints
from stratbox.actions.preparation.requests import InvocationRequest
from stratbox.shared.data.materials.carriers import Material
from stratbox.shared.errors import standard_error_catalog
from stratbox.shared.errors import StratboxValueError
from stratbox.actions.catalog import standard_action_catalog
from stratbox.actions.model import CommandDefinition, OperationDefinition, ScenarioDefinition, PortContract, MethodRef, GraphBody, Call, InputRef, OutputRef
from stratbox.actions.preparation import prepare
from stratbox.core.execution.service import ExecutionService

INT=PortContract('integer',int)


def unit(inputs,settings,context):
    if inputs['value']<0: raise StratboxValueError('unit.rejected')
    return {'value':inputs['value']}


def catalog():
    command=CommandDefinition('command.test.unit',inputs={'value':INT},outputs={'value':INT},method=MethodRef(__name__+':unit'))
    operation=OperationDefinition('operation.test.unit',inputs={'value':INT},outputs={'value':INT},
        body=GraphBody((Call('work',command.id,{'value':InputRef('value')}),),{'value':OutputRef('work')}))
    scenario=ScenarioDefinition('scenario.test.unit',inputs={'value':INT},outputs={'dataset':INT},
        body=GraphBody((Call('work',operation.id,{'value':InputRef('value')}),),{'dataset':OutputRef('work')}))
    base = standard_action_catalog()
    cascade = replace(base.get('cascade.sources.refresh'), id='cascade.test.sources',
        possible_calls=base.get('cascade.sources.refresh').possible_calls | {scenario.id})
    return base.with_definitions(command,operation,scenario,cascade)


def member(value,required=True):
    return {'action_id':'scenario.test.unit','inputs':{'value':value},'required':required}


def test_optional_member_failure_is_excluded_and_recorded_without_blocking_required_success():
    plan=prepare('cascade.test.sources',inputs={'members':(member(2),member(-1,False))},catalog=catalog())
    assert not next(task for task in plan.tasks if task.task_id.endswith('member1/work/work')).required
    with ExecutionService() as service:
        result=service.run(plan,timeout=3)
        assert result.outcome=='succeeded',result.diagnostic_codes
        assert result.output('results')==(2,)
        assert tuple((item.ordinal,item.outcome) for item in result.output('outcomes'))==((0,'succeeded'),(1,'failed'))
        assert len({item.member_key for item in result.output('outcomes')}) == 2


def test_all_optional_failures_do_not_produce_an_empty_success_by_default():
    plan=prepare('cascade.test.sources',inputs={'members':(member(-1,False),)},catalog=catalog())
    with ExecutionService() as service:
        result=service.run(plan,timeout=3)
        assert result.outcome=='failed'


def test_required_member_failure_remains_a_cascade_failure():
    plan=prepare('cascade.test.sources',inputs={'members':(member(2),member(-1))},catalog=catalog())
    with ExecutionService() as service:
        result=service.run(plan,timeout=3)
        assert result.outcome=='failed'


@pytest.mark.parametrize('changes,field,code', [
    ({'anchor': '2026-01-01'}, 'anchor', 'cascade.member_policy_unsupported'),
    ({'constraints': {'allow_replacement': False}}, 'constraints', 'cascade.member_policy_unsupported'),
    ({'constraints': {'allow_deletion': False}}, 'constraints', 'cascade.member_policy_unsupported'),
    ({'constraints': {'destination_scopes': ('private/location',)}}, 'constraints',
     'cascade.member_policy_unsupported'),
    ({'outputs': ()}, 'outputs', 'cascade.member_output_invalid'),
    ({'outputs': ('dataset', 'assessment')}, 'outputs', 'cascade.member_output_invalid'),
    ({'outputs': ('missing',)}, 'outputs', 'cascade.member_output_invalid'),
    ({'parameters': {'result_port': 'missing'}}, 'result_port', 'cascade.member_output_invalid'),
    ({'required': 1}, 'required', 'cascade.member_invalid'),
    ({'undeclared': 'private/location'}, 'undeclared', 'cascade.member_invalid'),
    ({'action_id': 'scenario.missing'}, 'action_id', 'cascade.member_invalid'),
    ({'action_id': 'operation.test.unit'}, 'action_id', 'cascade.scenario_required'),
])
def test_member_errors_identify_the_ordinal_and_field_without_input_values(changes, field, code):
    items = (member(1), {**member(2), **changes})
    with pytest.raises(StratboxValueError) as caught:
        prepare('cascade.test.sources', inputs={'members': items}, catalog=catalog())
    assert caught.value.code == code
    assert dict(caught.value.context) == {'index': 1, 'field': field}
    standard_error_catalog()[code].validate_context(caught.value.context)
    assert 'private/location' not in str(caught.value)


@pytest.mark.parametrize('options', [
    {'anchor': '2026-12-01'},
    {'constraints': ExecutionConstraints(allow_replacement=False)},
    {'constraints': ExecutionConstraints(allowed_effects=frozenset())},
    {'outputs': ()}, {'outputs': ('missing',)}, {'outputs': ('dataset', 'extra')},
])
def test_typed_requests_cannot_lose_policy_or_promised_outputs(options):
    request = InvocationRequest('scenario.test.unit', {'value': 2}, **options)
    with pytest.raises(StratboxValueError, match='cascade.member_'):
        prepare('cascade.test.sources', inputs={'members': (request,)}, catalog=catalog())


def test_requests_can_use_both_spellings_but_cannot_mix_in_materials():
    typed = InvocationRequest('scenario.test.unit', {'value': 1}, outputs=('dataset',))
    plan = prepare('cascade.test.sources', inputs={'members': (typed, member(2))}, catalog=catalog())
    assert [s.scope_id for s in plan.scopes if s.kind == 'scenario'] == ['root/member0', 'root/member1']
    material = Material(b'private')
    for members in ((typed, material), (material, member(2))):
        with pytest.raises(StratboxValueError, match='cascade.mixed_members') as caught:
            prepare('cascade.test.sources', inputs={'members': members}, catalog=catalog())
        assert caught.value.context == {'index': 1, 'field': 'members'}


def test_empty_request_and_count_limits_precede_member_lowering():
    selected = catalog()
    with pytest.raises(StratboxValueError, match='cascade.members_required'):
        prepare('cascade.test.sources', inputs={'members': ()}, catalog=selected)
    plan = prepare('cascade.test.sources', inputs={'members': ()}, catalog=selected,
                   parameters={'allow_empty': True})
    assert not plan.tasks
    assert plan.outputs == {'results': (), 'outcomes': ()}
    with pytest.raises(StratboxValueError, match='recipe.member_limit'):
        prepare('cascade.test.sources', inputs={'members': (member(1), member(2))},
                parameters={'max_items': 1}, catalog=selected)
