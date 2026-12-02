"""Bounded deliberate product projections without destinations or scientific bodies."""
from __future__ import annotations

from collections.abc import Mapping

from stratbox.sdk.machine_evidence import _pack, _reference
from stratbox.shared.data.codecs.identity import fingerprint
from stratbox.shared.data.product_lifecycle import (
    AvailabilityObservation, DeliveryIntent, ProductAssessment, ProductCandidate,
    ProductContract, ProductDeliveryPage, ProductDeliveryReceipt, ProductDeliveryRecord,
    ProductEdition, ProductEditionPage, ProductEditionRecord, ProductHistoryPage,
    ProductImpactPage, ProductManifest, ProductPublicationIntent, ProductPublicationReceipt, ProductRequirements,
    ProductUseAssessment, PublicationToken,
)
from stratbox.shared.errors import StratboxTypeError
from stratbox.shared.data.state_evidence import ObjectRef


def _cut(value):
    return None if value is None else {'stream_id': value.stream_id, 'sequence': value.sequence,
            'generation': value.generation, 'retained_floor': value.retained_floor}


def _slot(value):
    return {'identity': value.identity, 'product_id': value.product_id,
            'slot_policy': value.slot_policy, 'logical_period_key': value.logical_period_key,
            'variant_id': value.variant_id, 'axis_names': [name for name, _ in value.slot_axes]}


def _key(value):
    return {'identity': value.identity, 'kind': value.kind, 'scope': value.scope,
            'coordinate': dict(value.coordinate)}


def _coverage(value):
    counts = value.counts
    return {'status': value.status, 'phase': value.phase, 'expectation_identity': value.expectation_identity,
            'observation_identity': value.observation_identity, 'observation_closed': value.observation_closed,
            'required': counts.required, 'observed': counts.observed, 'satisfied': counts.satisfied,
            'missing': counts.missing, 'not_observed': counts.not_observed, 'unexpected': counts.unexpected,
            'conflicted': counts.conflicted, 'unsatisfied_groups': counts.unsatisfied_groups}


def _token(value):
    return {'stream_id': value.stream_id, 'slot': _slot(value.slot), 'generation': value.generation,
            'current': _reference(value.current), 'last_transition_id': value.last_transition_id,
            'status': 'current' if value.current is not None else 'withdrawn' if value.generation else 'unpublished'}


def _edition(value):
    return {'accepted_use': _reference(value.accepted_use), 'slot': _slot(value.slot),
            'definition_identity': value.definition_identity, 'manifest_identity': value.manifest_identity,
            'sequence': value.sequence, 'retired': value.retired}


def _publication(value):
    return {'transition_id': value.transition_id, 'transition_identity': value.transition_identity,
            'operation': value.operation, 'previous': _token(value.previous), 'current': _token(value.current),
            'edition': _reference(value.edition), 'sequence': value.sequence,
            'confirmation': value.confirmation}


def _member(value):
    artifact = value.artifact
    return {'key': _key(value.key), 'content': _reference(value.content),
            'representation': _reference(value.representation), 'proof_count': len(value.proof_refs),
            'artifact': None if artifact is None else {
                'binding_identity': artifact.identity, 'byte_identity': _reference(artifact.byte_identity),
                'profile_identity': artifact.profile_identity, 'retention_effect_id': artifact.retention_effect_id,
                'proof_ref': _reference(artifact.proof_ref)}}


def _outcome(value):
    return {'key': _key(value.key), 'status': value.status, 'effect_id': value.effect_id,
            'receipt_ref': _reference(value.receipt_ref), 'reason': value.reason}


def _availability(value):
    return {'target': _reference(value.target), 'expected_identity': _reference(value.expected_identity),
            'checked_at': value.checked_at.isoformat(), 'status': value.status,
            'observed_identity': _reference(value.observed_identity),
            'evidence_ref': _reference(value.evidence_ref)}


def _delivery(value):
    receipt = value.receipt
    return {'delivery_id': value.delivery_intent.delivery_id, 'delivery_identity': value.delivery_intent.identity,
            'edition': _reference(value.delivery_intent.edition), 'purpose': value.delivery_intent.purpose,
            'destination_identity': fingerprint((value.delivery_intent.provider_scope, value.delivery_intent.destination_key)),
            'member_count': len(value.delivery_intent.members), 'created_sequence': value.created_sequence,
            'outcome_sequence': value.outcome_sequence,
            'outcome': receipt.outcome if receipt is not None else 'pending',
            'verification': receipt.verification if receipt is not None else 'unverified',
            'confirmed_count': sum(member.status == 'confirmed' for member in receipt.members) if receipt else 0,
            'unknown_count': sum(member.status == 'unknown' for member in receipt.members) if receipt else 0}


def product_view(value, *, offset=0, limit=100, max_bytes=65536):
    """Keep source completeness separate from finite display truncation."""
    metadata = {'source_complete': bool(getattr(value, 'complete', True)),
                'complete': bool(getattr(value, 'complete', True))}
    groups = ()
    if hasattr(value, 'knowledge_cut'):
        metadata['knowledge_cut'] = _cut(value.knowledge_cut)
    if isinstance(value, ProductContract):
        metadata.update(product_id=value.product_id, definition_identity=value.identity,
            version=value.version, slot_policy=value.slot_policy, closed=value.closed,
            required_roles=list(value.required_roles), optional_roles=list(value.optional_roles),
            allowed_axes=list(value.allowed_axes), required_axes=list(value.required_axes),
            policy_identity=value.policy.identity, alternative_count=len(value.alternatives),
            limits={'members': value.limits.max_members, 'scan': value.limits.max_scan,
                    'proof_bytes': value.limits.max_proof_bytes, 'bytes': value.limits.max_bytes})
        groups = (('members', value.member_rules, len(value.member_rules), lambda rule: {
            'key': _key(rule.key), 'role': rule.role, 'allowed_types': list(rule.allowed_types),
            'producer_ids': list(rule.producer_ids), 'target_ids': list(rule.target_ids),
            'qualification_count': len(rule.qualifications), 'completeness': rule.completeness,
            'profile_id': rule.representation_profile_id, 'hard_required': rule.hard_required}),
            ('profiles', value.profiles, len(value.profiles), lambda profile: {
                'profile_id': profile.profile_id, 'identity': profile.identity, 'format': profile.format,
                'media_type': profile.media_type, 'intended_use': profile.intended_use}),
            ('limitations', value.limitations, len(value.limitations), lambda item: item))
    elif isinstance(value, ProductRequirements):
        metadata.update(product_id=value.definition.product_id, definition_identity=value.definition.definition_identity,
            catalog_identity=value.definition.catalog_snapshot_identity, slot=_slot(value.scope.slot),
            expectation_identity=value.expectation.identity, closed=value.expectation.closed,
            required_count=len(value.expectation.required), optional_count=len(value.expectation.optional),
            alternative_count=len(value.expectation.alternatives), policy_identity=value.policy.identity)
        keys = (*value.expectation.required, *value.expectation.optional,
                *(key for group in value.expectation.alternatives for key in group.members))
        groups = (('expected_members', keys, len(keys), _key),)
    elif isinstance(value, PublicationToken):
        metadata.update(_token(value))
    elif isinstance(value, ProductPublicationReceipt):
        metadata.update(_publication(value))
    elif isinstance(value, Mapping) and set(value) == {'intent', 'receipt', 'proof_ref'}:
        intent, receipt, proof = value['intent'], value['receipt'], value['proof_ref']
        if (not isinstance(intent, ProductPublicationIntent) or not isinstance(receipt, ProductPublicationReceipt)
                or not isinstance(proof, ObjectRef) or proof.kind != 'product.transition'
                or receipt.transition_identity != intent.identity):
            raise StratboxTypeError('machine.unsupported_projection', context={'subject': 'product_transition_detail'})
        metadata.update(_publication(receipt), reason=intent.reason,
            predecessor=_reference(intent.predecessor), evaluated_at=intent.evaluated_at.isoformat(),
            proof_ref=_reference(proof), detail_kind='canonical_transition')
    elif isinstance(value, ProductEditionRecord):
        metadata.update(_edition(value))
    elif isinstance(value, (ProductEditionPage, ProductHistoryPage, ProductDeliveryPage)):
        metadata.update(query_cursor=value.cursor, scanned=value.scanned, bytes_used=value.bytes_used)
        convert = _edition if isinstance(value, ProductEditionPage) else _publication if isinstance(value, ProductHistoryPage) else _delivery
        groups = (('records', value.records, len(value.records), convert),)
    elif isinstance(value, (ProductManifest, ProductCandidate, ProductEdition)):
        manifest = value if isinstance(value, ProductManifest) else value.manifest
        metadata.update(slot=_slot(manifest.slot), manifest_identity=manifest.identity,
            definition_identity=manifest.definition.definition_identity, coverage=_coverage(manifest.coverage),
            basis_identity=manifest.basis.identity, basis_count=len(manifest.basis.uses))
        if isinstance(value, ProductEdition):
            metadata.update(candidate=_reference(value.candidate), assessment=_reference(value.assessment),
                qualification=value.qualification.outcome, created_at=value.created_at.isoformat())
        groups = (('members', manifest.members, len(manifest.members), _member),)
    elif isinstance(value, ProductAssessment):
        metadata.update(candidate=_reference(value.candidate), outcome=value.outcome,
            eligible=value.eligible, coverage=_coverage(value.coverage), policy_identity=value.policy_identity,
            claim_count=len(value.claims), assumption_count=len(value.permitted_assumptions))
        groups = (('findings', value.findings, len(value.findings), lambda item: {
            'identity': fingerprint(item), 'dimension': item.dimension,
            'outcome': item.outcome, 'code': item.code}),)
    elif isinstance(value, ProductUseAssessment):
        metadata.update(edition=_reference(value.edition), purpose=value.purpose, policy=value.policy,
            publication_status=value.publication_status, qualification_status=value.qualification_status,
            currentness_status=value.currentness.status, currentness_complete=value.currentness.complete,
            usable=value.usable, publication=_token(value.publication) if value.publication else None)
        groups = (('availability', value.availability, len(value.availability), _availability),
                  ('reasons', value.reasons, len(value.reasons), lambda reason: reason))
    elif isinstance(value, ProductImpactPage):
        metadata.update(knowledge_cut=_cut(value.impact.knowledge_cut), query_cursor=value.cursor,
            impact_complete=value.impact.complete, scanned=value.impact.scanned)
        groups = (('editions', value.editions, len(value.editions), _edition),)
    elif isinstance(value, ProductDeliveryRecord):
        metadata.update(_delivery(value))
    elif isinstance(value, ProductDeliveryReceipt):
        metadata.update(delivery_id=value.delivery_id, delivery_identity=value.delivery_identity,
            edition=_reference(value.edition), outcome=value.outcome, verification=value.verification,
            marker_effect_id=value.marker_effect_id, provider_scope_identity=fingerprint(value.provider_scope))
        groups = (('members', value.members, len(value.members), _outcome),)
    elif isinstance(value, DeliveryIntent):
        metadata.update(delivery_id=value.delivery_id, delivery_identity=value.identity,
            edition=_reference(value.edition), purpose=value.purpose, policy=value.policy,
            expectation_identity=value.expectation.identity,
            destination_identity=fingerprint((value.provider_scope, value.destination_key)),
            has_marker=value.marker_destination is not None)
        groups = (('members', value.members, len(value.members), lambda member: {
            'key': _key(member.key), 'artifact_identity': member.artifact.identity,
            'destination_identity': fingerprint((member.destination_provider_scope, member.destination)),
            'expected_identity': _reference(member.expected_identity)}),)
    elif isinstance(value, AvailabilityObservation):
        metadata.update(_availability(value))
    else:
        raise StratboxTypeError('machine.unsupported_projection', context={'subject': type(value).__name__})
    return _pack('stratbox.product/1', metadata, groups, offset=offset, limit=limit, max_bytes=max_bytes)
