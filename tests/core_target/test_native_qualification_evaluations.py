"""Trusted native evaluation, exact operands and every shared logical subject."""
from dataclasses import replace
from threading import Event

import pytest

from plan_helpers import authored_plan
from stratbox.actions.model import MethodRef, PortContract, ReuseContract
from stratbox.actions.plan.models import BoundCommand, CommandTask, PreparedPlan, ValueRef
from stratbox.core.execution.service import ExecutionService
from stratbox.shared.data.codecs.identity import fingerprint
from stratbox.shared.data.qualifications import (
    QualificationAssessment, QualificationFinding, RuleDefinition, RuleRef, ScopeRef,
)


SCOPE = ScopeRef('source', 'fixture.native')
ENTERED, RELEASE = Event(), Event()
CALLS = []


def native_input(inputs, settings, context):
    return {'value': {'finite_native_measurement': 7}}


def native_evaluation(inputs, settings, context):
    CALLS.append(context.task_id)
    if settings.get('gated'):
        ENTERED.set()
        assert RELEASE.wait(8)
    evaluation = QualificationAssessment(
        settings.get('method', __name__ + ':native_evaluation'),
        settings.get('scope', SCOPE),
        (settings.get('operand', fingerprint(inputs['value'])),),
        settings.get('outcome', 'pass'),
        (QualificationFinding('finite_model', settings.get('finding', 'pass'), 'fixture.checked'),))
    context.qualify(settings.get('output', 'value'), evaluation,
        proof={'actual_measurement': inputs['value']['finite_native_measurement']})
    return {'value': {'certified_native_measurement': 14}}


def _plan(*, settings=None, declared=True, pair=False):
    seed = BoundCommand('command.fixture.native.input', MethodRef(__name__ + ':native_input'),
        {}, {}, {'value': PortContract('native')}, reuse=ReuseContract(shareable=False))
    method = MethodRef(__name__ + ':native_evaluation', work_dependencies=())
    rule = RuleDefinition(RuleRef('fixture.native.derive', 'reviewed-v1'),
        'scientific_derivation', SCOPE, (method.locator,), ('value.canonical', 'value.manifest'))
    work = BoundCommand('command.fixture.native.evaluate', method, settings or {},
        {'value': PortContract('native')}, {'value': PortContract('native')},
        semantic_rules=(rule,) if declared else (), reuse=ReuseContract.deterministic_work(completed=True))
    tasks, outputs = [], {}
    for index in range(2 if pair else 1):
        key = str(index)
        tasks.append(CommandTask('input-' + key, seed, {}, scope_id='input-' + key))
        tasks.append(CommandTask('evaluate-' + key, work, {'value': ValueRef('input-' + key)},
            deps=('input-' + key, *(('evaluate-0',) if index and not (settings or {}).get('gated') else ())),
            scope_id='evaluate-' + key))
        outputs['input-' + key] = ValueRef('input-' + key)
        outputs['value-' + key] = ValueRef('evaluate-' + key)
    return authored_plan(PreparedPlan('native.evaluation', tuple(tasks), (), outputs,
        'native.evaluation', 'test'))


@pytest.mark.parametrize('concurrent', (False, True), ids=('completed-reuse', 'coalesced'))
def test_native_evaluation_rebinds_every_exact_logical_input_and_output(concurrent):
    from tests.core_target.test_reuse_qualification import wait_for_consumer
    CALLS.clear(); ENTERED.clear(); RELEASE.clear()
    with ExecutionService() as service:
        handle = service.submit(_plan(settings={'gated': concurrent}, pair=True))
        if concurrent:
            try:
                assert ENTERED.wait(5)
                wait_for_consumer(handle, 'evaluate-1')
            finally:
                RELEASE.set()
        with handle.result(10) as result:
            assert result.outcome == 'succeeded', result.diagnostics
            assert len(CALLS) == 1
            references = [result.accepted_use('value-' + str(index)) for index in range(2)]
            assert references[0] != references[1]
            for index, reference in enumerate(references):
                record = service.evidence.accepted_record(reference)
                claim, = record['qualification_claims']
                assert claim.outcome == 'pass' and claim.subject.accepted_use == reference
                proof = service.evidence.proof(claim.proof_ref, max_bytes=1024**2)
                assert proof['domain_proof'] == {'actual_measurement': 7}
                assert proof['input_uses'] == (result.accepted_use('input-' + str(index)),)
                assert proof['evaluation'].operand_identities == (
                    result.accepted_use('input-' + str(index)).value_identity,)


@pytest.mark.parametrize('settings,declared,code', (
    ({'method': 'caller:pretend'}, True, 'qualification.producer_not_competent'),
    ({'scope': ScopeRef('source', 'other')}, True, 'qualification.producer_not_competent'),
    ({'operand': 'unaccepted-value'}, True, 'qualification.authority_required'),
    ({'output': 'other'}, True, 'qualification.subject_mismatch'),
    ({'finding': 'fail'}, True, 'qualification.assessment_invalid'),
    ({}, False, 'qualification.producer_not_competent'),
))
def test_native_evaluation_cannot_mint_catalog_or_operand_authority(settings, declared, code):
    with ExecutionService() as service, service.run(_plan(settings=settings, declared=declared)) as result:
        assert result.outcome == 'failed'
        assert code in {item.code for item in result.diagnostics}
        assert 'value-0' not in result.outputs


def test_competent_negative_native_evaluation_remains_a_negative_canonical_claim():
    with ExecutionService() as service, service.run(_plan(settings={'outcome': 'fail'})) as result:
        assert result.outcome == 'succeeded', result.diagnostics
        record = service.evidence.accepted_record(result.accepted_use('value-0'))
        claim, = record['qualification_claims']
        assert claim.outcome == 'fail'
        assert claim.subject.accepted_use == result.accepted_use('value-0')
