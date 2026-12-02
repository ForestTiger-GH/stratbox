"""An admitted native evaluation preserves explicit assumptions end to end."""
from dataclasses import replace
from datetime import datetime, timezone

import pytest

from stratbox.actions.model import CalculationSpec, CommandSpec, MethodRef
from stratbox.core.storage.filestore import LocalFileStore
from stratbox.sdk import StrategyBox
from stratbox.shared.data.assessment import Assessment
from stratbox.shared.data.codecs.identity import fingerprint
from stratbox.shared.data.datasets.models import DerivedDataset
from stratbox.shared.data.expectations import MemberKey
from stratbox.shared.data.product_lifecycle import (
    ProductContract, ProductMemberRule, ProductPublicationPolicy, ProductScope, RepresentationProfile,
)
from stratbox.shared.data.qualifications import (
    QualificationAssessment, QualificationFinding, RuleDefinition, RuleRef, ScopeRef,
)
from tests.integration.standard_routes.test_lifecycle_science import (
    TARGET as INPUT_TARGET, scientific_domain, source,
)


TARGET = 'fixture.lifecycle.conditional_projection'
SCOPE = ScopeRef('source', TARGET)
ASSUMPTION = 'fixture.constant_projection_factor'
METHOD = __name__ + ':conditional_projection'


def conditional_projection(inputs, settings, context):
    """Compute a finite scenario; applicability depends on an explicit premise.

    The separate fixture validator checks the actual input schema and numbers.
    This method proves multiplication by two for the selected rows, while a
    constant future projection factor remains an authored scenario assumption.
    """
    dataset = inputs['dataset']
    assert dataset.source_id == INPUT_TARGET and len(dataset.rows) == 2
    rows = tuple({**row, 'metric': 'scenario_balance', 'value': row['value'] * 2}
        for row in dataset.rows)
    outcome = settings['outcome']
    assumptions = (settings['assumption'],) if outcome == 'conditional' else ()
    evaluation = QualificationAssessment(METHOD, SCOPE, (fingerprint(dataset),), outcome,
        (QualificationFinding('projection_factor', outcome, 'fixture.projection_assumption'),), assumptions)
    context.qualify('dataset', evaluation, proof={'factor': 2,
        'input_values': tuple(row['value'] for row in dataset.rows),
        'output_values': tuple(row['value'] for row in rows)})
    return {'dataset': DerivedDataset(TARGET, rows, assessment=Assessment('unknown'),
        semantics={'assumptions': assumptions, 'scenario': 'finite_selected_projection'})}


def conditional_domain(outcome, assumption):
    domain = scientific_domain(positive_validator=True)
    rule = RuleDefinition(RuleRef(TARGET + '.derive', 'finite-scenario-v1'),
        'scientific_derivation', SCOPE, (METHOD,), ('value.canonical', 'value.manifest'))
    calculation = CalculationSpec(TARGET, {'command.calculate.formula': CommandSpec(MethodRef(METHOD),
        {'outcome': outcome, 'assumption': assumption}, semantic_rules=(rule.ref,))})
    return replace(domain, calculations={**domain.calculations, TARGET: calculation},
        rules={**domain.rules, rule.ref.rule_id: rule})


@pytest.mark.parametrize('evaluation,assumption,allow_conditional,requested,expected', (
    ('conditional', ASSUMPTION, True, (ASSUMPTION,), 'conditional'),
    ('conditional', ASSUMPTION, False, (), 'fail'),
    ('conditional', ASSUMPTION, True, (), 'fail'),
    ('conditional', 'fixture.unapproved_factor', True, (ASSUMPTION,), 'fail'),
    ('unknown', ASSUMPTION, True, (ASSUMPTION,), 'fail'),
), ids=('permitted', 'policy-denied', 'request-not-permitted', 'unapproved-assumption', 'unknown-evaluation'))
def test_conditional_product_needs_competent_exact_proof_and_both_policy_and_request_permission(
        tmp_path, evaluation, assumption, allow_conditional, requested, expected):
    with StrategyBox(providers={'filestore': LocalFileStore(tmp_path)}) as box:
        snapshot = box.overlay(domains=(conditional_domain(evaluation, assumption),))
        with box.invoke('command.observations.validate', target=INPUT_TARGET,
                inputs={'dataset': source()}, snapshot=snapshot) as validated:
            assert validated.outcome == 'succeeded', validated.diagnostics
            original = validated.accepted_use('dataset')
        with box.invoke('command.calculate.formula', target=TARGET,
                inputs={'dataset': box.evidence.bind(original)}, snapshot=snapshot) as derived:
            assert derived.outcome == 'succeeded', derived.diagnostics
            content = derived.accepted_use('dataset')
        claim, = box.evidence.qualifications(content).claims
        assert claim.kind == 'scientific_derivation' and claim.outcome == evaluation
        assert claim.subject.accepted_use == content
        proof = box.evidence.proof(claim.proof_ref)
        assert proof['evaluation'].operand_identities == (original.value_identity,)
        assert proof['input_uses'] == (original,)

        product_id = 'adhoc:conditional.scenario'
        profile = RepresentationProfile('fixture.scenario.csv', 'csv', 'text/csv',
            'stratbox.core.commands.products:product_render')
        rule = ProductMemberRule(MemberKey('product_content', product_id, (('role', 'scenario'),)),
            'scenario', ('data.derived_dataset',), producer_ids=(METHOD,), target_ids=(TARGET,),
            representation_profile_id=profile.profile_id,
            required_qualification_kinds=('scientific_derivation',))
        policy = ProductPublicationPolicy(allow_conditional=allow_conditional,
            permitted_assumptions=(ASSUMPTION,) if allow_conditional else (),
            require_current=False, required_profiles=(profile.profile_id,))
        contract = ProductContract(product_id, '1', 'fixed_scope', (rule,), (profile,),
            policy, required_roles=('scenario',))
        scope = ProductScope(product_id, 'fixed_scope', (), 'selected-scenario', SCOPE,
            knowledge_policy='pinned', evaluated_at=datetime.now(timezone.utc))
        requirements = contract.requirements(scope, snapshot.identity)
        with box.invoke('operation.product.member', inputs={
                'dataset': box.evidence.bind(content), 'key': requirements.member_rules[0].key,
                'profile': profile, 'destination': 'scenario'}, snapshot=snapshot) as formed:
            assert formed.outcome == 'succeeded', formed.diagnostics
            member = formed.output('member')
        with box.invoke('command.release.assemble', inputs={
                'requirements': requirements, 'members': (member,)}, snapshot=snapshot) as assembled:
            assert assembled.outcome == 'succeeded', assembled.diagnostics
            candidate = assembled.accepted_use('candidate')
        with box.invoke('command.product.qualify', inputs={
                'candidate': box.evidence.bind(candidate)},
                parameters={'permitted_assumptions': requested}, snapshot=snapshot) as assessed:
            assert assessed.outcome == 'succeeded', assessed.diagnostics
            assessment, assessment_ref = assessed.output('assessment'), assessed.accepted_use('assessment')
        assert assessment.outcome == expected, assessment.findings
        assert assessment.permitted_assumptions == ((ASSUMPTION,) if expected == 'conditional' else ())
        with box.invoke('command.product.seal', inputs={
                'candidate': box.evidence.bind(candidate),
                'assessment': box.evidence.bind(assessment_ref)}, snapshot=snapshot) as sealed:
            if expected == 'conditional':
                assert sealed.outcome == 'succeeded', sealed.diagnostics
                assert sealed.output('edition').qualification == assessment
                eligibility, = box.evidence.qualifications(sealed.accepted_use('edition')).claims
                assert eligibility.outcome == 'conditional' and eligibility.assumptions == (ASSUMPTION,)
            else:
                assert sealed.outcome == 'failed' and not box.products.editions().records
        assert box.products.current(scope.slot).current is None
