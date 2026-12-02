"""Authored diagnostic vocabulary for exact product lifecycle boundaries."""
from stratbox.shared.errors.contracts import ContextField, ErrorCategory, ErrorDefinition, ErrorRef

_OWNER = 'stratbox.shared.data.product_lifecycle'

_PUBLICATION_CONTEXT = {
    'edition_stream_id': ContextField('reference', max_length=512),
    'edition_accepted_value_id': ContextField('reference', max_length=512),
    'edition_value_identity': ContextField('reference', max_length=512),
    'transition_identity': ContextField('reference', max_length=64),
    'transition_id': ContextField('reference', max_length=512),
    'slot_identity': ContextField('reference', max_length=64),
}

_INPUT = (
    ('contract_invalid', 'Invalid product contract', 'A product declaration violates a typed finite contract.'),
    ('scope_invalid', 'Invalid product scope', 'The requested product scope has missing, duplicated or incompatible semantic axes.'),
    ('definition_mismatch', 'Product definition mismatch', 'The supplied definition or requirements do not match the selected immutable catalog snapshot.'),
    ('requirements_invalid', 'Invalid product requirements', 'Independent membership, member rules, profiles or product policy disagree.'),
    ('member_invalid', 'Invalid product member', 'An exact member binding has incompatible accepted occurrences, scope or representation.'),
    ('artifact_binding_invalid', 'Invalid artifact binding', 'The exact logical representation does not match the declared retained bytes and physical receipt.'),
    ('manifest_invalid', 'Invalid product manifest', 'An immutable manifest is inconsistent with its definition, requirements, member bindings or coverage.'),
    ('candidate_invalid', 'Invalid product candidate', 'A product candidate does not bind a consistent manifest and observation boundary.'),
    ('assessment_invalid', 'Invalid product assessment', 'The product assessment contains inconsistent exact subject, outcome, scope or proof.'),
    ('edition_invalid', 'Invalid product edition', 'The immutable edition does not bind its exact candidate, qualification and manifest.'),
    ('token_invalid', 'Invalid publication token', 'A publication token has an invalid stream, logical slot, generation or transition reference.'),
    ('transition_invalid', 'Invalid publication transition', 'The exact transition payload conflicts with the operation or expected slot state.'),
    ('receipt_invalid', 'Invalid publication receipt', 'A receipt conflicts with the exact canonical transition and resulting generation.'),
    ('query_invalid', 'Invalid product query', 'A product query or page exceeds its bound or carries inconsistent exact references.'),
    ('delivery_invalid', 'Invalid product delivery', 'The finite delivery contract, exact edition, expected members or outcomes are inconsistent.'),
    ('availability_invalid', 'Invalid availability observation', 'The availability claim disagrees with the expected and observed physical identities.'),
    ('definition_contract_required', 'Product contract required', 'Each catalog product must declare its own finite typed product contract.'),
)
_SEMANTIC = (
    ('member_unqualified', 'Product member unqualified', 'The exact member occurrence lacks required competent qualification for its declared role.'),
    ('definition_unavailable', 'Product definition unavailable', 'The exact product definition cannot be resolved in the admitted immutable catalog snapshot.'),
    ('candidate_unqualified', 'Product candidate unqualified', 'The product candidate does not meet the declared composition and scientific eligibility requirements.'),
    ('edition_unqualified', 'Product edition unqualified', 'The exact accepted edition has insufficient or invalid qualification for the requested purpose.'),
    ('edition_missing', 'Product edition missing', 'The requested exact accepted edition is absent or no longer retained in this stream.'),
    ('qualification_required', 'Product qualification required', 'The canonical product gate requires competent exact qualification evidence.'),
    ('publication_conflict', 'Publication state conflict', 'The expected complete publication token differs from the canonical slot state.'),
    ('transition_conflict', 'Transition identity conflict', 'An existing transition identifier is bound to a different complete intent payload.'),
    ('publication_rejected', 'Publication rejected', 'The canonical product policy or exact precondition rejects the requested transition.'),
    ('publication_unknown', 'Publication outcome unknown', 'Available evidence cannot establish whether the exact canonical transition committed.'),
    ('delivery_conflict', 'Delivery state conflict', 'An existing delivery identity or destination state conflicts with the requested exact intent.'),
    ('delivery_unknown', 'Delivery outcome unknown', 'The exact physical delivery outcome remains unresolved and requires reconciliation.'),
    ('delivery_rejected', 'Delivery rejected', 'The requested exact delivery fails its publication, qualification or destination preconditions.'),
    ('retention_required', 'Retained product evidence required', 'A required exact product dependency or immutable representation is unavailable for reliance.'),
    ('already_withdrawn', 'Edition already withdrawn', 'A different transition has already withdrawn the requested exact edition.'),
)

DEFINITIONS = (
    *(ErrorDefinition('product.' + code, ErrorCategory.INPUT, title, description, _OWNER)
      for code, title, description in _INPUT),
    *(ErrorDefinition('product.' + code, ErrorCategory.SEMANTIC, title, description, _OWNER,
        context_schema=_PUBLICATION_CONTEXT if code in {'publication_rejected', 'publication_unknown'} else {})
      for code, title, description in _SEMANTIC),
    ErrorDefinition('product.capacity_exceeded', ErrorCategory.RESOURCE, 'Product capacity exceeded',
        'The exact canonical product mutation exceeds an admitted row, byte, proof or scan capacity.', _OWNER),
    ErrorDefinition('product.integrity_invalid', ErrorCategory.INTERNAL, 'Product integrity invalid',
        'Canonical product indexes, immutable evidence or transition history violate an integrity invariant.', _OWNER),
)

PRODUCT_LIFECYCLE_ERRORS = tuple(ErrorRef(definition.code) for definition in DEFINITIONS)
