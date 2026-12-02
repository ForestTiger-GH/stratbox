"""minfin / methods / interpretation / budget."""
from stratbox.shared.errors import StratboxValueError
from calendar import monthrange
from datetime import date, datetime
from decimal import Decimal
import re
from stratbox.shared.data.assessment import Assessment
from stratbox.shared.data.codecs.identity import fingerprint
from stratbox.shared.data.datasets.models import SourceDataset
from stratbox.shared.data.physical import TableEvidenceSet
from stratbox.domains.minfin.common.numbers import numeric_value
from stratbox.domains.minfin.common.evidence import interpreted_use
from stratbox.domains.minfin.common.evidence import issue_id
from dataclasses import replace
from stratbox.domains.minfin.common.cells import _scalar
from stratbox.domains.minfin.common.cells import _text


def period_details(period_id, frequency, basis, original_header=""):
    year = int(period_id[:4])
    if frequency == "annual":
        month, first = 12, 1
    elif frequency == "quarterly":
        month = int(period_id[-1]) * 3
        first = month - 2
    else:
        month = int(period_id[-2:])
        first = month
    end = date(year, month, monthrange(year, month)[1])
    if basis == "stock":
        raw = re.sub(r"\s*\*+\s*$", "", original_header).strip()
        for pattern in ("%d.%m.%Y", "%Y-%m-%d", "%Y-%m-%d %H:%M:%S"):
            try:
                end = datetime.strptime(raw, pattern).date()
                break
            except ValueError:
                pass
        return {"period": end.isoformat(), "period_kind": "as_of", "measure_kind": "stock"}
    if basis not in {"ytd", "annual", "period_flow"}:
        raise StratboxValueError("minfin.table.period_basis_invalid")
    if basis == "annual" and frequency != "annual":
        raise StratboxValueError("minfin.table.period_basis_mismatch")
    start = date(year, 1 if basis in {"ytd", "annual"} else first, 1)
    return {"period": (start.isoformat(), end.isoformat()), "period_kind": "interval",
            "period_start": start.isoformat(), "period_end": end.isoformat(), "measure_kind": "flow"}


def interpret(inputs, settings, context):
    tables = inputs["tables"]
    if not isinstance(tables, TableEvidenceSet) or tables.source_id != settings.source_id or len(tables.tables) != 1:
        raise StratboxValueError("minfin.table.source_mismatch")
    tables = replace(tables, issue_id=issue_id(inputs, tables, context, settings.source_id))
    sheet = tables.tables[0]
    cells = {(cell.row, cell.column): cell for cell in sheet.cells}
    source_rows = {}
    for row in range(int(tables.metadata["header_row"]) + 1, sheet.rows + 1):
        context.checkpoint()
        code = _text(cells.get((row, settings.code_column))).rstrip(".")
        label = _text(cells.get((row, settings.label_column)))
        if not code or not label or not re.fullmatch(r"\d+(?:\.\d+)*", code):
            continue
        if code in source_rows:
            raise StratboxValueError("minfin.table.duplicate_source_code")
        source_rows[code] = (row, label)
    observations, findings = [], []
    digest = tables.material.identity.sha256 if tables.material else "unretained"
    rules = tuple(getattr(context, "parameters", {}).get("row_rules", settings.rows))
    if not rules:
        raise StratboxValueError("minfin.table.row_semantics_required")
    selected_codes = {rule.code.rstrip(".") for rule in rules}
    if len(selected_codes) != len(rules):
        raise StratboxValueError("minfin.table.duplicate_row_rules")
    methodology_identity = fingerprint(("reviewed_fiscal_row_map", settings))
    reference_identity = fingerprint(("geography", "RU"))
    for rule in rules:
        found = source_rows.get(rule.code.rstrip("."))
        if found is None or not found[1].casefold().startswith(rule.label.casefold()):
            raise StratboxValueError('minfin.table.reviewed_layout_mismatch', context={"subject": rule.code})
        row, label = found
        basis = settings.basis if rule.basis == "source" else rule.basis
        definition_identity = fingerprint((settings.source_id, rule.metric, rule.unit, rule.scale, basis))
        for column, header, period_id in tables.metadata["columns"]:
            cell = cells.get((row, column))
            value = _scalar(cell)
            raw = cell.raw_token if cell is not None and cell.raw_token is not None and type(value) in {int, Decimal} else (
                str(value) if value is not None else None)
            number, status = numeric_value(raw)
            if cell is not None and cell.formula is not None and value is None:
                status = "unparsed"
                findings.append("minfin.table.formula_without_cache")
            observations.append({"metric": rule.metric, "source_code": rule.code,
                "source_label": label, "subject": "RU", "subject_namespace": "geography",
                **period_details(period_id, settings.frequency, basis, header),
                "frequency": settings.frequency, "value_basis": basis, "unit": rule.unit,
                "dimensions": (),
                "definition_identity": definition_identity,
                "methodology_identity": methodology_identity,
                "reference_identity": reference_identity,
                "scale": rule.scale, "perimeter": settings.perimeter, "value": number,
                "value_status": status, "raw_token": raw,
                "evidence_ref": f"sha256:{digest}#sheet={sheet.name}&row={row}&column={column}&issue={tables.issue_id}",
                "source_header": header})
    omitted = sorted(set(source_rows) - selected_codes)
    findings.extend("minfin.table.outside_reviewed_rows:" + code for code in omitted)
    assessment = Assessment("partial" if findings else "complete", tuple(dict.fromkeys(findings)),
        expected=tuple(rule.code for rule in rules), observed=tuple(rule.code for rule in rules))
    dataset = SourceDataset(settings.source_id, tuple(observations),
        {"grain": ("metric", "subject", "period", "perimeter"), "frequency": settings.frequency,
         "source_basis": settings.basis, "scope": settings.scope, "omitted_source_codes": tuple(omitted),
         "row_semantics": {rule.metric: {"unit": rule.unit, "scale": rule.scale,
             "basis": settings.basis if rule.basis == "source" else rule.basis} for rule in rules}},
        tables.issue_id, (tables.material.identity,) if tables.material else (), assessment,
        source_uses=interpreted_use(tables, settings.source_id, settings.family_id,
            (sheet.name, sheet.rows, sheet.columns, tables.metadata["header_row"], tables.metadata["columns"]),
            (settings, rules)))
    return {"dataset": dataset, "assessment": assessment}
