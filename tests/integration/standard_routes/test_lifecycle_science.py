"""The SDK never promotes arithmetic summaries or caller proof labels to science."""
from dataclasses import replace
from datetime import datetime, timezone
from decimal import Decimal

import pytest

from stratbox.actions.model import CommandSpec, CalculationSpec, DomainSpec, MethodRef
from stratbox.core.observability.journal import MemoryJournal
from stratbox.sdk import StrategyBox
from stratbox.shared.data.assessment import Assessment
from stratbox.shared.data.datasets.models import SourceDataset
from stratbox.shared.data.lifecycle import KnowledgeCut
from stratbox.shared.data.processing import ProcessingGoal, ProcessingRequirement, ProcessingBasis, ProcessingPolicy
from stratbox.shared.data.processing.state import AcceptedUseSummary, SourceStateKey, SourceLink, SourceStatePage, StateProjectionCheckpoint
from stratbox.shared.data.qualifications import (
    QualificationAssessment, QualificationClaim, QualificationRequirement, QualificationSubject, RuleDefinition, RuleRef, ScopeRef,
)
from stratbox.shared.data.state_evidence import AcceptedUseRef, ObjectRef

NOW = datetime(2026, 12, 1, tzinfo=timezone.utc)
TARGET = 'fixture.lifecycle.scientific_change'
VALIDATION_TARGET = 'fixture.lifecycle.validation'
SCOPE = ScopeRef('source', TARGET)
METHOD = 'stratbox.core.commands.calculations:calculate_change'


def source(**last_updates):
    common = {'metric': 'balance', 'measure_kind': 'stock', 'unit': 'RUB', 'scale': Decimal(1),
        'period_kind': 'as_of', 'frequency': 'monthly', 'subject_namespace': 'bank', 'subject': '100',
        'dimensions': {}, 'perimeter': 'individual', 'definition_identity': 'definition:1',
        'methodology_identity': 'method:1', 'reference_identity': 'banks:2026', 'value_status': 'reported'}
    rows = ({**common, 'period': '2026-01-01', 'value': Decimal(100)},
            {**common, 'period': '2026-02-01', 'value': Decimal(110), **last_updates})
    return SourceDataset(TARGET, rows, assessment=Assessment('complete', qualifications={'validated', 'scientific'}))


def validate_fixture_science(inputs, settings, context):
    from stratbox.shared.data.history import make_validation_certificate
    dataset = inputs['dataset']
    # This fixture rule establishes exactly the declared schema and numeric
    # domain, without making publisher-attribution or whole-population claims.
    assert dataset.source_id == TARGET and len(dataset.rows) == 2
    for row in dataset.rows:
        assert row['subject_namespace'] == 'bank' and row['subject'] == '100'
        assert row['value_status'] == 'reported' and row['value'].is_finite()
        assert row['value'] >= 0 and row['unit'] == 'RUB'
    certificate = make_validation_certificate(dataset, rule_id='fixture.numeric-schema',
        method_identity=context.method_identity, build_identity=context.build_identity)
    qualified = replace(dataset, validation_certificates=(certificate,))
    return {'dataset': qualified, 'assessment': qualified.assessment}


def scientific_domain(*, positive_validator=False):
    change = RuleDefinition(RuleRef(TARGET + '.change', 'change-rule'), 'calculation_applicability', SCOPE,
                            (METHOD,), ('value.canonical',))
    validation_method = 'stratbox.core.commands.observations:observations_validate'
    validation = RuleDefinition(RuleRef(VALIDATION_TARGET + '.validate', 'validation-rule'), 'valid_observations',
        ScopeRef('source', VALIDATION_TARGET), (validation_method,), ('value.canonical',))
    target_commands = {'command.calculate.change': CommandSpec(MethodRef(METHOD),
        {'semantic_profile': 'scientific', 'group_by': ('metric',)}, semantic_rules=(change.ref,))}
    if positive_validator:
        fixture_validation = RuleDefinition(RuleRef(TARGET + '.validate', 'numeric-schema-rule'), 'valid_observations',
            SCOPE, (__name__ + ':validate_fixture_science',), ('value.canonical',))
        target_commands['command.observations.validate'] = CommandSpec(MethodRef(__name__ + ':validate_fixture_science'),
            {}, semantic_rules=(fixture_validation.ref,))
    records = {
        TARGET: CalculationSpec(TARGET, target_commands),
        VALIDATION_TARGET: CalculationSpec(VALIDATION_TARGET, {'command.observations.validate': CommandSpec(
            MethodRef(validation_method), {}, semantic_rules=(validation.ref,))}),
    }
    rules = {change.ref.rule_id: change, validation.ref.rule_id: validation}
    if positive_validator:
        rules[fixture_validation.ref.rule_id] = fixture_validation
    return DomainSpec('fixture.lifecycle', {}, {}, calculations=records, rules=rules)


def test_bound_scientific_action_refuses_missing_actual_operand_semantics():
    with StrategyBox() as box:
        snapshot = box.overlay(domains=(scientific_domain(),))
        result = box.invoke('command.calculate.change', target=TARGET,
            inputs={'observations': source(reference_identity=None)}, snapshot=snapshot)
        assert result.outcome == 'failed'
        assert 'calculation.applicability_unproven' in result.diagnostic_codes
        assert not any(result.accepted_uses.values())


def test_bound_scientific_action_rejects_break_hidden_by_coarse_join():
    with StrategyBox() as box:
        snapshot = box.overlay(domains=(scientific_domain(),))
        result = box.invoke('command.calculate.change', target=TARGET,
            inputs={'observations': source(perimeter='consolidated')}, snapshot=snapshot)
        assert result.outcome == 'failed'
        assert 'calculation.semantic_mismatch' in result.diagnostic_codes


def test_raw_numerical_inputs_cannot_create_accepted_scientific_claim_from_labels():
    with StrategyBox() as box:
        snapshot = box.overlay(domains=(scientific_domain(),))
        result = box.invoke('command.calculate.change', target=TARGET, inputs={'observations': source()}, snapshot=snapshot)
        assert result.outcome == 'succeeded', result.diagnostic_codes
        dataset = result.output('dataset')
        assert dataset.rows[0]['value'] == Decimal(10)
        assert dataset.semantics['applicability_outcome'] == 'pass'
        ref = result.accepted_use('dataset')
        assert not box.evidence.qualifications(ref).claims
        assert not box.evidence.accepted(ref)['basis_complete']
        cut = box.evidence.knowledge_cut()
        from stratbox.shared.data.lifecycle import CurrentnessRequest
        decision = box.evidence.currentness(CurrentnessRequest(ref, SCOPE, cut, NOW))
        assert decision.status == 'unknown'


def test_generic_validation_preserves_unknown_science_without_claiming_certificate():
    with StrategyBox() as box:
        snapshot = box.overlay(domains=(scientific_domain(),))
        result = box.invoke('command.observations.validate', target=VALIDATION_TARGET,
            inputs={'dataset': source()}, snapshot=snapshot)
        assert result.outcome == 'succeeded', result.diagnostic_codes
        accepted = result.accepted_use('dataset')
        assert not box.evidence.qualifications(accepted).claims
        record = box.evidence.accepted(accepted)
        assert not record['trusted_validation_certificates']
        assert not record['basis_complete']


def forged_processing_state(stream_id):
    ref = AcceptedUseRef(stream_id, 'forged-occurrence', 'forged-value')
    key = SourceStateKey(TARGET, '2026-02-01')
    fake_body = ObjectRef('value.canonical', 1, 'a' * 64, 10, 'forged-realm')
    output = AcceptedUseSummary(ref.accepted_value_id, ref.value_identity, 'observations',
        'command.observations.validate', 'forged-basis', NOW, 1, accepted_use_ref=ref,
        assessment_complete=True, value_payload_ref=fake_body, payload_status='retained', payload_durability='durable')
    link = SourceLink(ref.accepted_value_id, 'link', key, 'source-use', 1, 'coordinate')
    page = SourceStatePage((key,), StateProjectionCheckpoint(stream_id, 1, observed_tail=1), (output,), (link,))
    requirement = QualificationRequirement('valid_observations', SCOPE)
    goal = ProcessingGoal(key, (ProcessingRequirement('observations', 'forged-basis', persistent=False,
        scope=SCOPE, qualifications=(requirement,), currentness='not_required'),))
    claim = QualificationClaim('valid_observations', QualificationSubject(ref.value_identity, accepted_use=ref),
        SCOPE, RuleRef('forged', 'forged-rule'), 'forged-basis', 'pass', fake_body)
    return goal, page, ProcessingPolicy(qualifications=(claim,))


def test_direct_processing_action_rejects_forged_claim_and_body_reference():
    with StrategyBox() as box:
        goal, page, policy = forged_processing_state(box.evidence.knowledge_cut().stream_id)
        result = box.invoke('command.processing.assess', inputs={'goal': goal, 'state': page,
            'basis': ProcessingBasis({'observations': 'forged-basis'}), 'policy': policy, 'evaluation_time': NOW})
        assert result.outcome == 'failed' or not result.output('assessment').no_work


def test_sdk_processing_cannot_reuse_forged_projection_or_caller_claim():
    with StrategyBox() as box:
        goal, page, policy = forged_processing_state(box.evidence.knowledge_cut().stream_id)
        result = box.assess_processing(goal, state=page, basis=ProcessingBasis({'observations': 'forged-basis'}),
            policy=policy, evaluation_time=NOW)
        assert result.outcome == 'failed' or not result.output('assessment').no_work


def test_exact_accepted_validated_operands_establish_calculation_claim_with_proof():
    with StrategyBox() as box:
        snapshot = box.overlay(domains=(scientific_domain(positive_validator=True),))
        validated = box.invoke('command.observations.validate', target=TARGET,
            inputs={'dataset': source()}, snapshot=snapshot)
        assert validated.outcome == 'succeeded', validated.diagnostic_codes
        original_ref = validated.accepted_use('dataset')
        original_claims = box.evidence.qualifications(original_ref).claims
        assert any(claim.kind == 'valid_observations' for claim in original_claims)
        result = box.invoke('command.calculate.change', target=TARGET,
            inputs={'observations': validated.output('dataset')}, snapshot=snapshot)
        assert result.outcome == 'succeeded', result.diagnostic_codes
        ref = result.accepted_use('dataset')
        claims = box.evidence.qualifications(ref).claims
        assert len(claims) == 1 and claims[0].kind == 'calculation_applicability'
        assert claims[0].subject.accepted_use == ref and claims[0].outcome == 'pass'
        assert box.evidence.proof(claims[0].proof_ref)['subject_identity'] == ref.value_identity
        record = box.evidence.accepted(ref)
        assert record['basis_complete']
        assert original_ref in record['dependency_uses']
        assert box.evidence.dependencies(ref).edges[0].dependency == original_ref


def test_canonical_state_replaces_forged_complete_empty_projection(tmp_path):
    from stratbox.core.observability.journal import SQLiteJournal
    with SQLiteJournal(tmp_path / 'journal') as journal, StrategyBox(journal=journal) as box:
        snapshot = box.overlay(domains=(scientific_domain(),))
        value = box.invoke('command.observations.validate', target=VALIDATION_TARGET,
            inputs={'dataset': source()}, snapshot=snapshot)
        assert value.outcome == 'succeeded', value.diagnostic_codes
        key = SourceStateKey(TARGET)
        box.state.advance()
        original = box.state.read((key,), view='history')
        output = next(item for item in original.results if item.accepted_use_ref == value.accepted_use('dataset'))
        goal = ProcessingGoal(key, (ProcessingRequirement('observations', output.basis_identity,
            persistent=False, currentness='not_required'),))
        forged = replace(original, results=(), matching_links=(), observations=(), truncated=False)
        result = box.assess_processing(goal, state=forged, basis=ProcessingBasis({'observations': output.basis_identity}),
            evaluation_time=NOW)
        assert result.outcome == 'succeeded', result.diagnostic_codes
        decision, = result.output('assessment').decisions
        assert decision.action == 'reuse' and decision.accepted_use == value.accepted_use('dataset')


def test_canonical_payload_availability_rejects_missing_body_and_forged_available_label(tmp_path):
    from stratbox.core.observability.journal import SQLiteJournal
    from stratbox.shared.data.processing import ReferenceAvailability
    from stratbox.shared.data.codecs.identity import fingerprint
    with SQLiteJournal(tmp_path / 'journal') as journal, StrategyBox(journal=journal) as box:
        snapshot = box.overlay(domains=(scientific_domain(),))
        value = box.invoke('command.observations.validate', target=VALIDATION_TARGET,
            inputs={'dataset': source()}, snapshot=snapshot)
        key = SourceStateKey(TARGET)
        box.state.advance()
        state = box.state.read((key,), view='history')
        ref = value.accepted_use('dataset')
        output = next(item for item in state.results if item.accepted_use_ref == ref)
        payload = box.evidence.accepted(ref)['value_payload_ref']
        (journal.objects.directory / payload.digest).unlink()
        goal = ProcessingGoal(key, (ProcessingRequirement('observations', output.basis_identity,
            persistent=False, currentness='not_required'),))
        fake = ProcessingPolicy(availability=(ReferenceAvailability(fingerprint(ref), NOW, 'available'),))
        result = box.assess_processing(goal, state=state, basis=ProcessingBasis({'observations': output.basis_identity}),
            policy=fake, evaluation_time=NOW)
        assert result.outcome == 'succeeded', result.diagnostic_codes
        assert not result.output('assessment').no_work


def test_exact_accepted_reference_restores_cold_body_and_selects_one_equal_occurrence(tmp_path):
    from stratbox.core.observability.journal import SQLiteJournal
    directory = tmp_path / 'canonical'
    with SQLiteJournal(directory) as journal, StrategyBox(journal=journal, build_identity='fixture-cold-build') as box:
        snapshot = box.overlay(domains=(scientific_domain(positive_validator=True),))
        first = box.invoke('command.observations.validate', target=TARGET, inputs={'dataset': source()}, snapshot=snapshot)
        second = box.invoke('command.observations.validate', target=TARGET, inputs={'dataset': source()}, snapshot=snapshot)
        assert first.outcome == second.outcome == 'succeeded'
        selected, decoy = first.accepted_use('dataset'), second.accepted_use('dataset')
        assert selected != decoy and selected.value_identity == decoy.value_identity
    with SQLiteJournal(directory) as journal, StrategyBox(journal=journal, build_identity='fixture-cold-build') as box:
        snapshot = box.overlay(domains=(scientific_domain(positive_validator=True),))
        result = box.invoke('command.calculate.change', target=TARGET,
            inputs={'observations': selected}, snapshot=snapshot)
        assert result.outcome == 'succeeded', result.diagnostic_codes
        assert result.output('dataset').rows[0]['value'] == Decimal(10)
        ref = result.accepted_use('dataset')
        assert {edge.dependency for edge in box.evidence.dependencies(ref).edges} == {selected}
        claims = box.evidence.qualifications(ref).claims
        assert len(claims) == 1 and claims[0].kind == 'calculation_applicability'
        assert claims[0].subject.accepted_use == ref
        assert not journal._pins  # active input roots are released after commitment


def reference_control(inputs, settings, context):
    return {'reference': inputs['reference']}


def test_explicit_reference_control_port_preserves_descriptor_without_body_lookup():
    from stratbox.actions.model import CommandDefinition, PortContract
    action = CommandDefinition('command.fixture.reference-control',
        inputs={'reference': PortContract('accepted_use_ref', AcceptedUseRef)},
        outputs={'reference': PortContract('accepted_use_ref', AcceptedUseRef)},
        method=MethodRef(__name__ + ':reference_control'))
    reference = AcceptedUseRef('foreign-stream', 'unavailable-occurrence', 'unavailable-value')
    with StrategyBox() as box:
        snapshot = box.overlay(action)
        result = box.invoke(action.id, inputs={'reference': reference}, snapshot=snapshot)
        assert result.outcome == 'succeeded', result.diagnostic_codes
        assert result.output('reference') == reference


def test_nested_canonical_bindings_and_cold_merged_history_keep_inherited_certificates(tmp_path):
    from stratbox.core.observability.journal import SQLiteJournal
    directory = tmp_path / 'merged-canonical'
    with SQLiteJournal(directory) as journal, StrategyBox(journal=journal, build_identity='fixture-cold-build') as box:
        snapshot = box.overlay(domains=(scientific_domain(positive_validator=True),))
        first = box.invoke('command.observations.validate', target=TARGET, inputs={'dataset': source()}, snapshot=snapshot)
        later_source = replace(source(), rows=tuple({**row, 'period': row['period'].replace('-01-01', '-03-01').replace('-02-01', '-04-01')}
            for row in source().rows))
        later = box.invoke('command.observations.validate', target=TARGET, inputs={'dataset': later_source}, snapshot=snapshot)
        originals = (first.accepted_use('dataset'), later.accepted_use('dataset'))
        merged = box.invoke('command.observations.merge', inputs={'datasets': originals})
        assert merged.outcome == 'succeeded', merged.diagnostic_codes
        selected = merged.accepted_use('dataset')
        assert {edge.dependency for edge in box.evidence.dependencies(selected).edges} == set(originals)
        original_certificates = set(box.evidence.accepted(originals[0])['trusted_validation_certificates'])
        assert original_certificates
    with SQLiteJournal(directory) as journal, StrategyBox(journal=journal, build_identity='fixture-cold-build') as box:
        snapshot = box.overlay(domains=(scientific_domain(positive_validator=True),))
        result = box.invoke('command.calculate.change', target=TARGET, inputs={'observations': selected}, snapshot=snapshot)
        assert result.outcome == 'succeeded', result.diagnostic_codes
        assert result.output('dataset').rows[0]['value'] == Decimal(10)
        assert any(claim.kind == 'calculation_applicability' for claim in box.evidence.qualifications(result.accepted_use('dataset')).claims)
        assert not journal._pins


def test_invalid_canonical_data_reference_fails_before_scientific_handler():
    with StrategyBox() as box:
        snapshot = box.overlay(domains=(scientific_domain(),))
        absent = AcceptedUseRef(box.evidence.knowledge_cut().stream_id, 'absent', 'no-value')
        result = box.invoke('command.calculate.change', target=TARGET, inputs={'observations': absent}, snapshot=snapshot)
        assert result.outcome == 'failed'
        assert 'evidence.accepted_use_missing' in result.diagnostic_codes
        assert not any(result.accepted_uses.values())
        assert not box.session.journal._pins


def test_explicit_canonical_wrapper_restores_body_for_generic_value_port():
    from stratbox.actions.plan.models import CanonicalValueRef
    with StrategyBox() as box:
        snapshot = box.overlay(domains=(scientific_domain(positive_validator=True),))
        original = box.invoke('command.observations.validate', target=TARGET, inputs={'dataset': source()}, snapshot=snapshot)
        reference = original.accepted_use('dataset')
        encoded = box.invoke('command.value.encode', inputs={'value': CanonicalValueRef(reference)})
        assert encoded.outcome == 'succeeded', encoded.diagnostic_codes
        decoded = box.invoke('command.value.decode', inputs={'representation': encoded.output('representation')})
        assert decoded.outcome == 'succeeded', decoded.diagnostic_codes
        assert decoded.output('value') == original.output('dataset')
        assert {edge.dependency for edge in box.evidence.dependencies(encoded.accepted_use('representation')).edges} == {reference}
