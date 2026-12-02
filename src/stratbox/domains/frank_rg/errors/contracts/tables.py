"""Declared tables binding failures."""
from stratbox.shared.errors import ErrorRef

METHODS_TABLES_EXTRACT = (
    ErrorRef('codec.cyclic_value'),
    ErrorRef('codec.invalid_limits'),
    ErrorRef('codec.invalid_semantic_type'),
    ErrorRef('codec.invalid_type_schema'),
    ErrorRef('codec.ndarray_dtype_not_admitted'),
    ErrorRef('codec.structure_limit'),
    ErrorRef('dataframe.dtype_unsupported'),
    ErrorRef('dataframe.scalar_unsupported'),
    ErrorRef('dataframe.timezone_unsupported'),
    ErrorRef('frg.material_source_conflict'),
    ErrorRef('frg.one_physical_workbook_required'),
    ErrorRef('frg.physical_material_identity_conflict'),
    ErrorRef('frg.reviewed_layout_evidence_required'),
    ErrorRef('frg.table_anchor_mismatch'),
    ErrorRef('frg.table_geometry_unsupported'),
    ErrorRef('frg.table_rules_material_conflict'),
    ErrorRef('frg.table_rules_source_conflict'),
    ErrorRef('frg.workbook_evidence_required'),
    ErrorRef('identity.cyclic_value'),
    ErrorRef('identity.decimal_nan'),
    ErrorRef('identity.opaque_value'),
    ErrorRef('identity.structure_limit'),
)
