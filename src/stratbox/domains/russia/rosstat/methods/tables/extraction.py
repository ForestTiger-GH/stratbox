"""rosstat / methods / tables / extraction."""
from __future__ import annotations
from stratbox.shared.errors import StratboxTypeError, StratboxValueError
from stratbox.shared.data.physical import TableEvidenceSet, WorkbookEvidence
from stratbox.domains.russia.rosstat.common.tables import TableRules


def decode_kep2(inputs, settings: TableRules, context):
    from stratbox.core.formats.spreadsheets.cells import WorkbookSheetSelector
    from stratbox.core.formats.spreadsheets.decoding import workbook_decode
    from stratbox.domains.russia.rosstat.methods.interpretation.kep2 import (
        contents_assignments, contents_sheet, indicator_selection,
    )

    def related_sheets(contents, inventory):
        required, aliases = indicator_selection(
            tuple(context.parameters.get('required_indicators', settings.required_indicators)))
        _, assignments = contents_assignments(contents, inventory, aliases)
        return tuple(assignments[key] for key in required if key in assignments)

    return workbook_decode(inputs, settings, context.parameters, context, sheet_selector=WorkbookSheetSelector(
        'rosstat.kep2.contents.v1', contents_sheet, related_sheets))


def extract(inputs, settings: TableRules, context):
    physical = inputs.get("physical", inputs.get("workbook"))
    if not isinstance(physical, WorkbookEvidence):
        raise StratboxTypeError("rosstat.workbook_evidence_required")
    if physical.workbook.identity != physical.material.identity:
        raise StratboxValueError("rosstat.physical_material_identity_conflict")
    source = physical.material.source_id
    if source not in {None, settings.source_id, settings.publication_id}:
        raise StratboxValueError("rosstat.source_context_conflict")
    context.checkpoint()
    issue = str(context.parameters.get("issue_id", physical.material.metadata.get("issue_id", "")))
    tables = TableEvidenceSet((physical,), physical.material, settings.source_id, issue,
        physical.assessment, {"publication_id": settings.publication_id, "table_kind": settings.kind})
    return {"tables": tables, "coverage": physical.assessment}
