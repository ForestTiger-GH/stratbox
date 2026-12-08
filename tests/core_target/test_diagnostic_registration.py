"""Final scope failures have one journal identity and bounded causal ownership."""
from dataclasses import replace

import pytest

from stratbox.actions.catalog import ActionCatalog, DomainCatalog
from stratbox.actions.model import (
    AcceptanceContract, Call, CollectCall, CommandDefinition, GraphBody, MethodRef,
    OperationDefinition, OutputRef, PortContract, ReuseContract, SemanticPredicate,
)
from stratbox.actions.preparation import prepare
from stratbox.core.execution.admission.binding import AdmissionDecision
from stratbox.shared.errors.failures import ExecutionFailure, DiagnosticReference
from stratbox.core.observability.diagnostics import diagnostic_for
from stratbox.core.execution.contracts import CommandCompletion, ExecutionSettings
from stratbox.core.execution.service import ExecutionService
from stratbox.core.notifications import MemoryNotificationState
from stratbox.shared.errors import Diagnostic, DiagnosticBuffer, ErrorRef


BUILD = 'diagnostic-registration-test'
INTEGER = PortContract('integer', int)
RECOVERED_DIAGNOSTIC_IDS = {}


def negative(inputs, settings, context):
    return {'value': -1}


def forbidden(inputs, settings, context):
    raise ExecutionFailure('http.forbidden', context={'status_code': 403})


def forward(inputs, settings, context):
    return {'value': inputs['value']}


def recover_with_finding(inputs, settings, context):
    occurrence = context.diagnostic(ExecutionFailure('http.forbidden', context={'status_code': 403}))
    assert isinstance(occurrence, Diagnostic)
    RECOVERED_DIAGNOSTIC_IDS[context.run_id] = occurrence.diagnostic_id
    return CommandCompletion({'value': 1}, findings=(occurrence,))


def snapshot_plan(*definitions, selected=None):
    catalog = ActionCatalog({definition.id: definition for definition in definitions})
    return prepare(selected or definitions[-1].id, catalog=catalog,
        domains=DomainCatalog({}), build_identity=BUILD)


def source_definition():
    return CommandDefinition('command.fixture.negative', outputs={'value': INTEGER},
        method=MethodRef(__name__ + ':negative'), action_stage='calculate')


class RepeatedAssessmentService(ExecutionService):
    def _scope_assessment(self, run, scope):
        for _ in range(5):
            result = super()._scope_assessment(run, scope)
        return result


def test_repeated_scope_assessment_publishes_one_original_occurrence_and_notification():
    source = source_definition()
    inner = OperationDefinition('operation.fixture.rejected', outputs={'value':
        replace(INTEGER, predicates=(SemanticPredicate('', 'minimum', 0),))},
        body=GraphBody((Call('source', source.id),), {'value': OutputRef('source')}))
    consumer = CommandDefinition('command.fixture.consumer', inputs={'value': INTEGER},
        outputs={'value': INTEGER}, method=MethodRef(__name__ + ':forward'))
    outer = OperationDefinition('operation.fixture.consumer', outputs={'value': INTEGER},
        body=GraphBody((Call('inner', inner.id),
            Call('consumer', consumer.id, {'value': OutputRef('inner')})),
            {'value': OutputRef('consumer')}))
    plan = snapshot_plan(source, inner, consumer, outer)
    with RepeatedAssessmentService(build_identity=BUILD) as service:
        with service.run(plan) as result:
            occurrences = [item for item in result.diagnostics
                if item.code == 'acceptance.predicate' and item.location.action_id == inner.id]
            assert len(occurrences) == 1
            occurrence = occurrences[0]
            facts = service.journal.read()
            diagnostic_facts = [fact for fact in facts if fact.kind == 'diagnostic.emitted']
            ids = [fact.data['diagnostic_id'] for fact in diagnostic_facts]
            assert len(ids) == len(set(ids))
            assert ids.count(occurrence.diagnostic_id) == 1
            assert set(ids) == {item.diagnostic_id for item in result.diagnostics}
            completed = next(fact for fact in facts if fact.kind == 'scope.completed'
                and fact.data['action_id'] == inner.id)
            assert occurrence.diagnostic_id in completed.data['diagnostic_refs']
            state = MemoryNotificationState()
            intents = state.prepare(facts, selector={'kind': 'diagnostic.emitted'})
            assert {item['payload']['data']['diagnostic_id'] for item in intents} == set(ids)


def test_contract_violation_is_a_normal_diagnostic_fact_with_original_cause():
    command = CommandDefinition('command.fixture.undeclared', outputs={'value': INTEGER},
        method=MethodRef(__name__ + ':forbidden'))
    with ExecutionService(build_identity=BUILD) as service:
        with service.run(snapshot_plan(command)) as result:
            original = next(item for item in result.diagnostics if item.code == 'http.forbidden')
            violation = next(item for item in result.diagnostics if item.code == 'diagnostic.contract_violation')
            assert violation.cause_refs == (original.diagnostic_id,)
            events = [service.evidence.resolve_fact(fact).data['diagnostic'] for fact in service.journal.read()
                if fact.kind == 'diagnostic.emitted']
            assert sum(item['diagnostic_id'] == violation.diagnostic_id for item in events) == 1


def test_projection_minimum_refusal_is_an_applicable_execution_diagnostic():
    from stratbox.core.storage.source_state import MemorySourceState
    with MemorySourceState(max_records=1) as state:
        with ExecutionService(build_identity=BUILD, providers={'source_state': state}) as service:
            with service.run(snapshot_plan(source_definition())) as result:
                assert result.outcome == 'failed'
                assert 'evidence.projection_capacity_exhausted' in result.diagnostic_codes
                assert 'diagnostic.contract_violation' not in result.diagnostic_codes
                assert not any(fact.kind == 'work.started' for fact in service.journal.read())


def test_require_selects_required_scope_failure_after_optional_error():
    bad = CommandDefinition('command.fixture.optional', outputs={'value': INTEGER},
        method=MethodRef(__name__ + ':forbidden'), direct_errors=(ErrorRef('http.forbidden'),))
    source = source_definition()
    root = OperationDefinition('operation.fixture.required',
        outputs={'value': INTEGER, 'items': PortContract('items', tuple)},
        acceptance=AcceptanceContract(predicates=(SemanticPredicate('value', 'minimum', 0),)),
        body=GraphBody((Call('bad', bad.id, required=False), Call('source', source.id),
            CollectCall('report', (OutputRef('bad'), OutputRef('source')), optional_items=frozenset({0}))),
            {'value': OutputRef('source'), 'items': OutputRef('report', 'items')}))
    with ExecutionService(build_identity=BUILD, settings=ExecutionSettings(max_workers=1)) as service:
        with service.run(snapshot_plan(bad, source, root)) as result:
            assert result.outcome == 'failed'
            optional = next(item for item in result.diagnostics if item.code == 'http.forbidden')
            with pytest.raises(ExecutionFailure) as failure:
                result.require()
            assert failure.value.diagnostic.code == 'acceptance.predicate'
            assert failure.value.diagnostic.location.action_id == root.id
            assert optional.diagnostic_id not in result.failure_refs


def test_multiple_plan_admission_reasons_retain_decision_and_causal_summary():
    def reject(context):
        return AdmissionDecision.reject(context,
            'admission.effect_constraint', 'admission.destination_constraint')
    with ExecutionService(build_identity=BUILD, admission_guard=reject) as service:
        with pytest.raises(ExecutionFailure) as failure:
            service.run(snapshot_plan(source_definition()))
        error = failure.value
        assert error.code == 'admission.rejected'
        assert error.diagnostic.context['phase'] == 'plan'
        assert error.diagnostic.context['reason_count'] == 2
        assert len(error.admission_decision.reasons) == 2
        assert set(error.diagnostic.cause_refs) == {item.diagnostic_id for item in error.diagnostics[:-1]}
        assert error.diagnostic.context['binding_ref'] == error.admission_decision.binding_id
        assert not service.journal.read()
        assert service._coordinator._admitting == service._coordinator.admission.plan_nodes == service._coordinator.admission.plan_bytes == 0


def test_discarded_task_findings_keep_only_references_outside_run_payload_budget():
    command = CommandDefinition('command.fixture.many_failures', outputs={'value': INTEGER},
        method=MethodRef(__name__ + ':forbidden'), direct_errors=(ErrorRef('http.forbidden'),),
        reuse=ReuseContract(deterministic=False, shareable=False, completed=False))
    steps = tuple(Call(f'item{index}', command.id) for index in range(30))
    root = OperationDefinition('operation.fixture.many_failures',
        body=GraphBody(steps, {}, required_checks=tuple(step.step_id for step in steps)))
    with ExecutionService(build_identity=BUILD, settings=ExecutionSettings(diagnostic_capacity=2)) as service:
        with service.run(snapshot_plan(command, root)) as result:
            assert result.outcome == 'failed' and result.diagnostics_truncated
            full = {id(item) for task in service._coordinator._runs[result.run_id].tasks.values()
                for item in task.findings if isinstance(item, Diagnostic)}
            assert full <= {id(item) for item in result.diagnostics}
            assert any(isinstance(item, DiagnosticReference) for task in service._coordinator._runs[result.run_id].tasks.values()
                for item in task.findings)
            assert not service._coordinator._runs[result.run_id].scope_failures
            assert service._coordinator._runs[result.run_id].diagnostics.byte_size <= service.settings.max_diagnostic_bytes


def test_recent_discarded_occurrence_is_counted_once_with_bounded_bookkeeping():
    buffer = DiagnosticBuffer(capacity=1, max_bytes=1, emergency_capacity=1)
    first = diagnostic_for('internal.error')
    buffer.append(first)
    for _ in range(100):
        buffer.append(first)
    assert buffer.omitted_count == 1
    for _ in range(30):
        buffer.append(diagnostic_for('internal.error'))
    assert buffer.omitted_count == 31 and len(buffer) == 0
    assert len(buffer._recent_omissions) <= 2


@pytest.mark.parametrize('max_bytes', (100000, 1))
def test_recovered_completion_keeps_success_and_original_fact_when_retention_is_full(max_bytes):
    command = CommandDefinition('command.fixture.recovered_finding', outputs={'value': INTEGER},
        method=MethodRef(__name__ + ':recover_with_finding'), direct_errors=(ErrorRef('http.forbidden'),))
    settings = ExecutionSettings(diagnostic_capacity=1, max_diagnostic_bytes=max_bytes)
    with ExecutionService(build_identity=BUILD, settings=settings) as service:
        with service.run(snapshot_plan(command)) as result:
            assert result.outcome == 'succeeded' and result.output() == 1
            occurrence_id = RECOVERED_DIAGNOSTIC_IDS.pop(result.run_id)
            emitted = [service.evidence.resolve_fact(fact).data['diagnostic'] for fact in service.journal.read()
                if fact.kind == 'diagnostic.emitted']
            assert [(item['diagnostic_id'], item['code']) for item in emitted] == [
                (occurrence_id, 'http.forbidden')]
            findings = tuple(item for task in service._coordinator._runs[result.run_id].tasks.values() for item in task.findings)
            assert {item.diagnostic_id for item in findings} == {occurrence_id}
            if max_bytes == 1:
                assert result.diagnostics == () and result.diagnostics_omitted_count == 1
                assert all(isinstance(item, DiagnosticReference) for item in findings)
            else:
                assert result.diagnostic(occurrence_id).code == 'http.forbidden'
                assert result.diagnostics_omitted_count == 0
