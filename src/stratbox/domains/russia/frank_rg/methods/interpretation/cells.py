"""frank rg / methods / interpretation / cells."""
from __future__ import annotations
from stratbox.shared.errors import StratboxTypeError, StratboxValueError
from decimal import Decimal, InvalidOperation
import re
from urllib.parse import quote
from stratbox.shared.data.assessment import Assessment
from stratbox.shared.data.datasets.models import SourceDataset
from stratbox.shared.data.codecs.identity import fingerprint
from stratbox.shared.data.source_context import SourceCoordinate, SourceUse
from stratbox.domains.russia.frank_rg.common.layouts import CellRule
from stratbox.domains.russia.frank_rg.common.layouts import TableRules
from stratbox.domains.russia.frank_rg.methods.tables.extraction import _check_geometry
from stratbox.domains.russia.frank_rg.methods.tables.extraction import _physical
from stratbox.domains.russia.frank_rg.common.layouts import _rules


def _value(cell, rule):
    if cell is None or cell.value is None:
        if cell is not None and cell.formula is not None:
            raise StratboxValueError("frg.formula_cache_required")
        return None, "blank", None
    raw = cell.raw_token if cell.raw_token is not None else str(cell.value)
    value = cell.value
    if isinstance(value, str):
        if value in dict(rule.missing_tokens):
            return None, dict(rule.missing_tokens)[value], value
        token = value.replace("\u00a0", "").replace("\u202f", "").strip()
        if rule.decimal_separator == ",":
            if "." in token:
                raise StratboxValueError("frg.numeric_value_invalid")
            token = token.replace(",", ".")
        if not re.fullmatch(r"[+-]?(?:\d+(?:\.\d*)?|\.\d+)(?:[Ee][+-]?\d+)?", token):
            raise StratboxValueError("frg.numeric_value_invalid")
        try:
            value = Decimal(token)
        except InvalidOperation:
            raise StratboxValueError("frg.numeric_value_invalid") from None
    if type(value) not in {int, Decimal} or isinstance(value, Decimal) and not value.is_finite():
        raise StratboxValueError("frg.numeric_value_invalid")
    return Decimal(value), "reported", raw


def interpret(inputs, settings: TableRules, context):
    rules = _rules(settings, context)
    tables = inputs["tables"]
    physical = _physical(tables)
    from stratbox.domains.russia.frank_rg.statistics import resolve
    discovered = not rules.cells and 'table_rules' not in context.parameters
    rules = resolve(rules, physical, context)
    if discovered and tables.metadata.get('rules_basis') != fingerprint(rules):
        raise StratboxValueError("frg.table_rules_material_conflict")
    _check_geometry(physical, rules)
    if not rules.cells or (rules.original_identity is None and not rules.reviewed_originals):
        raise StratboxValueError("frg.reviewed_table_rules_required")
    issue = tables.issue_id or str(context.parameters.get("issue_id", ""))
    if not issue:
        raise StratboxValueError("frg.publication_issue_required")
    sheets = {sheet.name: sheet for sheet in physical.workbook.sheets}
    lookup = {(sheet.name, cell.row, cell.column): cell for sheet in physical.workbook.sheets for cell in sheet.cells}
    positions, keys, rows = set(), set(), []
    for rule in rules.cells:
        context.checkpoint()
        if not isinstance(rule, CellRule):
            raise StratboxTypeError("frg.cell_rule_required")
        position = rule.sheet, rule.row, rule.column
        if position in positions or rule.sheet not in sheets or rule.row > sheets[rule.sheet].rows or rule.column > sheets[rule.sheet].columns:
            raise StratboxValueError("frg.cell_coordinate_unavailable")
        positions.add(position)
        key = rule.metric, rule.subject_namespace, rule.subject, rule.period, rule.frequency, rule.perimeter, tuple(sorted(rule.dimensions))
        if key in keys:
            raise StratboxValueError("frg.duplicate_semantic_key")
        keys.add(key)
        value, status, raw = _value(lookup.get(position), rule)
        interval = isinstance(rule.period, tuple)
        rows.append({"metric": rule.metric, "subject": rule.subject, "subject_namespace": rule.subject_namespace,
            "period": rule.period, "period_kind": "interval" if interval else "as_of",
            "period_start": rule.period[0] if interval else rule.period, "period_end": rule.period[1] if interval else rule.period,
            "frequency": rule.frequency, "unit": rule.unit, "scale": rule.scale, "measure_kind": rule.measure_kind,
            "perimeter": rule.perimeter, "dimensions": rule.dimensions, "value": value, "value_status": status,
            "raw_token": raw, "source_id": rules.source_id, "issue_id": issue,
            "source_sheet": rule.sheet, "source_row": rule.row, "source_column": rule.column,
            "evidence_ref": f"sha256:{physical.material.identity.sha256}#sheet={quote(rule.sheet, safe='')}&row={rule.row}&column={rule.column}"})
    qualification = ("self_describing_matrix" if discovered else "reviewed_layout"
                     if rules.reviewed_originals else "caller_supplied_exact_material_rules")
    if discovered and not any(row["value_status"] == "reported" for row in rows):
        raise StratboxValueError("frg.numeric_value_invalid")
    if not discovered and tables.metadata.get("rules_basis") not in (None, fingerprint(rules)):
        raise StratboxValueError("frg.table_rules_material_conflict")
    assessment = Assessment("complete", qualifications=frozenset({"explicit_coordinate_semantics",
        qualification}))
    dataset = SourceDataset(rules.source_id, tuple(rows),
        {"rules_basis": fingerprint(rules), "review_evidence": rules.review_evidence,
         "grain": ("metric", "subject_namespace", "subject", "period", "frequency", "perimeter", "dimensions")},
        issue, (*physical.material.lineage, physical.material.identity), assessment,
        source_uses=(SourceUse(SourceCoordinate(source_id=rules.source_id,
            family_id="frank_rg.delivered_reports", source_group_id="captioned_matrix" if discovered else "reviewed_cells", issue_id=issue,
            asset_id=str(physical.material.metadata.get("asset_id", "main")),
            material_identity=physical.material.identity,
            layout_identity=fingerprint((rules.sheet_shapes, rules.anchors, tuple((cell.sheet, cell.row, cell.column) for cell in rules.cells))),
            semantic_identity=fingerprint(rules.cells)),
            "table_interpretation", qualification,
            "sha256:" + physical.material.identity.sha256),))
    return {"dataset": dataset, "assessment": assessment}
