"""Shared declared failure vocabulary for canonical publication transitions."""
from stratbox.shared.errors import ErrorRef

PUBLICATION_ERRORS = tuple(ErrorRef(code) for code in (
    'product.transition_invalid', 'product.token_invalid', 'product.edition_invalid', 'product.edition_missing',
    'product.edition_unqualified', 'product.publication_conflict', 'product.transition_conflict',
    'product.publication_rejected', 'product.publication_unknown', 'product.capacity_exceeded',
    'product.integrity_invalid', 'product.retention_required', 'product.query_invalid',
    'product.qualification_required', 'product.already_withdrawn', 'product.requirements_invalid',
    'product.definition_mismatch', 'product.artifact_binding_invalid', 'product.member_unqualified',
    'evidence.accepted_use_invalid', 'evidence.query_invalid', 'evidence.payload_unavailable',
    'evidence.object_limit', 'evidence.scan_limit', 'evidence.commit_conflict', 'effect.evidence_binding_conflict',
))
