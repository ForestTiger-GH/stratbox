"""frank rg / methods / tables / extraction."""
from __future__ import annotations
from stratbox.shared.errors import StratboxTypeError, StratboxValueError
from stratbox.shared.data.assessment import Assessment
from stratbox.shared.data.physical import TableEvidenceSet, WorkbookEvidence
from stratbox.shared.data.codecs.identity import fingerprint
from stratbox.domains.russia.frank_rg.common.layouts import TableRules
from stratbox.domains.russia.frank_rg.common.layouts import _rules


def _physical(value):
    if isinstance(value, TableEvidenceSet):
        if len(value.tables) != 1:
            raise StratboxValueError("frg.one_physical_workbook_required")
        value = value.tables[0]
    if not isinstance(value, WorkbookEvidence):
        raise StratboxTypeError("frg.workbook_evidence_required")
    return value


def _check_geometry(physical, rules):
    if physical.workbook.identity != physical.material.identity:
        raise StratboxValueError("frg.physical_material_identity_conflict")
    if physical.material.source_id not in {None, rules.source_id}:
        raise StratboxValueError("frg.material_source_conflict")
    if rules.original_identity is not None and rules.original_identity != physical.material.identity:
        raise StratboxValueError("frg.table_rules_material_conflict")
    if rules.sheet_shapes and tuple((s.name, s.rows, s.columns) for s in physical.workbook.sheets) != rules.sheet_shapes:
        raise StratboxValueError("frg.table_geometry_unsupported")
    cells = {(sheet.name, cell.row, cell.column): cell for sheet in physical.workbook.sheets for cell in sheet.cells}
    for anchor in rules.anchors:
        cell = cells.get((anchor.sheet, anchor.row, anchor.column))
        if cell is None or type(cell.value) is not type(anchor.value) or cell.value != anchor.value or cell.formula != anchor.formula:
            raise StratboxValueError("frg.table_anchor_mismatch")
    if rules.reviewed_originals and physical.material.identity not in rules.reviewed_originals:
        raise StratboxValueError("frg.table_rules_material_conflict")
    if rules.reviewed_originals and (not rules.anchors or not rules.sheet_shapes or not rules.review_evidence):
        raise StratboxValueError("frg.reviewed_layout_evidence_required")


def extract(inputs, settings: TableRules, context):
    rules = _rules(settings, context)
    physical = _physical(inputs["physical"])
    from stratbox.domains.russia.frank_rg.statistics import resolve
    rules = resolve(rules, physical, context)
    context.checkpoint()
    _check_geometry(physical, rules)
    assessment = physical.assessment if rules.cells else Assessment("unknown", ("reviewed_semantic_table_rules_required",))
    result = TableEvidenceSet((physical,), physical.material, rules.source_id,
        str(context.parameters.get("issue_id", physical.material.metadata.get("issue_id", ""))),
        assessment, {"rules_basis": fingerprint(rules)})
    return {"tables": result, "coverage": assessment}
