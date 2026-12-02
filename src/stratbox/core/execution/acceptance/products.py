"""Bind product proofs to ordinary accepted occurrences in the single engine."""
from __future__ import annotations

from stratbox.shared.data.codecs.identity import fingerprint
from stratbox.shared.data.processing.basis import BasisKey, BasisManifest, BasisUse
from stratbox.shared.data.qualifications import QualificationClaim, QualificationSubject, RuleRef, ScopeRef
from stratbox.shared.data.product_lifecycle import (
    ProductAssessment, ProductCandidate, ProductEdition, ProductMemberBinding,
)
from stratbox.shared.errors import StratboxValueError

_PRODUCERS = {
    ProductCandidate: ('command.release.assemble', 'stratbox.core.commands.releases:release_assemble'),
    ProductAssessment: ('command.product.qualify', 'stratbox.core.commands.products:product_qualify'),
    ProductEdition: ('command.product.seal', 'stratbox.core.commands.products:product_seal'),
    ProductMemberBinding: ('command.product.bind', 'stratbox.core.commands.products:product_bind'),
}


def qualify_product_record(record, *, run, task, name, value, inputs, prepare_value, lease_id):
    """Specialize verified output meaning; a caller-built value has no claims."""
    command = task.spec.command
    if (command.id, command.method.locator)==(
            'command.release.assemble','stratbox.core.commands.releases:release_assemble'):
        # Every assembled output shares the explicitly consumed member basis.
        # The manifest and coverage projections require the same exact edges
        # even though only the candidate receives a composition claim.
        references=tuple(use.accepted_use for use in record['basis_manifest'].uses
            if use.kind=='data')
        record['dependency_uses']=tuple(dict.fromkeys((*record['dependency_uses'],*references)))
    expected = _PRODUCERS.get(type(value))
    if expected is None:
        return
    if (command.id, command.method.locator) != expected:
        # Other actions may retain diagnostic values. They cannot establish a
        # managed candidate, eligibility assessment, edition or binding.
        return
    manifest = (value.manifest if isinstance(value, (ProductCandidate, ProductEdition))
        else inputs['candidate'].manifest if isinstance(value, ProductAssessment) else None)
    if manifest is not None:
        from stratbox.actions.catalog.product_contracts import resolve_product_requirements
        resolve_product_requirements(run.catalog_snapshot, manifest.requirements)
        scope = ScopeRef('product', manifest.slot.identity)
        definition_identity = manifest.definition.definition_identity
        policy_identity = manifest.requirements.policy.identity
        bases = manifest.basis.uses
        references = tuple(reference for member in manifest.members
            for reference in (member.content, member.representation) if reference is not None)
    else:
        scope = ScopeRef('product_member', value.key.identity)
        definition_identity = value.key.scope
        policy_identity = value.artifact.profile_identity if value.artifact is not None else 'content-only'
        references = tuple(ref for ref in (value.content, value.representation) if ref is not None)
        bases = tuple(BasisUse('data', BasisKey('data', ref.accepted_value_id), ref.value_identity,
            role, scope, accepted_use=ref) for role, ref in zip(('content', 'representation'), references))
    if isinstance(value, ProductEdition):
        references = (*references, value.candidate, value.assessment)
    elif isinstance(value, ProductAssessment):
        references = (*references, value.candidate)
    record['dependency_uses'] = tuple(dict.fromkeys((*record['dependency_uses'], *references)))
    previous = record['basis_manifest']
    combined = tuple({use.identity: use for use in (*previous.uses, *bases)}.values())
    record['basis_manifest'] = BasisManifest(combined, run.plan.build_identity)
    record['basis_complete'] = record.get('basis_cut') is not None
    if isinstance(value, ProductCandidate):
        coverage = value.coverage
        policy = value.manifest.requirements.policy
        allowed_partial = (coverage.status == 'partial' and policy.allow_known_partial
            and not coverage.counts.unexpected and not coverage.counts.unsatisfied_groups
            and not any(rule.hard_required and rule.key in value.manifest.requirements.expectation.required
                and rule.key not in {member.key for member in value.manifest.members}
                for rule in value.manifest.requirements.member_rules))
        outcome = ('pass' if coverage.status == 'complete' or allowed_partial
            else 'unknown' if value.coverage.status == 'unknown'
            else 'conflicted' if value.coverage.status == 'conflicted' else 'fail')
        kinds = ('product_composition',)
        assumptions = ()
    elif isinstance(value, (ProductAssessment, ProductEdition)):
        assessment = value if isinstance(value, ProductAssessment) else value.qualification
        outcome, assumptions = assessment.outcome, assessment.permitted_assumptions
        kinds = (('product_content_suitability', 'product_publication_eligibility')
            if isinstance(value, ProductAssessment) else ('product_publication_eligibility',))
    else:
        outcome, assumptions = 'pass', ()
        kinds = ('product_member_binding', 'product_representation_binding')
    claims = list(record.get('qualification_claims', ()))
    for kind in kinds:
        if kind not in command.qualification_producers:
            raise StratboxValueError('qualification.producer_not_competent')
        rule = RuleRef(command.id + '.' + kind,
            fingerprint((kind, definition_identity, policy_identity, command.method.locator)))
        proof = prepare_value({'subject_identity': record['value_identity'], 'output_name': name,
            'producer': command.method.locator, 'rule': rule, 'scope': scope,
            'basis': record['basis_manifest'], 'input_uses': record['dependency_uses'],
            'definition_identity': definition_identity, 'policy_identity': policy_identity,
            'outcome': outcome, 'assumptions': assumptions}, lease_id=lease_id)
        if proof is None:
            raise StratboxValueError('product.retention_required')
        claims.append(QualificationClaim(kind,
            QualificationSubject(record['value_identity'], pending_member=name), scope, rule,
            record['basis_manifest'].identity, outcome, proof, assumptions))
    record['qualification_claims'] = tuple(claims)
