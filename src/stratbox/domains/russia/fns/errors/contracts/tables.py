"""Declared tables binding failures."""
from stratbox.shared.errors import ErrorRef

METHODS_LEGAL_ENTITIES_SELECT_TABLES = (
    ErrorRef('statistics.invalid_selection'),
    ErrorRef('codec.cyclic_value'),
    ErrorRef('codec.invalid_limits'),
    ErrorRef('codec.structure_limit'),
    ErrorRef('fns.1yur.member_duplicate'),
    ErrorRef('fns.1yur.source_mismatch'),
    ErrorRef('fns.1yur.workbook_evidence_required'),
    ErrorRef('fns.source.multiple_part_i_workbooks'),
    ErrorRef('fns.source.part_i_workbook_unresolved'),
    ErrorRef('fns.source.source_only_part_ii_present'),
)

METHODS_SME_SELECT_RECORDS = (
    ErrorRef('statistics.invalid_selection'),
    ErrorRef('codec.cyclic_value'),
    ErrorRef('codec.invalid_limits'),
    ErrorRef('codec.structure_limit'),
    ErrorRef('fns.sme.json_evidence_required'),
    ErrorRef('fns.sme.record_not_object'),
    ErrorRef('fns.sme.records_invalid'),
    ErrorRef('fns.sme.source_mismatch'),
)
