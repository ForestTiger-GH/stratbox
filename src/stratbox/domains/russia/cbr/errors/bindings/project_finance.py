"""Direct project finance method failure references."""
from stratbox.shared.errors import ErrorRef

METHODS_ESCROW_ALIGNMENT = (
    ErrorRef('cbr.issue_input_conflict'),
    ErrorRef('statistics.native_basis_required'),
    ErrorRef('statistics.invalid_quantity'),
)

METHODS_ESCROW_COVERAGE_OBSERVE = (
    ErrorRef('qualification.authority_required'),
    ErrorRef('expectation.scope_mismatch'),
    ErrorRef('expectation.invalid_coordinate'),
    ErrorRef('cbr.dataset_source_mismatch'),
    ErrorRef('cbr.issue_input_conflict'),
    ErrorRef('cbr.observation_duplicate'),
)

METHODS_ESCROW_DOCUMENT_DECODE = (
    ErrorRef('cbr.escrow_table_unresolved'),
    ErrorRef('material.materialization_limit'),
    ErrorRef('material.identity_mismatch'),
    ErrorRef('material.reader_context_required'),
    ErrorRef('material.readable_carrier_required'),
    ErrorRef('material.wrapper_cycle'),
    ErrorRef('material.wrapper_depth_limit'),
    ErrorRef('material.wrapper_limit_invalid'),
    ErrorRef('material.acquisition_evidence_required'),
    ErrorRef('material.byte_identity_required'),
    ErrorRef('material.bytes_required'),
    ErrorRef('material.decoded_identity_mismatch'),
    ErrorRef('source.claim_required'),
    ErrorRef('source.context_conflict'),
    ErrorRef('source.typed_uses_required'),
)

METHODS_TABLES_PROJECT_FINANCE_EXTRACTION_EXTRACT = (
    ErrorRef('cbr.escrow_source_invalid'),
    ErrorRef('cbr.issue_input_conflict'),
    ErrorRef('cbr.escrow_physical_evidence_required'),
    ErrorRef('cbr.escrow_source_mismatch'),
    ErrorRef('cbr.escrow_table_ambiguous'),
    ErrorRef('cbr.escrow_table_unresolved'),
    ErrorRef('cbr.workbook.decoded_identity_mismatch'),
    ErrorRef('cbr.workbook.interpretation_extent_limit'),
    ErrorRef('codec.cyclic_value'),
    ErrorRef('codec.invalid_limits'),
    ErrorRef('codec.structure_limit'),
    ErrorRef('workbook.cells.boolean_evidence_mismatch'),
    ErrorRef('workbook.cells.coordinate_invalid'),
    ErrorRef('workbook.cells.formula_invalid'),
    ErrorRef('workbook.cells.invalid_cell'),
    ErrorRef('workbook.cells.merge_invalid'),
    ErrorRef('workbook.cells.numeric_evidence_mismatch'),
    ErrorRef('workbook.cells.sheet_invalid'),
    ErrorRef('workbook.cells.string_index_invalid'),
    ErrorRef('workbook.cells.text_evidence_mismatch'),
)

METHODS_INTERPRETATION_PROJECT_FINANCE_INTERPRET = (
    ErrorRef('cbr.escrow_no_observations'),
    ErrorRef('cbr.escrow_source_invalid'),
    ErrorRef('cbr.escrow_table_evidence_required'),
    ErrorRef('cbr.issue_input_conflict'),
    ErrorRef('cbr.issue_input_unqualified'),
    ErrorRef('codec.cyclic_value'),
    ErrorRef('codec.invalid_limits'),
    ErrorRef('codec.invalid_semantic_type'),
    ErrorRef('codec.invalid_type_schema'),
    ErrorRef('codec.ndarray_dtype_not_admitted'),
    ErrorRef('codec.structure_limit'),
    ErrorRef('dataframe.dtype_unsupported'),
    ErrorRef('dataframe.scalar_unsupported'),
    ErrorRef('dataframe.timezone_unsupported'),
    ErrorRef('identity.cyclic_value'),
    ErrorRef('identity.decimal_nan'),
    ErrorRef('identity.opaque_value'),
    ErrorRef('identity.structure_limit'),
    ErrorRef('source.coordinate_identity_missing'),
    ErrorRef('source.coordinate_invalid'),
    ErrorRef('source.typed_uses_required'),
    ErrorRef('source.use_invalid'),
)
