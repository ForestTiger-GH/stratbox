"""Frozen cascade membership distinguishes required and optional unit outcomes."""
from dataclasses import replace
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
