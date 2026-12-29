"""Declared tables binding failures."""
from stratbox.shared.errors import ErrorRef

METHODS_TABLES_EXTRACT = (
    ErrorRef('codec.cyclic_value'),
    ErrorRef('codec.invalid_limits'),
    ErrorRef('codec.structure_limit'),
    ErrorRef('rosstat.physical_material_identity_conflict'),
    ErrorRef('rosstat.source_context_conflict'),
    ErrorRef('rosstat.workbook_evidence_required'),
)
