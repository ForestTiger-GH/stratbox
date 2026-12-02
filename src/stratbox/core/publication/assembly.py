"""Independent product composition and exact logical artifact binding."""
from __future__ import annotations

from dataclasses import replace

from stratbox.shared.data.codecs.identity import fingerprint
from stratbox.shared.data.configuration import parameter
from stratbox.shared.data.expectations import evaluate_coverage
from stratbox.shared.data.processing.basis import BasisKey, BasisUse, BasisManifest
from stratbox.shared.data.qualifications import ScopeRef
from stratbox.shared.data.product_lifecycle import (
    ArtifactBinding, ProductCandidate, ProductManifest, ProductMemberBinding,
    ProductRequirements, RepresentationProfile,
)
from stratbox.shared.errors import StratboxValueError
from .authority import ProductReadBudget, accepted_input, representation_identity, verify_artifact


def product_basis(requirements, members, *, build_identity, supplied=None, member_scopes=None):
    """Capture selected exact occurrences and independently authored duties."""
    scope = ScopeRef('product', requirements.slot.identity)
    uses = [BasisUse('semantic_rule', BasisKey('semantic_rule', requirements.definition.product_id),
        requirements.definition.definition_identity, 'product_definition', scope),
        BasisUse('selection', BasisKey('selection', requirements.slot.identity),
            requirements.expectation.identity, 'product_composition', scope)]
    for member in members:
        role = next((rule.role for rule in requirements.member_rules if rule.key == member.key), member.key.identity)
        for content_scope in (member_scopes or {}).get(member.content, (requirements.scope.coverage_scope,)):
            uses.append(BasisUse('data', BasisKey('data', member.content.accepted_value_id),
                member.content.value_identity, role + ':content', content_scope,
                accepted_use=member.content))
        if member.representation is not None:
            uses.append(BasisUse('data', BasisKey('data', member.representation.accepted_value_id),
                member.representation.value_identity, role + ':representation', scope,
                accepted_use=member.representation))
        rule = next((rule for rule in requirements.member_rules if rule.key == member.key), None)
        if rule is not None and rule.representation_profile_id is not None:
            profile = next(profile for profile in requirements.profiles if profile.profile_id == rule.representation_profile_id)
            uses.append(BasisUse('rendering_profile', BasisKey('rendering_profile', profile.profile_id),
                profile.identity, role + ':profile', scope))
    if supplied is not None:
        if not isinstance(supplied, BasisManifest):
            raise StratboxValueError('product.manifest_invalid')
        # Additional scientific bases are accepted only if they are the actual
        # canonical bases of an exact selected member, checked by assembly.
        uses.extend(supplied.uses)
    return BasisManifest(tuple({use.identity: use for use in uses}.values()), build_identity)


def release_assemble(inputs, settings, parameters, context):
    requirements = inputs['requirements']
    if not isinstance(requirements, ProductRequirements):
        raise StratboxValueError('product.requirements_invalid')
    requirements = context.product_requirements(requirements)
    members = inputs['members']
    if (not isinstance(members, (tuple, list)) or len(members) > requirements.limits.max_members
            or any(not isinstance(member, ProductMemberBinding) for member in members)):
        raise StratboxValueError('product.member_invalid')
    members = tuple(members)
    budget = ProductReadBudget(context.provider('products'), requirements.limits.max_proof_bytes,
                               requirements.limits.max_scan)
    supplied = inputs.get('basis')
    admitted_basis, member_scopes = {}, {}
    for member in members:
        context.checkpoint()
        for reference in (member.content, member.representation):
            if reference is not None:
                requested = ('qualification_claims',) if reference == member.content else ()
                if supplied is not None:
                    requested = (*requested, 'basis_uses')
                record = budget.record(reference, proof_fields=requested)
                member_scopes[reference] = tuple(dict.fromkeys(
                    claim.scope for claim in record.get('qualification_claims', ())
                    if claim.subject.accepted_use == reference and claim.outcome in {'pass', 'conditional'})) or (
                    requirements.scope.coverage_scope,)
                admitted_basis.update((use.identity, use) for use in record.get('basis_uses', ()))
    if supplied is not None and (not isinstance(supplied, BasisManifest)
            or any(use.identity not in admitted_basis for use in supplied.uses)):
        raise StratboxValueError('product.manifest_invalid')
    closed = parameter(parameters, settings, 'observation_closed', True)
    coverage = evaluate_coverage(requirements.expectation, (member.key for member in members),
        phase='accepted', observation_closed=closed, max_members=requirements.limits.max_members)
    basis = product_basis(requirements, members, build_identity=context.build_identity,
                          supplied=supplied, member_scopes=member_scopes)
    manifest = ProductManifest(requirements.definition, requirements.scope, requirements, members, basis, coverage)
    for use in basis.uses:
        context.use(use)
    return {'candidate': ProductCandidate(manifest, closed), 'manifest': manifest, 'coverage': coverage}


def product_bind(inputs, settings, parameters, context):
    provider = context.provider('products')
    budget = ProductReadBudget(provider, parameter(parameters, settings, 'max_bytes', 64 * 1024**2),
                               parameter(parameters, settings, 'max_scan', 10000))
    content = accepted_input(context, 'content', inputs['content'], budget)
    representation = accepted_input(context, 'representation', inputs['representation'], budget)
    profile = inputs['profile']
    if not isinstance(profile, RepresentationProfile):
        raise StratboxValueError('product.artifact_binding_invalid')
    reference = inputs['reference']
    artifact = ArtifactBinding(representation, reference, reference.effect_id,
        profile.identity, representation_identity(inputs['representation']))
    receipt = context.lookup_effect(reference.effect_id)
    if receipt is not None:
        from stratbox.core.materials.references import same_physical_reference
        if same_physical_reference(receipt.value, reference):
            # Preserve the physical owner's original provenance. A caller's
            # metadata alias cannot rewrite that receipt during logical rebinding.
            artifact = replace(artifact, reference=receipt.value)
    verify_artifact(artifact, content=content, budget=budget, profile=profile, context=context, physical=True)
    scope = ScopeRef('product_member', inputs['key'].identity)
    for role, ref in (('content', content), ('representation', representation)):
        context.use(BasisUse('data', BasisKey('data', ref.accepted_value_id), ref.value_identity,
                            role, scope, accepted_use=ref))
    return {'member': ProductMemberBinding(inputs['key'], content, representation, artifact)}
