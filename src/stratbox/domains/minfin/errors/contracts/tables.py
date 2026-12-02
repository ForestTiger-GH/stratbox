"""Declared tables binding failures."""
from stratbox.shared.errors import ErrorRef

METHODS_BUDGET_EXTRACT = (
    ErrorRef('codec.cyclic_value'),
    ErrorRef('codec.invalid_limits'),
    ErrorRef('codec.structure_limit'),
    ErrorRef('minfin.period.frequency_invalid'),
    ErrorRef('minfin.period.invalid_header'),
    ErrorRef('minfin.period.unrecognized_header'),
    ErrorRef('minfin.period.year_out_of_range'),
    ErrorRef('minfin.table.geometry_unsupported'),
    ErrorRef('minfin.table.periods_ambiguous'),
    ErrorRef('minfin.table.single_reviewed_sheet_required'),
    ErrorRef('minfin.table.source_mismatch'),
    ErrorRef('minfin.table.workbook_evidence_required'),
)

METHODS_DOCUMENTS_EXTRACT = (
    ErrorRef('codec.cyclic_value'),
    ErrorRef('codec.invalid_limits'),
    ErrorRef('codec.structure_limit'),
    ErrorRef('minfin.document.evidence_required'),
    ErrorRef('minfin.document.reviewed_geometry_required'),
    ErrorRef('minfin.document.source_mismatch'),
    ErrorRef('minfin.document.table_geometry_required'),
)
