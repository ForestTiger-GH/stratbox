"""rosstat / methods / tables / extraction."""
from __future__ import annotations
from stratbox.shared.errors import StratboxTypeError, StratboxValueError
from stratbox.shared.data.physical import TableEvidenceSet, WorkbookEvidence
from stratbox.domains.rosstat.common.tables import TableRules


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
