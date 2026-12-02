"""Declared errors for exact-edition delivery and physical member outcomes."""
from stratbox.shared.errors import ErrorRef
from stratbox.actions.commands.artifact.materialize import DEFINITION as MATERIALIZE

DELIVERY_ERRORS = tuple(dict.fromkeys((*tuple(ErrorRef(code) for code in (
    'product.delivery_invalid', 'product.delivery_conflict', 'product.delivery_unknown',
    'product.delivery_rejected', 'product.edition_invalid', 'product.edition_missing', 'product.edition_unqualified',
    'product.member_invalid', 'product.artifact_binding_invalid', 'product.retention_required',
    'product.capacity_exceeded', 'product.query_invalid', 'product.availability_invalid',
    'product.publication_conflict', 'evidence.accepted_use_invalid', 'evidence.object_limit', 'evidence.scan_limit',
    'evidence.payload_unavailable', 'evidence.query_invalid', 'storage.confirmed_retention_required',
    'storage.identity_mismatch', 'storage.destination_conflict', 'storage.read_limit',
    'storage.streaming_read_required', 'storage.immutable_provider_required',
    'effect.evidence_binding_conflict',
    'product.qualification_required', 'product.already_withdrawn', 'product.definition_mismatch',
    'product.requirements_invalid', 'product.member_unqualified',
)), *MATERIALIZE.direct_errors)))
