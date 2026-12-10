"""Direct strict consumers honor scoped revocation independently of planning."""
from datetime import datetime, timezone

import pytest

from tests.integration.standard_routes.test_lifecycle_science import TARGET, SCOPE, scientific_domain, source
from stratbox.actions.model import CommandDefinition, MethodRef, PortContract, ReuseContract
from stratbox.sdk import StrategyBox
from stratbox.shared.data.datasets.models import SourceDataset
from stratbox.shared.data.lifecycle import ChangeObservation
from stratbox.shared.data.processing.basis import BasisKey, BasisManifest, BasisUse
from stratbox.shared.data.qualifications import QualificationClaim, QualificationRequirement, QualificationSubject, RuleRef
from stratbox.shared.data.state_evidence import AcceptedUseRef

CALLS = []


def consume_scientific(inputs, settings, context):
    CALLS.append('executed')
    return {'value': len(inputs['dataset'].rows)}


def negative_qualification(journal, claim, outcome):
    key = BasisKey('semantic_rule', claim.rule.rule_id)
    basis = BasisManifest((BasisUse('semantic_rule', key, claim.rule.identity, 'reviewed_rule', claim.scope),))
    proof = journal._backend.objects.put('proof.fixture', {'reason': 'reviewed negative qualification'})
    rule = RuleRef('fixture.negative', 'negative-rule')
    negative = QualificationClaim(claim.kind, QualificationSubject('invalidator', pending_member='data'),
        claim.scope, rule, basis.identity, outcome, proof)
    journal.acceptance.commit_acceptance(commit_id='invalidator', run_id='fixture', records=({
        'accepted_value_id': 'invalidator', 'value_identity': 'invalidator', 'output_name': 'data',
        'producer_action_id': 'command.fixture.invalidate', 'producer_authority': 'validation',
        'basis_manifest': basis, 'basis_complete': True, 'basis_cut': journal.evidence.knowledge_cut(),
        'qualification_claims': (negative,), 'change_receipts': ((key, claim.scope, rule.identity),),
    },))
    evidence = AcceptedUseRef(journal.journal.stream_id, 'invalidator', 'invalidator')
    journal.lifecycle.observe_change(ChangeObservation('negative',
        'qualification_invalidated' if outcome == 'fail' else 'qualification_disputed',
        key, claim.scope, claim.rule.identity, None, evidence, datetime.now(timezone.utc), rule.identity))


def strict_action(*, cached=False):
    return CommandDefinition('command.fixture.strict-consumer',
        inputs={'dataset': PortContract('dataset', SourceDataset,
            qualification_requirements=(QualificationRequirement('valid_observations', SCOPE),))},
        outputs={'value': PortContract('value', int)},
        method=MethodRef(__name__ + ':consume_scientific', work_dependencies=() if cached else None),
        reuse=ReuseContract.deterministic_work(completed=True) if cached else ReuseContract())


@pytest.mark.parametrize('outcome', ('fail', 'conflicted'))
def test_direct_strict_action_rejects_revoked_claim_before_handler(outcome):
    CALLS.clear()
    with StrategyBox() as box:
        snapshot = box.overlay(strict_action(), domains=(scientific_domain(positive_validator=True),))
        original = box.invoke('command.observations.validate', target=TARGET, inputs={'dataset': source()}, snapshot=snapshot)
        assert original.outcome == 'succeeded', original.diagnostic_codes
        reference = original.accepted_use('dataset')
        claim = next(item for item in box.evidence.qualifications(reference).claims if item.kind == 'valid_observations')
        negative_qualification(box.session.store, claim, outcome)
        result = box.invoke('command.fixture.strict-consumer', inputs={'dataset': reference}, snapshot=snapshot)
        assert result.outcome == 'failed', result.diagnostic_codes
        assert not CALLS
        assert 'qualification.authority_required' in result.diagnostic_codes
        assert box.evidence.value(reference) == original.output('dataset')


def test_completed_work_cannot_rely_on_a_later_revoked_qualification():
    CALLS.clear()
    with StrategyBox() as box:
        snapshot = box.overlay(strict_action(cached=True), domains=(scientific_domain(positive_validator=True),))
        original = box.invoke('command.observations.validate', target=TARGET, inputs={'dataset': source()}, snapshot=snapshot)
        reference = original.accepted_use('dataset')
        first = box.invoke('command.fixture.strict-consumer', inputs={'dataset': reference}, snapshot=snapshot)
        assert first.outcome == 'succeeded', first.diagnostic_codes
        assert CALLS == ['executed']
        accepted = box.evidence.accepted(first.accepted_use('value'))
        assert accepted['required_input_qualifications'][0][0] == reference
        claim = next(item for item in box.evidence.qualifications(reference).claims if item.kind == 'valid_observations')
        negative_qualification(box.session.store, claim, 'fail')
        second = box.invoke('command.fixture.strict-consumer', inputs={'dataset': reference}, snapshot=snapshot)
        assert second.outcome == 'failed', second.diagnostic_codes
        assert CALLS == ['executed']
        assert 'qualification.authority_required' in second.diagnostic_codes
        assert not any(second.accepted_uses.values())


def test_strict_consumer_cannot_inherit_qualification_from_equal_replayed_body():
    CALLS.clear()
    command = strict_action()
    with StrategyBox() as box:
        snapshot = box.overlay(command, domains=(scientific_domain(positive_validator=True),))
        with box.invoke('command.observations.validate', target=TARGET, inputs={'dataset': source()},
                        snapshot=snapshot) as original:
            assert original.outcome == 'succeeded', original.diagnostic_codes
            reference = original.accepted_use('dataset')
        with box.invoke('command.value.encode', inputs={'value': box.evidence.bind(reference)},
                        snapshot=snapshot) as encoded:
            assert encoded.outcome == 'succeeded', encoded.diagnostic_codes
            representation = encoded.accepted_use('representation')
        with box.invoke('command.value.decode', inputs={'representation': box.evidence.bind(representation)},
                        snapshot=snapshot) as decoded:
            assert decoded.outcome == 'succeeded', decoded.diagnostic_codes
            replayed = decoded.accepted_use('value')
        assert replayed != reference and replayed.value_identity == reference.value_identity
        assert not box.evidence.qualifications(replayed).claims

        with box.invoke(command.id, inputs={'dataset': replayed}, snapshot=snapshot) as result:
            assert result.outcome == 'failed', result.diagnostic_codes
            assert any(item.code == 'qualification.authority_required'
                       and item.location.stage == 'admission.input_reliance' for item in result.diagnostics)
            assert not CALLS
            assert result.work_accounting.total.counts.producer_handoffs == 0
        with box.invoke(command.id, inputs={'dataset': reference}, snapshot=snapshot) as result:
            assert result.outcome == 'succeeded', result.diagnostic_codes
            assert CALLS == ['executed']


def test_atomic_commit_rechecks_qualification_after_preparation(monkeypatch):
    CALLS.clear()
    with StrategyBox() as box:
        snapshot = box.overlay(strict_action(), domains=(scientific_domain(positive_validator=True),))
        original = box.invoke('command.observations.validate', target=TARGET, inputs={'dataset': source()}, snapshot=snapshot)
        reference = original.accepted_use('dataset')
        journal = box.session.store
        claim = next(item for item in box.evidence.qualifications(reference).claims if item.kind == 'valid_observations')
        commit = journal._backend.commit_acceptance
        raced = []
        def invalidate_before_commit(**kwargs):
            if kwargs.get('command_id') == 'command.fixture.strict-consumer' and not raced:
                raced.append(True)
                assert kwargs['records'][0]['required_input_qualifications'][0][0] == reference
                negative_qualification(journal, claim, 'fail')
            return commit(**kwargs)
        monkeypatch.setattr(journal._backend, 'commit_acceptance', invalidate_before_commit)
        result = box.invoke('command.fixture.strict-consumer', inputs={'dataset': reference}, snapshot=snapshot)
        assert raced and CALLS == ['executed']
        assert result.outcome == 'failed', result.diagnostic_codes
        assert 'qualification.authority_required' in result.diagnostic_codes
        assert not any(result.accepted_uses.values())
        assert box.evidence.value(reference) == original.output('dataset')
        assert box.evidence.qualifications(reference).claims == (claim,)


def test_standard_scientific_calculation_refuses_revoked_actual_operands():
    with StrategyBox() as box:
        snapshot = box.overlay(domains=(scientific_domain(positive_validator=True),))
        original = box.invoke('command.observations.validate', target=TARGET, inputs={'dataset': source()}, snapshot=snapshot)
        reference = original.accepted_use('dataset')
        claim = next(item for item in box.evidence.qualifications(reference).claims if item.kind == 'valid_observations')
        negative_qualification(box.session.store, claim, 'fail')
        result = box.invoke('command.calculate.change', target=TARGET, inputs={'observations': reference}, snapshot=snapshot)
        assert result.outcome == 'failed', result.diagnostic_codes
        assert 'qualification.authority_required' in result.diagnostic_codes
        assert not any(result.accepted_uses.values())


def test_raw_value_encoding_can_inspect_revoked_historical_body():
    from stratbox.actions.plan import CanonicalValueRef
    with StrategyBox() as box:
        snapshot = box.overlay(domains=(scientific_domain(positive_validator=True),))
        original = box.invoke('command.observations.validate', target=TARGET, inputs={'dataset': source()}, snapshot=snapshot)
        reference = original.accepted_use('dataset')
        claim = next(item for item in box.evidence.qualifications(reference).claims if item.kind == 'valid_observations')
        negative_qualification(box.session.store, claim, 'fail')
        result = box.invoke('command.value.encode', inputs={'value': CanonicalValueRef(reference)}, snapshot=snapshot)
        assert result.outcome == 'succeeded', result.diagnostic_codes
        assert result.output('value')


def test_scientific_claim_commit_rechecks_inferred_operand_reliance(monkeypatch):
    with StrategyBox() as box:
        snapshot = box.overlay(domains=(scientific_domain(positive_validator=True),))
        original = box.invoke('command.observations.validate', target=TARGET, inputs={'dataset': source()}, snapshot=snapshot)
        reference = original.accepted_use('dataset')
        journal = box.session.store
        claim = next(item for item in box.evidence.qualifications(reference).claims if item.kind == 'valid_observations')
        commit = journal._backend.commit_acceptance
        raced = []
        def invalidate_before_commit(**kwargs):
            if kwargs.get('command_id') == 'command.calculate.change' and not raced:
                raced.append(True)
                obligation = kwargs['records'][0]['required_input_qualifications'][0]
                assert obligation[0] == reference and obligation[1].rule == claim.rule
                negative_qualification(journal, claim, 'fail')
            return commit(**kwargs)
        monkeypatch.setattr(journal._backend, 'commit_acceptance', invalidate_before_commit)
        result = box.invoke('command.calculate.change', target=TARGET, inputs={'observations': reference}, snapshot=snapshot)
        assert raced
        assert result.outcome == 'failed', result.diagnostic_codes
        assert 'qualification.authority_required' in result.diagnostic_codes
        assert not any(result.accepted_uses.values())


def test_strict_historical_science_does_not_require_latest_method_identity():
    with StrategyBox() as box:
        snapshot = box.overlay(strict_action(), domains=(scientific_domain(positive_validator=True),))
        original = box.invoke('command.observations.validate', target=TARGET, inputs={'dataset': source()}, snapshot=snapshot)
        reference = original.accepted_use('dataset')
        journal = box.session.store
        claim = next(item for item in box.evidence.qualifications(reference).claims if item.kind == 'valid_observations')
        key = BasisKey('semantic_rule', claim.rule.rule_id)
        changed_basis = BasisManifest((BasisUse('semantic_rule', key, 'new-rule', 'revised_rule', SCOPE),))
        journal.acceptance.commit_acceptance(commit_id='rule-update', run_id='fixture', records=({
            'accepted_value_id': 'rule-update', 'value_identity': 'rule-update', 'output_name': 'data',
            'producer_action_id': 'command.fixture.rule-update', 'producer_authority': 'validation',
            'basis_manifest': changed_basis, 'basis_complete': True, 'basis_cut': journal.evidence.knowledge_cut(),
            'change_receipts': ((key, SCOPE, 'review-rule'),),
        },))
        journal.lifecycle.observe_change(ChangeObservation('rule-update', 'semantic_rule_changed', key,
            SCOPE, claim.rule.identity, 'new-rule', AcceptedUseRef(journal.journal.stream_id, 'rule-update', 'rule-update'),
            datetime.now(timezone.utc), 'review-rule'))
        result = box.invoke('command.fixture.strict-consumer', inputs={'dataset': reference}, snapshot=snapshot)
        assert result.outcome == 'succeeded', result.diagnostic_codes
