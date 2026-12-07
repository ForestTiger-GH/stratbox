"""Scope acceptance keeps its owner, stable failure code and occurrence identity."""
from stratbox.actions.catalog import standard_action_catalog
from stratbox.actions.model import (AcceptanceContract, Call, CommandDefinition, GraphBody,
    MethodRef, OperationDefinition, OutputRef, PortContract, SemanticPredicate)
from stratbox.actions.preparation import prepare
from stratbox.core.execution.service import ExecutionService


def negative(inputs, settings, context):
    return {'value':-1}


def forward(inputs, settings, context):
    return {'value':inputs['value']}


def definitions(*, port_predicate=False, command_predicate=False):
    scalar=PortContract('integer',int)
    acceptance=AcceptanceContract(predicates=(SemanticPredicate('value','minimum',0),))
    source=CommandDefinition('command.fixture.scope_source',outputs={'value':scalar},
        method=MethodRef(__name__+':negative'),
        acceptance=acceptance if command_predicate else AcceptanceContract())
    inner=OperationDefinition('operation.fixture.scope_source',outputs={'value':
        PortContract('integer',int,predicates=(SemanticPredicate('','minimum',0),))
        if port_predicate else scalar},
        acceptance=AcceptanceContract() if port_predicate else acceptance,
        body=GraphBody((Call('source',source.id),),{'value':OutputRef('source','value')}))
    consumer=CommandDefinition('command.fixture.scope_consumer',inputs={'value':scalar},
        outputs={'value':scalar},method=MethodRef(__name__+':forward'))
    outer=OperationDefinition('operation.fixture.scope_consumer',outputs={'value':scalar},
        body=GraphBody((Call('inner',inner.id),Call('consumer',consumer.id,
            {'value':OutputRef('inner','value')})),{'value':OutputRef('consumer','value')}))
    catalog=standard_action_catalog().with_definitions(source,inner,consumer,outer)
    return source,inner,outer,catalog


def test_scope_predicate_failure_records_the_exact_scope_action_and_stage():
    _,inner,_,catalog=definitions()
    prepared=prepare(inner.id,catalog=catalog)
    scope=next(item for item in prepared.scopes if item.action_id==inner.id)
    with ExecutionService() as service:
        handle=service.submit(prepared,timeout=5)
        with handle.result(5) as result:
            occurrence=next(item for item in result.diagnostics if item.code=='acceptance.predicate')
            assert result.outcome=='failed'
            snapshot=handle.snapshot()
            assert set(snapshot['tasks'].values())=={'succeeded'}
            assert snapshot['scopes'][scope.scope_id]==result.scopes[scope.scope_id]=='failed'
            assert occurrence.diagnostic_id in result.failure_refs
            assert service.state=='running'
            assert occurrence.location.action_id==inner.id
            assert occurrence.location.scope_id==scope.scope_id
            assert occurrence.location.stage=='acceptance'


def test_blocked_guard_reuses_the_original_scope_diagnostic_without_relocation():
    _,inner,outer,catalog=definitions(port_predicate=True)
    with ExecutionService() as service:
        with service.run(prepare(outer.id,catalog=catalog),timeout=5) as result:
            blocked=[item for item in service._coordinator._runs[result.run_id].tasks.values() if item.state=='blocked']
            assert blocked
            for task in blocked:
                for finding in task.findings:
                    retained=result.diagnostic(finding.diagnostic_id)
                    assert finding is retained
                    assert finding.location.action_id==inner.id
                    assert finding.location.stage=='acceptance'


def test_command_acceptance_raises_its_typed_predicate_code():
    source,_,_,catalog=definitions(command_predicate=True)
    with ExecutionService() as service:
        with service.run(prepare(source.id,catalog=catalog),timeout=5) as result:
            assert result.outcome=='failed'
            assert 'acceptance.predicate' in result.diagnostic_codes
            assert 'internal.error' not in result.diagnostic_codes
