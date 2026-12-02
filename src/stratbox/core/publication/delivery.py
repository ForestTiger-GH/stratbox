"""Finite exact-edition delivery over the existing conditional file writer.

The canonical intent precedes all physical effects. The aggregate derives its
truth from exact durable effect receipts, including a confirmed prefix when a
later write, marker or acknowledgement fails. Reconciliation never starts a
new physical write.
"""
from __future__ import annotations

from dataclasses import replace
from datetime import datetime, timezone

from stratbox.core.effects.contracts import EffectEvidence
from stratbox.core.materials.references import compact_reference, provider_scope
from stratbox.core.materials.transfers import copy_named, named_observation
from stratbox.core.processing.products import publication_status
from stratbox.core.publication.qualification import validate_product_edition
from stratbox.core.runtime.products import delivery_binding
from stratbox.shared.data.codecs.canonical import canonical_tree
from stratbox.shared.data.codecs.identity import fingerprint
from stratbox.shared.data.expectations import evaluate_coverage
from stratbox.shared.data.materials.carriers import Material
from stratbox.shared.data.materials.effects import NamedEffectIntent, NamedMaterialReceipt
from stratbox.shared.data.product_lifecycle import (
    DeliveryIntent, DeliveryMember, DeliveryMemberOutcome, ProductDeliveryReceipt,
)
from stratbox.shared.errors import StratboxError
from stratbox.shared.errors.failures import ExecutionFailure
from stratbox.shared.identity import canonical_manifest_bytes


def marker_material(intent, edition):
    """Deterministic requested manifest; optional paths are explicitly optional."""
    return Material(canonical_manifest_bytes(canonical_tree({
        'schema': 'stratbox.product-delivery-marker/1',
        'edition': intent.edition, 'manifest_identity': edition.manifest_identity,
        'delivery_id': intent.delivery_id, 'delivery_identity': intent.identity,
        'expectation': intent.expectation,
        'requested_members': tuple({'key': member.key, 'destination': member.destination,
            'identity': member.artifact.byte_identity,
            'representation': member.artifact.representation} for member in intent.members),
        'guarantee': 'required_member_postconditions_verified',
    })), media_type='application/json')


def _member_id(intent, member):
    return fingerprint(('product.delivery.member', intent.identity, member.key.identity))


def _member_intent(intent, member):
    reference = member.artifact.reference
    return NamedEffectIntent('copy', member.destination_provider_scope, member.destination,
        member.artifact.byte_identity, source=reference.location,
        expected_source=member.artifact.byte_identity,
        expected_destination=member.expected_identity, policy=intent.policy,
        retained_ancestor=compact_reference(reference), source_provider_scope=reference.provider_scope)


def _physical_matches(receipt, intent, member):
    expected = _member_intent(intent, member)
    actual = receipt.intent
    return (receipt.kind == 'storage.write' and receipt.effect_id == _member_id(intent, member)
        and receipt.resource == member.destination and isinstance(actual, NamedEffectIntent)
        and replace(actual, expected_destination_revision=None) == expected)


def _outcome(intent, member, context):
    receipt = context.lookup_effect(_member_id(intent, member))
    if receipt is None:
        return DeliveryMemberOutcome(member.key, 'not_attempted')
    if not _physical_matches(receipt, intent, member):
        raise ExecutionFailure('product.delivery_conflict')
    if receipt.status == 'confirmed':
        value = receipt.value
        if (not isinstance(value, NamedMaterialReceipt) or value.status != 'confirmed'
                or value.guarantee != ('verified_postcondition' if intent.policy == 'create_only'
                    else 'compare_and_replace_under_directory_guard')
                or value.provider_scope != member.destination_provider_scope or value.destination != member.destination
                or value.identity != member.artifact.byte_identity):
            raise ExecutionFailure('product.delivery_invalid')
    status = receipt.status if receipt.status in {'confirmed', 'rejected'} else 'unknown'
    return DeliveryMemberOutcome(member.key, status, receipt.effect_id,
        reason=receipt.finding if status != 'confirmed' else None)


def _registered(intent, provider):
    if not isinstance(intent, DeliveryIntent):
        raise ExecutionFailure('product.delivery_invalid')
    original = provider.resolve_product_delivery(intent)
    if original is None:
        raise ExecutionFailure('product.delivery_invalid')
    return original


def _edition_gate(intent, provider, context):
    """Revalidate purpose and reliance immediately before each new write."""
    edition = provider.product_edition(intent.edition, max_bytes=intent.max_bytes)
    context.product_requirements(edition.manifest.requirements)
    cut = provider.knowledge_cut()
    status, token, complete = publication_status(provider, intent.edition, edition.slot, cut,
        max_scan=edition.manifest.requirements.limits.max_scan,
        max_bytes=edition.manifest.requirements.limits.max_proof_bytes)
    if not complete:
        raise ExecutionFailure('product.delivery_unknown', outcome='unknown')
    if intent.purpose == 'current' and (token != intent.expected or token.current != intent.edition):
        raise ExecutionFailure('product.publication_conflict')
    if intent.purpose != 'historical' and status == 'withdrawn':
        raise ExecutionFailure('product.delivery_rejected')
    if intent.purpose == 'correction' and token.current != intent.edition:
        raise ExecutionFailure('product.publication_conflict')
    validate_product_edition(provider, edition, cut=cut,
        policy='pinned' if intent.purpose == 'historical' else None)
    members = {member.key: member for member in edition.manifest.members}
    if any(member.key not in members or members[member.key].artifact != member.artifact
           for member in intent.members):
        raise ExecutionFailure('product.delivery_invalid')
    if intent.prior_delivery_id is not None:
        prior = provider.product_delivery(intent.prior_delivery_id)
        if (prior is None or prior.delivery_intent.edition == intent.edition
                or provider.product_edition_record(prior.delivery_intent.edition).slot != edition.slot):
            raise ExecutionFailure('product.delivery_invalid')
    return edition


def _destinations(intent, store, edition):
    if not callable(getattr(store, 'stage_write', None)):
        raise ExecutionFailure('storage.conditional_staging_required')
    validate = getattr(store, 'validate_named_destination', None)
    if not callable(validate):
        raise ExecutionFailure('storage.conditional_provider_required')
    checked = getattr(store, 'checked_file_path', None)
    if not callable(checked):
        raise ExecutionFailure('storage.conditional_provider_required')
    if provider_scope(store, intent.destination_key) != intent.provider_scope:
        raise ExecutionFailure('product.delivery_conflict')
    paths = [(member.destination, member.destination_provider_scope) for member in intent.members]
    if intent.marker_destination is not None:
        paths.append((intent.marker_destination, intent.marker_provider_scope))
    for path, scope in paths:
        validate(path)
        if provider_scope(store, path) != scope:
            raise ExecutionFailure('product.delivery_conflict')
    import os
    from pathlib import PurePath
    namespace = PurePath(os.path.normcase(str(checked(intent.destination_key))))
    normalized = [PurePath(os.path.normcase(str(checked(path)))) for path, _ in paths]
    if (len(set(normalized)) != len(paths)
            or any(path == namespace or not path.is_relative_to(namespace) for path in normalized)
            or any(left in right.parents for left in normalized for right in normalized if left != right)):
        raise ExecutionFailure('product.delivery_invalid')
    if intent.policy == 'replace_if_matches' and (
            not callable(getattr(store, 'inspect_file', None))
            or not callable(getattr(store, 'guard_directory', None))):
        raise ExecutionFailure('storage.conditional_provider_required')
    total = sum(member.artifact.byte_identity.size for member in intent.members)
    if intent.marker_destination is not None:
        total += marker_material(intent, edition).identity.size
    if total > intent.max_bytes:
        raise ExecutionFailure('storage.output_limit')


def _canonical_effect(intent, provider, context, receipt=None):
    phase = 'register' if receipt is None else 'record'
    scope = provider.storage_scope()
    binding = delivery_binding(scope, intent, phase, receipt)
    parts = ('product.delivery.' + phase, scope, intent.identity)
    if receipt is not None:
        parts = (*parts, receipt.identity)
    effect_id = fingerprint(parts)

    def resolve(previous):
        if previous.effect_id != effect_id or previous.intent != binding:
            raise ExecutionFailure('effect.evidence_binding_conflict')
        result = provider.resolve_product_delivery(intent, receipt)
        if result is None:
            return None
        return EffectEvidence(effect_id, 'product.delivery', scope, fingerprint(binding),
            'confirmed', 'canonical_product_delivery', fingerprint(result),
            datetime.now(timezone.utc), result)

    def apply():
        occurrence = dict(run_id=context.run_id, scope_id=context.task_id, action_id=context.action_id)
        return (provider.register_product_delivery(intent, **occurrence) if receipt is None
            else provider.record_product_delivery(intent, receipt, **occurrence))

    result = context.effect('product.delivery', effect_id, apply, reconcile=resolve,
        resource=intent.delivery_id, intent=binding)
    if result.status != 'confirmed':
        raise ExecutionFailure('product.delivery_unknown' if result.status != 'rejected'
            else 'product.delivery_rejected', outcome='unknown' if result.status != 'rejected' else 'failed')
    return result.value


def delivery_prepare(inputs, settings, parameters, context):
    intent, provider, store = inputs['intent'], context.provider('products'), context.provider('filestore')
    if not isinstance(intent, DeliveryIntent):
        raise ExecutionFailure('product.delivery_invalid')
    previous = provider.resolve_product_delivery(intent)
    if previous is None:
        edition = _edition_gate(intent, provider, context)
        _destinations(intent, store, edition)
    _canonical_effect(intent, provider, context)
    return {'intent': intent, 'members': intent.members}


def _physical_copy(value, named, effect_id, context):
    if getattr(context, 'budget', None):
        context.budget.account_output(effect_id, named.identity)
    def copy():
        receipt = copy_named(value, named, context,
            update_intent=lambda enriched: context.update_effect_intent(effect_id, enriched),
            effect_id=effect_id)
        return (replace(receipt, guarantee='verified_postcondition')
            if named.policy == 'create_only' else receipt)
    return context.effect('storage.write', effect_id, copy,
        resource=named.destination, intent=named)


def _reconcile_physical(effect_id, context):
    def observe(identity):
        previous = context.lookup_effect(identity)
        if previous is None or previous.effect_id != effect_id:
            raise ExecutionFailure('effect.evidence_binding_conflict')
        value = named_observation(effect_id, previous.intent, context)
        return (replace(value, guarantee='verified_postcondition')
            if value is not None and previous.intent.policy == 'create_only' else value)
    return context.reconcile_effect(effect_id, observe)


def delivery_apply(inputs, settings, parameters, context):
    intent, member, provider = inputs['intent'], inputs['member'], context.provider('products')
    _registered(intent, provider)
    if not isinstance(member, DeliveryMember) or member not in intent.members:
        raise ExecutionFailure('product.delivery_invalid')
    effect_id = _member_id(intent, member)
    known = context.lookup_effect(effect_id)
    if known is not None:
        _outcome(intent, member, context)
        if known.status not in {'confirmed', 'rejected'}:
            _reconcile_physical(effect_id, context)
        return {'outcome': _outcome(intent, member, context)}
    edition = _edition_gate(intent, provider, context)
    _destinations(intent, context.provider('filestore'), edition)
    _physical_copy(member.artifact.reference, _member_intent(intent, member), effect_id, context)
    return {'outcome': _outcome(intent, member, context)}


def delivery_reconcile(inputs, settings, parameters, context):
    intent, member = inputs['intent'], inputs['member']
    _registered(intent, context.provider('products'))
    if not isinstance(member, DeliveryMember) or member not in intent.members:
        raise ExecutionFailure('product.delivery_invalid')
    effect_id = _member_id(intent, member)
    known = context.lookup_effect(effect_id)
    if known is not None:
        _outcome(intent, member, context)
        if known.status not in {'confirmed', 'rejected'}:
            _reconcile_physical(effect_id, context)
    return {'outcome': _outcome(intent, member, context)}


def _marker(intent, provider, context):
    effect_id = fingerprint(('product.delivery.marker', intent.identity))
    known = context.lookup_effect(effect_id)
    if known is not None:
        if known.kind != 'storage.write' or known.resource != intent.marker_destination:
            raise ExecutionFailure('product.delivery_conflict')
        if known.status not in {'confirmed', 'rejected'}:
            return _reconcile_physical(effect_id, context)
        return known
    edition = _edition_gate(intent, provider, context)
    _destinations(intent, context.provider('filestore'), edition)
    material = marker_material(intent, edition)
    named = NamedEffectIntent('copy', intent.marker_provider_scope, intent.marker_destination,
        material.identity, expected_source=material.identity, policy='create_only')
    return _physical_copy(material, named, effect_id, context)


def delivery_aggregate(inputs, settings, parameters, context):
    intent, provider = inputs['intent'], context.provider('products')
    _registered(intent, provider)
    previous = provider.product_delivery(intent.delivery_id)
    if previous.receipt is not None and previous.receipt.outcome in {'confirmed', 'rejected'}:
        recorded = _canonical_effect(intent, provider, context, previous.receipt)
        return {'delivery': recorded.receipt}
    actual = tuple(_outcome(intent, member, context) for member in intent.members)
    indexed = {member.key: member for member in actual}
    submitted = set()
    for outcome in inputs['outcomes']:
        if (not isinstance(outcome, DeliveryMemberOutcome) or outcome.key in submitted
                or outcome.key not in indexed):
            raise ExecutionFailure('product.delivery_invalid')
        submitted.add(outcome.key)
        observed = indexed[outcome.key]
        if outcome.status == 'confirmed' and outcome != observed:
            raise ExecutionFailure('product.delivery_invalid')
        if outcome.effect_id is not None and outcome.effect_id != observed.effect_id:
            raise ExecutionFailure('product.delivery_invalid')
    coverage = evaluate_coverage(intent.expectation,
        (member.key for member in actual if member.status == 'confirmed'),
        phase='delivered', observation_closed=True)
    marker = None
    marker_unknown = False
    if coverage.status == 'complete' and intent.marker_destination is not None:
        try:
            marker = _marker(intent, provider, context)
        except StratboxError as error:
            if error.code not in {'product.publication_conflict', 'product.delivery_rejected',
                    'product.edition_unqualified', 'product.delivery_unknown',
                    'product.retention_required', 'storage.output_limit'}:
                raise
            marker_unknown = error.code == 'product.delivery_unknown'
    unknown = marker_unknown or any(member.status == 'unknown' for member in actual)
    if marker is not None and marker.status not in {'confirmed', 'rejected'}:
        unknown = True
    complete = coverage.status == 'complete' and (
        intent.marker_destination is None or marker is not None and marker.status == 'confirmed')
    outcome = ('confirmed' if complete else 'unknown' if unknown
        else 'partial' if any(member.status == 'confirmed' for member in actual)
        or any(member.status == 'not_attempted' for member in actual) else 'rejected')
    receipt = ProductDeliveryReceipt(intent.identity, intent.delivery_id, intent.edition,
        actual, outcome, intent.provider_scope,
        marker_effect_id=marker.effect_id if marker is not None else None)
    recorded = _canonical_effect(intent, provider, context, receipt)
    return {'delivery': recorded.receipt}
