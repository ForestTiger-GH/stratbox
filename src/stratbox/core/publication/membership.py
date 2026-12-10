"""Qualify release members against exact retained evidence and logical lineage."""
from stratbox.shared.errors.failures import ExecutionFailure
from stratbox.shared.data.materials.carriers import ImmutableMaterialRef
from stratbox.core.materials.references import (
    provider_scope, read_identity, retained_logical_reference, same_physical_reference,
)


def verify_member(reference, context):
    if not isinstance(reference, ImmutableMaterialRef) or not reference.accepted_value_id or not reference.effect_id:
        raise ExecutionFailure("release.accepted_lineage_required")
    receipt = context.lookup_effect(reference.effect_id)
    if receipt is None or receipt.status != "confirmed" or not same_physical_reference(receipt.value, reference):
        raise ExecutionFailure("release.confirmed_retention_required")
    original = retained_logical_reference(receipt, context, max_bytes=64 * 1024**2)
    if (reference.lineage, reference.source_uses) != (original.lineage, original.source_uses):
        raise ExecutionFailure("release.logical_lineage_conflict")
    if reference.assessment != original.assessment:
        raise ExecutionFailure("release.assessment_conflict")
    store = context.provider("filestore")
    if not getattr(store, "immutable_content", False) or reference.provider_scope != provider_scope(store, reference.location):
        raise ExecutionFailure("release.immutable_provider_required")
    if read_identity(store, reference.location, reference.identity, checkpoint=context.checkpoint) != reference.identity:
        raise ExecutionFailure("release.member_identity_mismatch")
