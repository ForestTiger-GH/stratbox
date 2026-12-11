"""Bounded retention, conditional named delivery and qualified reconciliation."""
from __future__ import annotations

from dataclasses import replace
from pathlib import Path

from stratbox.shared.errors.failures import ExecutionFailure
from stratbox.shared.errors.failures import error_code
from stratbox.core.storage.filestore import MutationRejected
from stratbox.core.execution.context import lookup_expected_effect
from stratbox.shared.data.materials.effects import NamedEffectIntent
from stratbox.shared.data.assessment import Assessment
from stratbox.shared.data.materials.carriers import ImmutableMaterialRef
from stratbox.shared.data.codecs.identity import fingerprint
from stratbox.shared.identity import ByteIdentity
from stratbox.core.materials.access import material_properties, physical_material
from stratbox.shared.data.configuration import parameter
from stratbox.core.materials.references import (
    compact_reference, named_copy_intent, provider_scope, same_physical_reference,
)
from stratbox.core.materials.transfers import (
    copy_source, copy_named, named_observation, require_named_copy, retained_observation, verified_ancestor,
)


def _unique(values):
    selected, seen = [], set()
    for value in values:
        identity = fingerprint(value)
        if identity not in seen:
            selected.append(value)
            seen.add(identity)
    return tuple(selected)

def _destination(value):
    if value is None or not str(value) or "\x00" in str(value):
        raise ExecutionFailure("storage.destination_required")
    return str(value)

def _settled(receipt):
    if receipt.status != "confirmed":
        raise ExecutionFailure('storage.outcome_unknown' if receipt.status == 'unknown' else 'storage.rejected',
            outcome="unknown" if receipt.status == "unknown" else "failed",cause_refs=receipt.diagnostic_refs)


def _retained_assessment(receipt, current, context):
    """Physical reuse cannot promote either occurrence's analytical limits.

    Keep an existing assessment verbatim, rather than unioning qualifications
    or combining membership sets that may describe different logical scopes.
    """
    if current is not None and not current.complete:
        return current
    previous = receipt.retention_basis
    if previous is None:
        assessment = receipt.value.assessment
        return assessment if assessment is None or not assessment.complete else current
    if previous.assessment_status is None:
        return None
    if previous.assessment_complete:
        return current
    return context.read_retention_basis(receipt.effect_id, max_bytes=previous.size)['assessment']


def artifact_commit(inputs, settings, parameters, context):
    value, store = inputs["material"], context.provider("filestore")
    material, properties = physical_material(value), material_properties(value)
    identity = material.identity
    destination = _destination(inputs.get("destination") or parameter(parameters, settings, "destination"))
    if not getattr(store, "immutable_content", False) or not callable(getattr(store, "stage_content", None)):
        raise ExecutionFailure("storage.streaming_immutable_provider_required")
    if identity.size > parameter(parameters, settings, "max_bytes", 64 * 1024**3):
        raise ExecutionFailure("storage.output_limit")
    path = str(Path(destination) / identity.sha256)
    scope = provider_scope(store, path)
    accepted = context.accepted_input("material")
    effect_id = fingerprint(("storage.write", scope, path, identity))
    repair_id = parameter(parameters, settings, 'repair_id', None)
    if repair_id is not None:
        if not isinstance(repair_id, str) or not repair_id or len(repair_id) > 1024:
            raise ExecutionFailure('storage.repair_identity_invalid')
        expected = ImmutableMaterialRef(path, identity, str(getattr(store, 'provider_id', 'filestore')),
            effect_id=effect_id, provider_scope=scope)
        previous = lookup_expected_effect(context, effect_id, resource=path, intent=expected)
        if (previous is None or previous.status != 'confirmed' or previous.kind != 'storage.write'
                or not isinstance(previous.intent, ImmutableMaterialRef)
                or previous.intent.identity != identity or previous.intent.location != path
                or previous.intent.provider_scope != scope):
            raise ExecutionFailure('storage.confirmed_repair_basis_required')
        # An availability repair is a new physical occurrence. The old receipt
        # stays a historical confirmation even if its former bytes disappeared.
        effect_id = fingerprint(('storage.repair', effect_id, repair_id))
    if getattr(context, "budget", None):
        context.budget.account_output(effect_id, identity)
    metadata = {**properties["metadata"], "media_type": getattr(material, "media_type", "application/octet-stream"),
        "charset": getattr(material, "charset", None), "source_id": properties["source_id"]}
    reference = ImmutableMaterialRef(path, identity, str(getattr(store, "provider_id", "filestore")),
        _unique((*properties["lineage"], *(accepted["basis"] if accepted else ()))),
        accepted_value_id=accepted["id"] if accepted else None, effect_id=effect_id, provider_scope=scope,
        source_uses=_unique((*properties["source_uses"], *(accepted["source_uses"] if accepted else ()))),
        metadata=metadata, assessment=getattr(value, "assessment", None) or getattr(material, "assessment", None))

    verified = False

    def write(expected):
        nonlocal verified
        with store.stage_content(destination) as stage:
            if not callable(getattr(stage, "location", None)) or stage.location(identity) != path:
                raise MutationRejected("Unqualified content address", code="storage.retained_location_conflict")
            try:
                copy_source(value, stage.stream, context, identity)
            except Exception as error:
                # Only private staging has changed here. The immutable commit
                # has not been attempted, so a copy failure is known rejection.
                raise MutationRejected("Input could not be copied and verified", code=error_code(error)) from error
            if stage.commit(identity, checkpoint=context.checkpoint) != path:
                raise ExecutionFailure("storage.retained_location_conflict")
        if retained_observation(store, expected, context) is None:
            raise ExecutionFailure("storage.identity_mismatch")
        verified = True
        return expected

    def reconcile(previous):
        nonlocal verified

        def replay():
            if not getattr(store, 'immutable_replay', False) or previous.retention_basis is None:
                return None
            context.read_retention_basis(effect_id, max_bytes=previous.retention_basis.size)
            try:
                return write(previous.intent)
            except MutationRejected:
                return None

        observed = retained_observation(store, previous.intent, context, if_missing=replay)
        verified = observed is not None
        return observed

    receipt = context.effect('storage.write', effect_id,
        lambda: write(context.lookup_effect(effect_id).intent), resource=path,
        intent=compact_reference(reference), retention_basis=reference, reconcile=reconcile)
    _settled(receipt)
    if not same_physical_reference(receipt.value, receipt.intent):
        raise ExecutionFailure("storage.retention_receipt_conflict")
    # The durable receipt keeps its original accepted provenance when a later
    # logical caller reuses the same physical storage obligation.
    if not verified and retained_observation(store, receipt.value, context) is None:
        raise ExecutionFailure("storage.retained_postcondition_changed")
    # One physical storage receipt may serve several source/issue occurrences.
    # Its physical seal and original assessment remain the confirmed witness;
    # the current logical use keeps its own acquisition and source coordinates.
    # Returning the old metadata would misattribute equal bytes from a new issue.
    logical_reference = replace(receipt.value, lineage=reference.lineage,
        source_uses=reference.source_uses, metadata=reference.metadata,
        assessment=_retained_assessment(receipt, reference.assessment, context))
    return {"reference": logical_reference, "receipt": receipt}

def artifact_materialize(inputs, settings, parameters, context):
    value, store = inputs["material"], context.provider("filestore")
    material = physical_material(value)
    destination = _destination(inputs.get("destination") or parameter(parameters, settings, "destination"))
    policy = parameter(parameters, settings, "policy", "create_only")
    expected = inputs.get("expected_destination", parameter(parameters, settings, "expected_destination", None))
    if policy not in {"create_only", "replace_if_matches"} or (policy == "replace_if_matches" and not isinstance(expected, ByteIdentity)):
        raise ExecutionFailure("storage.conditional_policy_required")
    if policy == "create_only" and expected is not None:
        raise ExecutionFailure("storage.create_only_precondition_conflict")
    if material.identity.size > parameter(parameters, settings, "max_bytes", 64 * 1024**3):
        raise ExecutionFailure("storage.output_limit")
    ancestor = inputs.get("retained_ancestor", material if isinstance(material, ImmutableMaterialRef) else None)
    if ancestor is not None:
        ancestor = verified_ancestor(ancestor, material.identity, context)
    intent = named_copy_intent(store, destination, material.identity, ancestor=ancestor, expected=expected, policy=policy)
    delivery_id = parameter(parameters, settings, "delivery_id", context.run_id)
    effect_id = fingerprint(("named.copy", intent, delivery_id))
    previous = lookup_expected_effect(context, effect_id, resource=destination, intent=intent)
    if previous is None or previous.status not in {'confirmed', 'unknown'}:
        require_named_copy(store, policy)
        if store.supports_read('validate_destination'):
            store.validate_named_destination(destination)
    if getattr(context, "budget", None):
        context.budget.account_output(effect_id, material.identity)
    verified = False

    def action():
        nonlocal verified
        observed = copy_named(value, intent, context,
            update_intent=lambda enriched: context.update_effect_intent(effect_id, enriched), effect_id=effect_id)
        verified = True
        return observed

    def reconcile(previous):
        nonlocal verified
        observed = named_observation(effect_id, previous.intent, context)
        verified = observed is not None
        return observed

    receipt = context.effect('storage.write', effect_id, action, resource=destination, intent=intent, reconcile=reconcile)
    _settled(receipt)
    if not verified and named_observation(effect_id, receipt.intent, context) is None:
        raise ExecutionFailure("storage.named_postcondition_changed")
    return {"receipt": receipt}

def artifact_reconcile(inputs, settings, parameters, context):
    submitted, provider = inputs["effect"], context.provider("filestore")
    effect_id = getattr(submitted, "effect_id", None)
    known = context.lookup_effect(effect_id) if effect_id else None
    if known is None or known.kind != "storage.write":
        raise ExecutionFailure("storage.effect_not_found")
    expected = known.intent

    def lookup(_):
        if isinstance(expected, ImmutableMaterialRef):
            return retained_observation(provider, expected, context)
        if isinstance(expected, NamedEffectIntent):
            return named_observation(effect_id, expected, context)
        return None

    observed = lookup(effect_id)
    if parameter(parameters, settings, 'retry_missing', False):
        raise ExecutionFailure('storage.explicit_repair_occurrence_required')
    if observed is not None:
        recovered = context.reconcile_effect(effect_id, lambda _: observed)
        complete = recovered.status == "confirmed"
    else:
        complete = False
    qualification = "exact_immutable_readback" if isinstance(expected, ImmutableMaterialRef) else "provider_qualified_named_postcondition"
    return {"assessment": Assessment("complete" if complete else "indeterminate",
        findings=() if complete else ("storage.postcondition_unresolved",),
        qualifications=frozenset({qualification}) if complete else frozenset())}
