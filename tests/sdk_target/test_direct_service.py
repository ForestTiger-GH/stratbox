"""SDK and graph calls use one execution path with accepted named results."""
import pytest
from stratbox.actions.catalog import ActionCatalog
from stratbox.actions.catalog.domains import DomainCatalog
from stratbox.actions.model import (
    CommandDefinition, OperationDefinition, ScenarioDefinition, CascadeDefinition,
    PortContract, MethodRef, GraphBody, Call, InputRef, OutputRef, Condition,
)
from stratbox.sdk import StrategyBox

NUMBER=PortContract('test.number',int)


def add(inputs,settings,context):
    context.checkpoint()
    return {'value':inputs['left']+inputs['right']}


def broken(inputs,settings,context):
    return {'wrong':1}


def command(method='add'):
    return CommandDefinition('command.test.add',inputs={'left':NUMBER,'right':NUMBER},outputs={'value':NUMBER},
        method=MethodRef(__name__+':'+method),resources={'cpu':1})


def operation():
    return OperationDefinition('operation.test.add',inputs={'left':NUMBER,'right':NUMBER},outputs={'value':NUMBER},
        body=GraphBody((Call('add','command.test.add',{'left':InputRef('left'),'right':InputRef('right')}),),
                       {'value':OutputRef('add','value')}))


def test_direct_command_and_operation_have_equal_values_and_separate_scopes():
    cmd,op=command(),operation()
    with StrategyBox(catalog=ActionCatalog({cmd.id:cmd,op.id:op}),domains=DomainCatalog({})) as box:
        direct=box.submit(cmd.id,inputs={'left':5,'right':7})
        composed=box.submit(op.id,inputs={'left':5,'right':7})
        assert direct.run_id!=composed.run_id
        for handle,action_id in ((direct,cmd.id),(composed,op.id)):
            with handle.result(timeout=5) as result:
                assert result.outcome=='succeeded' and result.output()==12
                snapshot=handle.snapshot()
                assert snapshot['done'] and snapshot['action_id']==action_id
                assert snapshot['tasks'] and set(snapshot['tasks'].values())=={'succeeded'}
                assert box.session.status(result.run_id)==snapshot
                workload = handle.workload_snapshot()
                assert box.session.workload_snapshot(result.run_id) == workload
                assert workload.workload.outcomes.succeeded == workload.workload.total_commands == 1
                if handle is composed:
                    assert result.scopes and snapshot['scopes']
            assert handle.snapshot()==snapshot
            assert handle.workload_snapshot() == workload
            with pytest.raises(KeyError):
                box.session.status(handle.run_id)
            with pytest.raises(KeyError):
                box.session.workload_snapshot(handle.run_id)


def test_temporary_root_definition_uses_prepared_plan_and_same_service():
    cmd,op=command(),operation()
    with StrategyBox(catalog=ActionCatalog({cmd.id:cmd}),domains=DomainCatalog({})) as box:
        plan=box.prepare(op,inputs={'left':3,'right':4})
        result=box.submit(plan).result(timeout=5)
        assert result.outcome=='succeeded' and result.output()==7
        with pytest.raises(ValueError,match='prepared_plan_arguments'):
            box.submit(plan,inputs={})


def test_missing_named_output_cannot_become_accepted_success():
    cmd=command('broken')
    with StrategyBox(catalog=ActionCatalog({cmd.id:cmd}),domains=DomainCatalog({})) as box:
        result=box.invoke(cmd.id,inputs={'left':1,'right':2})
        assert result.outcome!='succeeded'
        assert 'value' not in result.outputs


def test_closed_client_rejects_new_work():
    cmd=command()
    box=StrategyBox(catalog=ActionCatalog({cmd.id:cmd}),domains=DomainCatalog({}))
    box.close()
    with pytest.raises(RuntimeError,match='sdk.closed'):
        box.invoke(cmd.id,inputs={'left':1,'right':2})
