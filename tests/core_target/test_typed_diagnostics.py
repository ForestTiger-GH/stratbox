"""Occurrences retain independent failures, safe causal chains and bounded views."""
from concurrent.futures import TimeoutError
import json

import pytest

from test_execution_adversarial import GateJournal
from stratbox.actions.catalog import standard_action_catalog
from stratbox.actions.model import (Call, CommandDefinition, GraphBody, MethodRef,
    OperationDefinition, PortContract, ReuseContract)
from stratbox.actions.preparation import prepare
from stratbox.shared.errors.failures import ExecutionFailure
from stratbox.core.observability.diagnostics import normalize_exception
from stratbox.core.execution.contracts import CommandCompletion, ExecutionSettings
from stratbox.core.execution.service import ExecutionService
from stratbox.shared.errors import DiagnosticBuffer, ErrorRef, StratboxValueError, diagnostic_view
from stratbox.shared.errors import ContextField, Diagnostic, ErrorCatalog, ErrorCategory, ErrorDefinition
from stratbox.core.observability.diagnostics import diagnostic_for


def forbidden(inputs, settings, context):
    raise ExecutionFailure('http.forbidden',context={'status_code':403})


def caused_failure(inputs, settings, context):
    try:
        raise TimeoutError('https://credential:secret@example.test/private?token=secret')
    except TimeoutError as error:
        raise ExecutionFailure('http.timeout',context={'stage':'body','reason':'timeout'}) from error


def recovered_failure(inputs, settings, context):
    return CommandCompletion({'value':inputs['value']},findings=(ErrorRef('http.timeout'),))


def recovered_empty(inputs, settings, context):
    return CommandCompletion({}, findings=(ErrorRef('http.timeout'),))


def untrusted_completion(inputs, settings, context):
    return CommandCompletion({'value':inputs['value']},findings=(Diagnostic('http.forbidden',
        context={'status_code':403,'headers':'private-token'},safe_message='https://private/secret',
        evidence_ref='https://private/secret'),))


def plan(count=15, *, declared=True, method='forbidden', output=True):
    command = CommandDefinition('command.fixture.typed_error',
        inputs={'value':PortContract('integer',int)},outputs={'value':PortContract('integer',int)} if output else {},
        method=MethodRef(__name__+':'+method),
        direct_errors=(ErrorRef('http.forbidden'),ErrorRef('http.timeout')) if declared else (),
        reuse=ReuseContract(deterministic=False,shareable=False,completed=False))
    steps = tuple(Call('item'+str(index),command.id,{'value':index}) for index in range(count))
    operation = OperationDefinition('operation.fixture.typed_errors',
        body=GraphBody(steps,{},required_checks=tuple(step.step_id for step in steps)))
    return prepare(operation.id,catalog=standard_action_catalog().with_definitions(command,operation))


def test_fifteen_independent_failures_keep_fifteen_occurrences_and_locations():
    with ExecutionService() as service:
        with service.run(plan(),timeout=10) as result:
            failures = [item for item in result.diagnostics if item.code=='http.forbidden']
            assert result.outcome=='failed'
            assert len(failures)==15
            assert len({item.diagnostic_id for item in failures})==15
            assert len({item.location.task_id for item in failures})==15
            assert all(item.location.run_id==result.run_id and item.context['status_code']==403 for item in failures)
            assert result.diagnostic_codes.count('http.forbidden')==15
            assert not result.diagnostics_truncated


def test_undeclared_error_is_retained_with_a_causal_contract_violation():
    with ExecutionService() as service:
        with service.run(plan(1,declared=False),timeout=5) as result:
            original = next(item for item in result.diagnostics if item.code=='http.forbidden')
            violation = next(item for item in result.diagnostics if item.code=='diagnostic.contract_violation')
            assert original.diagnostic_id in violation.cause_refs
            assert violation.context['undeclared_code']=='http.forbidden'


def test_safe_cause_chain_does_not_publish_exception_messages_or_locals():
    with ExecutionService() as service:
        with service.run(plan(1,method='caused_failure'),timeout=5) as result:
            failure = next(item for item in result.diagnostics if item.code=='http.timeout')
            causes = {item.diagnostic_id:item for item in result.diagnostics}
            assert causes[failure.cause_refs[0]].safe_cause.exception_type=='TimeoutError'
            public = json.dumps([diagnostic_view(item) for item in result.diagnostics])
            assert 'credential' not in public and 'secret' not in public and 'https://' not in public
            try:
                result.require()
            except ExecutionFailure as error:
                assert error.diagnostic.diagnostic_id in causes
            else:
                raise AssertionError('A failed run cannot satisfy require()')


def test_exception_text_cannot_impersonate_a_typed_error():
    diagnostic = normalize_exception(ValueError('http.forbidden'))[-1]
    assert diagnostic.code=='internal.error'
    assert diagnostic.safe_cause.exception_type=='ValueError'


def test_an_unsafe_logical_origin_does_not_erase_the_exception_class():
    trigger = eval("lambda: int('invalid')",{'__name__':'stratbox.fixture'})
    try:
        trigger()
    except ValueError as error:
        diagnostic = normalize_exception(error)[-1]
    assert diagnostic.safe_cause.exception_type=='ValueError'
    assert diagnostic.safe_cause.origin is None


def test_recovered_undeclared_diagnostic_keeps_success_and_is_still_retained():
    with ExecutionService() as service:
        with service.run(plan(1,declared=False,method='recovered_failure'),timeout=5) as result:
            assert result.outcome=='succeeded'
            original = next(item for item in result.diagnostics if item.code=='http.timeout')
            violation = next(item for item in result.diagnostics if item.code=='diagnostic.contract_violation')
            assert original.diagnostic_id in violation.cause_refs
            assert result.diagnostic(original.diagnostic_id) is original


@pytest.mark.parametrize('cancel', (False, True))
@pytest.mark.parametrize('output', (False, True))
def test_recovered_diagnostic_leaves_command_accepting_until_result_is_established(cancel, output):
    from stratbox.core.storage.evidence.store import StateEvidenceStore

    journal = StateEvidenceStore(GateJournal('diagnostic.emitted'))
    with ExecutionService(store=journal) as service:
        method = 'recovered_failure' if output else 'recovered_empty'
        handle = service.submit(plan(1, method=method, output=output))
        try:
            assert journal._backend.entered.wait(3)
            snapshot = handle.snapshot()
            assert tuple(snapshot['tasks'].values()) == ('accepting',)
            task_id, = snapshot['tasks']
            with pytest.raises(TimeoutError):
                handle.result(0)
            assert not any(fact.kind == 'acceptance.committed' for fact in journal.journal.read(run_id=handle.run_id))
            if cancel:
                assert handle.cancel() is True
        finally:
            journal._backend.release.set()
        with handle.result(3) as result:
            expected = 'cancelled' if cancel else 'succeeded'
            assert result.outcome == expected
            assert handle.snapshot()['tasks'][task_id] == expected
            facts = journal.journal.read(run_id=handle.run_id)
            committed = [fact for fact in facts if fact.kind == 'acceptance.committed']
            assert len(committed) == int(output and not cancel)
            if committed:
                record, = journal.evidence.acceptance_records(committed[0])
                assert record['producer_outcome'] == expected


def test_supplied_diagnostic_is_projected_through_catalog_before_publication():
    with ExecutionService() as service:
        with service.run(plan(1,method='untrusted_completion'),timeout=5) as result:
            occurrence = next(item for item in result.diagnostics if item.code=='http.forbidden')
            assert dict(occurrence.context)=={'status_code':403}
            assert occurrence.omitted_context_fields==1 and occurrence.evidence_ref is None
            assert occurrence.location.run_id==result.run_id and occurrence.location.task_id
            assert 'private' not in json.dumps(diagnostic_view(occurrence))


def test_a_cached_cause_is_not_duplicated_by_an_execution_wrapper():
    original = ExecutionFailure('http.timeout')
    occurrence = normalize_exception(original)[-1]
    wrapped = ExecutionFailure(occurrence)
    wrapped.__cause__ = original
    assert normalize_exception(wrapped)==(occurrence,)


def test_oversized_admitted_context_keeps_primary_code_and_reports_omitted_fields():
    definition = ErrorDefinition('fixture.large_context',ErrorCategory.INPUT,'Large context',
        'A bounded fixture condition.','fixture',context_schema={
            'field'+str(index):ContextField('text',max_length=2048) for index in range(16)})
    occurrence = diagnostic_for(definition.ref,catalog=ErrorCatalog((definition,)),
        context={'field'+str(index):'x'*2048 for index in range(16)})
    assert occurrence.code==definition.code
    assert occurrence.omitted_context_fields>0
    assert len(json.dumps(dict(occurrence.context)).encode())<=8192


def test_reserved_emergency_diagnostics_have_an_independent_finite_byte_limit():
    buffer = DiagnosticBuffer(capacity=1,max_bytes=1,emergency_capacity=2,max_emergency_bytes=1)
    buffer.append(diagnostic_for('journal.publication_failed'),emergency=True)
    assert len(buffer)==0 and buffer.byte_size==0 and buffer.omitted_count==1


def test_bounded_buffer_counts_omissions_and_reserves_emergency_capacity():
    values = [normalize_exception(ExecutionFailure('http.forbidden'))[-1] for _ in range(15)]
    buffer = DiagnosticBuffer(capacity=3,max_bytes=100000,emergency_capacity=2)
    buffer.extend(values)
    assert len(buffer)==3 and buffer.omitted_count==12
    buffer.append(values[0])
    assert buffer.omitted_count==12
    emergency = normalize_exception(ExecutionFailure('journal.publication_failed'))[-1]
    buffer.append(emergency,emergency=True)
    assert buffer[-1] is emergency and len(buffer)==4


def test_run_diagnostic_bound_is_explicit_and_does_not_change_failure_outcome():
    with ExecutionService(settings=ExecutionSettings(diagnostic_capacity=4)) as service:
        with service.run(plan(),timeout=10) as result:
            assert result.outcome=='failed'
            assert result.diagnostics_truncated and result.diagnostics_omitted_count>0
            assert len(result.diagnostics)<=4
