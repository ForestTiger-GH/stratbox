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
from stratbox.domains.russia.minfin.common.numbers import quantity
from stratbox.domains.russia.minfin.statistics.layouts import applicable, normalized
from stratbox.domains.russia.minfin.common.evidence import interpreted_use
from stratbox.domains.russia.minfin.common.evidence import issue_id
from dataclasses import replace
from stratbox.domains.russia.minfin.common.cells import _scalar
from stratbox.domains.russia.minfin.common.cells import _text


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
    if basis == "opening":
        return {"period": date(year, month, 1).isoformat(), "period_kind": "as_of", "measure_kind": "stock"}
    if basis in {"stock", "ratio"}:
        raw = re.sub(r"\s*\*+\s*$", "", original_header).strip()
        for pattern in ("%d.%m.%Y", "%Y-%m-%d", "%Y-%m-%d %H:%M:%S"):
            try:
                end = datetime.strptime(raw, pattern).date()
                break
            except ValueError:
                pass
        return {"period": end.isoformat(), "period_kind": "as_of",
                "measure_kind": "ratio" if basis == "ratio" else "stock"}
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
    rules = tuple(context.parameters.get("row_rules", settings.rows))
    if not rules:
        raise StratboxValueError("minfin.table.row_semantics_required")
    by_code = {rule.code: rule for rule in rules}
    if len(by_code) != len(rules):
        raise StratboxValueError("minfin.table.duplicate_row_rules")
    code_column = tables.metadata.get("code_column", settings.code_column)
    header = tables.metadata["header_row"]
    columns = tables.metadata["columns"]
    # Keep one bounded index rather than scanning the sheet for each fiscal line.
    source_rows = {}
    unknown = []
    previous = ""
    numeric_rows = {r for (r, c), cell in cells.items()
                    if r > header and c >= columns[0][0] and (_text(cell) or cell.formula)}
    overhang = {r for (r, c), cell in cells.items()
                if c > columns[-1][0] and (_text(cell) or cell.formula)}
    for row in range(header + 1, sheet.rows + 1):
        context.checkpoint()
        code = _text(cells.get((row, code_column))).rstrip(".")
        label = _text(cells.get((row, code_column + 1)))
        if not code and previous + ".detail" in by_code:
            detail = by_code[previous + ".detail"]
            if normalized(label) == normalized(detail.label):
                code = detail.code
        if not code or code not in by_code:
            if row in numeric_rows or (code and re.fullmatch(r"\d+(\.\d+)*", code)
                                       and not (settings.family_id == 'minfin.nwf' and code in ('3', '4'))):
                unknown.append(code or f"row-{row}")
            continue
        if code in source_rows:
            raise StratboxValueError("minfin.table.duplicate_source_code")
        rule = by_code[code]
        if normalized(label) != normalized(rule.label):
            raise StratboxValueError('minfin.table.reviewed_layout_mismatch', context={"subject": code})
        if row in overhang:
            raise StratboxValueError("minfin.table.reviewed_layout_mismatch")
        previous = code
        source_rows[code] = (row, label)
    required = ({"2", "5"} if settings.family_id == "minfin.nwf" else {"1", "2", "3"})
    if not source_rows or not required.intersection(by_code).issubset(source_rows):
        raise StratboxValueError("minfin.table.reviewed_layout_mismatch")
    active = tuple(by_code[key] for key in source_rows)
    digest = tables.material.identity.sha256 if tables.material else "unretained"
    findings = ["minfin.table.outside_reviewed_rows:" + item for item in unknown]
    observations = []
    for rule in active:
        row, label = source_rows[rule.code]
        metadata = line_metadata(settings, rule, label, rules)
        for column, heading, period_id in columns:
            cell = cells.get((row, column))
            value = _scalar(cell)
            raw = cell.raw_token if cell is not None and cell.raw_token is not None and type(value) in {int, Decimal} else (
                str(value) if value is not None else None)
            number, status = quantity(raw, rule.unit, percent_format=(
                type(value) in {int, Decimal} and "%" in cell.number_format))
            if cell is not None and cell.formula is not None and value is None:
                status = "unparsed"
                findings.append("minfin.table.formula_without_cache")
            if not applicable(rule, int(period_id[:4])):
                if number is not None:
                    raise StratboxValueError("minfin.table.reviewed_layout_mismatch")
                status = "not_applicable"
            evidence = f"sha256:{digest}#sheet={sheet.name}&row={row}&column={column}&issue={tables.issue_id}"
            observations.append(observation(metadata, period_id, heading, number, status, raw, evidence))
    # A standalone headline subset is an admitted observation scope. Its
    # coverage is measured against the complete domain dictionary separately.
    assessment = Assessment("partial" if findings else "complete", tuple(dict.fromkeys(findings)),
        expected=tuple(source_rows), observed=tuple(source_rows))
    dataset = SourceDataset(settings.source_id, tuple(observations),
        semantics(settings, active, unknown, tuple(p for _, _, p in columns)), tables.issue_id,
        (tables.material.identity,) if tables.material else (), assessment,
        source_uses=interpreted_use(tables, settings.source_id, settings.family_id,
            (sheet.name, sheet.rows, sheet.columns, header, columns), (settings, rules)))
    return {"dataset": dataset, "assessment": assessment}


def line_metadata(settings, rule, label, rules):
    basis = settings.basis if rule.basis == "source" else rule.basis
    return {"metric": rule.metric, "source_code": rule.code, "source_label": label,
            "subject": "RU", "subject_namespace": "geography", "frequency": settings.frequency,
            "value_basis": basis, "unit": rule.unit, "scale": rule.scale,
            "perimeter": settings.perimeter, "dimensions": (),
            "definition_identity": fingerprint((settings.source_id, rule.metric, rule.unit, rule.scale, basis)),
            "methodology_identity": fingerprint(("fiscal_matrix", settings, rules)),
            "reference_identity": fingerprint(("geography", "RU"))}


def observation(metadata, period_id, heading, number, status, raw, evidence):
    return {**metadata, **period_details(period_id, metadata["frequency"], metadata["value_basis"], heading),
            "period_id": period_id, "value": number, "value_status": status, "raw_token": raw,
            "evidence_ref": evidence, "source_header": heading}


def semantics(settings, rules, unknown=(), periods=()):
    return {"grain": ("metric", "subject", "period", "perimeter"), "frequency": settings.frequency,
            "source_basis": settings.basis, "scope": settings.scope, "omitted_source_codes": tuple(unknown),
            "matrix_complete": not unknown and set(settings.rows) == set(rules),
            "calendar_gaps": calendar_gaps(periods, settings.frequency),
            "row_semantics": {rule.metric: {"unit": rule.unit, "scale": rule.scale,
                "basis": settings.basis if rule.basis == "source" else rule.basis} for rule in rules}}


def calendar_gaps(periods, frequency):
    def index(period):
        year = int(period[:4])
        if frequency == "annual":
            return year
        if frequency == "quarterly":
            return year * 4 + int(period[-1])
        return year * 12 + int(period[-2:])
    return tuple((left, right) for left, right in zip(periods, periods[1:])
                 if index(right) - index(left) != 1)
