"""Public evidence and property failures shared by the two monthly sources."""
from stratbox.shared.errors import ErrorRef

METHODS_LEGAL_ENTITIES_ALIGN = METHODS_SME_ALIGN_OBSERVATIONS = tuple(
    ErrorRef('statistics.' + suffix) for suffix in (
        'unknown_source', 'invalid_selection', 'invalid_span', 'invalid_row',
        'invalid_quantity', 'coverage_conflict', 'native_basis_required',
        'unknown_rule', 'cycle', 'receipt_mismatch', 'invalid_reference',
    )
)
