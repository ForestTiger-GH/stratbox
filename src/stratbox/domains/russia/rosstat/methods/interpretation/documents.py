"""rosstat / methods / interpretation / documents."""
from __future__ import annotations
from stratbox.shared.errors import StratboxValueError
from stratbox.shared.data.assessment import Assessment
from stratbox.shared.data.physical import TableEvidenceSet
from stratbox.shared.data.datasets.models import SourceDataset
from stratbox.shared.data.codecs.identity import fingerprint
from stratbox.shared.data.source_context import SourceCoordinate, SourceUse
from stratbox.domains.russia.rosstat.common.tokens import numeric_token
from stratbox.domains.russia.rosstat.common.documents import DocumentRules
from stratbox.domains.russia.rosstat.common.documents import DocumentTable


def interpret(inputs, settings: DocumentRules, context):
    physical = inputs["tables"]
    if not isinstance(physical, TableEvidenceSet) or physical.material is None or physical.material.identity != settings.material_identity:
        raise StratboxValueError("rosstat.document_material_conflict")
    if physical.source_id != settings.source_id or not settings.review_evidence or not settings.cells:
        raise StratboxValueError("rosstat.document_semantics_required")
    if not physical.issue_id:
        raise StratboxValueError("rosstat.document_issue_required")
    tables = {table.id: table for table in physical.tables if isinstance(table, DocumentTable)}
    rows, keys, findings = [], set(), []
    for cell in settings.cells:
        context.checkpoint()
        if not all((cell.metric, cell.subject, cell.subject_namespace, cell.unit, cell.frequency, cell.perimeter)):
            raise StratboxValueError("rosstat.document_cell_semantics_required")
        if cell.table_id not in tables or min(cell.row, cell.column) < 1:
            raise StratboxValueError("rosstat.document_cell_missing")
        table = tables[cell.table_id]
        if cell.row > len(table.rows) or cell.column > len(table.rows[cell.row - 1]):
            raise StratboxValueError("rosstat.document_cell_outside_source")
        interval = isinstance(cell.period, tuple)
        if cell.measure_kind == "stock" and interval or cell.measure_kind == "flow" and not interval:
            raise StratboxValueError("rosstat.document_period_semantics_conflict")
        key = cell.metric, cell.subject_namespace, cell.subject, cell.period, cell.perimeter, cell.dimensions
        if key in keys:
            raise StratboxValueError("rosstat.document_duplicate_semantics")
        keys.add(key)
        raw = table.rows[cell.row - 1][cell.column - 1]
        value, status, notes = numeric_token(raw).qualified(cell.unit)
        if status == "unparsed":
            findings.append("unparsed:" + cell.table_id + ":" + str(cell.row) + ":" + str(cell.column))
        rows.append({"metric": cell.metric, "subject": cell.subject, "subject_namespace": cell.subject_namespace,
            "period": cell.period, "period_kind": "interval" if interval else "as_of", "frequency": cell.frequency,
            "unit": cell.unit, "scale": cell.scale, "measure_kind": cell.measure_kind, "perimeter": cell.perimeter,
            "dimensions": cell.dimensions, "value": value, "value_status": status, "raw_token": raw, "footnotes": notes,
            "evidence_ref": physical.material.identity.sha256 + "#" + cell.table_id + ":" + str(cell.row) + ":" + str(cell.column)})
    assessment = Assessment("partial" if findings else "complete", tuple(findings),
        qualifications=frozenset({"explicit_supplied_document_semantics", "selected_cells_only"}))
    result = SourceDataset(settings.source_id, tuple(rows), {"rules_basis": fingerprint(settings),
        "review_evidence": settings.review_evidence}, physical.issue_id, (*physical.material.lineage, physical.material.identity), assessment,
        source_uses=(SourceUse(SourceCoordinate(source_id=settings.source_id,
            family_id=settings.source_id, source_group_id="reviewed_document_cells", issue_id=physical.issue_id,
            asset_id=str(physical.material.metadata.get("asset_id", "main")), material_identity=physical.material.identity,
            layout_identity=fingerprint(settings.regions), semantic_identity=fingerprint(settings.cells)),
            "table_interpretation", "caller_reviewed_exact_original", "sha256:" + physical.material.identity.sha256),))
    return {"dataset": result, "assessment": assessment}
