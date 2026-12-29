"""Methods interpretation statistics."""
from stratbox.shared.errors import StratboxValueError
from collections import defaultdict, deque
from dataclasses import dataclass
from datetime import date, timedelta
from decimal import Decimal, InvalidOperation
from hashlib import sha256
import re
from stratbox.shared.data.observations import MetricRef, Observation, PeriodRef, SubjectRef
from stratbox.shared.identity import canonical_manifest_bytes
from stratbox.domains.russia.cbr.common.semantics import ColumnPeriodBinding, RowBinding, TableDiagnostic
from stratbox.domains.russia.cbr.common.provenance import source_use
from stratbox.domains.russia.cbr.common.regional_finance import FUNDING, ISSUANCE, territory_note
from stratbox.domains.russia.cbr.methods.interpretation.measurement import (
    MILLION_RUBLES, MONTH_TOKEN, accumulated_period, display_period, month_number,
    month_period, normalized_text, period_columns, unit_candidates, year_to_date,
)
from stratbox.domains.russia.cbr.common.issues import issue_parameters
from stratbox.shared.data.assessment import Assessment
from stratbox.shared.data.datasets.models import SourceDataset
from stratbox.shared.data.physical import TableEvidenceSet
from stratbox.domains.russia.cbr.methods.tables.statistics.extraction import SourceWorkbook, sheet_variant


def observation_row(value):
    period = value.period
    point = period.as_of.isoformat() if period.as_of else None
    interval = (period.start.isoformat(), period.end.isoformat()) if period.start else None
    annotations = {key: item for key, item in value.dimensions
        if key in {"source_period_label", "source_value_qualification", "source_measurement_header",
                   "source_territory_notes", "source_number_format", "source_formula"}}
    return {"subject_namespace": value.subject.namespace, "subject": value.subject.id,
        "metric": value.metric.id, "unit": value.metric.unit, "scale": value.metric.scale,
        "measure_kind": value.metric.quantity_kind, "period": point or interval,
        "period_kind": period.kind, "period_start": period.start.isoformat() if period.start else None,
        "period_end": period.end.isoformat() if period.end else None,
        "perimeter": value.perimeter, "value": value.value, "value_status": value.value_status,
        "raw_token": value.raw_token, "evidence_ref": value.evidence_ref,
        "dimensions": tuple((key, item) for key, item in value.dimensions if key not in annotations),
        "annotations": annotations}


def _measurement_header(cells, variant):
    """Preserve the complete textual header without importing date labels as units."""
    return " ".join(str(cell.value) for cell in cells if isinstance(cell.value, str)
                    and (variant is None or display_period(cell, variant) is None))


def interpret(inputs, settings, context):
    tables = inputs["tables"]
    if not isinstance(tables, TableEvidenceSet) or tables.source_id != settings.series_id or tables.material is None:
        raise StratboxValueError("cbr.table_source_evidence_required")
    from stratbox.shared.evidence import UsedInputReceipt
    receipt = UsedInputReceipt("original", tables.material.identity, tables.material.media_type,
        "inline", settings.series_id)
    parameters = issue_parameters(inputs, context, tables.issue_id)
    issue_id = str(parameters.get("issue_id", ""))
    native = SourceWorkbook(settings.series_id, issue_id, tables.material.identity,
        tables.tables, str(tables.metadata.get("asset_id", "main")), (receipt,))
    district = settings.corporate is not None and settings.corporate.layout == 'district'
    selected = parameters.get('sheet_roles')
    if district and not selected and not parameters.get('corporate_model_period'):
        from stratbox.domains.russia.cbr.common.workbooks import BOOKS
        selected = BOOKS[settings.series_id].roles
    roster = {}
    from stratbox.domains.russia.cbr.common.survey_roles import ROLES, inventory
    survey = settings.series_id in ROLES
    tabs = ()
    if survey:
        tabs = tuple(inventory(settings, native.sheets, tables.assessment.expected))
        if not selected:
            selected = tuple(k for _, k, state in tabs if k and state == 'candidate')
        if not selected:
            raise StratboxValueError('cbr.statistics.layout_unrecognized')
    if selected:
        from dataclasses import replace
        from stratbox.domains.russia.cbr.methods.tables.statistics.matching import census
        scanned = census(settings, (sheet for sheet in native.sheets
                                    if getattr(sheet, 'visibility', 'visible') == 'visible'))
        roster = {item['name']: item['table'] for item in scanned
                  if item['state'] == 'candidate' and item['table'] in selected}
        native = replace(native, sheets=tuple(sheet for sheet in native.sheets if sheet.name in roster))
        if not native.sheets:
            raise StratboxValueError('cbr.statistics.layout_unrecognized')
    model_period = parameters.get('corporate_model_period')
    if district and model_period is None:
        return _district(native, settings, context, roster, parameters)
    if model_period is not None:
        from stratbox.domains.russia.cbr.methods.tables.corporate_lending.observations import extract_observations
        if parameters.get('corporate_period') not in {None, model_period}:
            raise StratboxValueError('cbr.corporate.period_selection_invalid')
        model_input = extract_observations(native, settings.corporate, periods=(model_period,),
            checkpoint=context.checkpoint, budget=getattr(context, 'budget', None))
        assessment = Assessment('partial', tuple(sorted({code for _, code in model_input.diagnostics})),
            expected=(model_period,), observed=model_input.selected_periods,
            qualifications=frozenset({'source_local_semantics', 'corporate_model_input'}))
        dataset = SourceDataset(settings.series_id, (), {'interpretation': 'corporate_model_input',
            'source_identity': native.source_identity.sha256, 'selected_periods': model_input.selected_periods,
            'measurement_headers': {
                sheet.name: _measurement_header(
                    (cell for cell in sheet.cells if cell.row <= 2), sheet_variant(settings, sheet.name))
                for sheet in native.sheets
            },
            'native_evidence': model_input.evidence.output.sha256},
            issue_id, (native.source_identity,), assessment, native=model_input,
            source_uses=(source_use(settings.series_id, issue_id, native.source_identity, asset_id=native.asset_id),))
        return {'dataset': dataset, 'assessment': assessment}
    observations, diagnostics = _interpret((native,), settings,
        row_bindings=tuple(parameters.get("row_bindings", ())),
        period_bindings=tuple(parameters.get("period_bindings", ())), strict=settings.strict,
        diagnostic=getattr(context, "diagnostic", None), selected_roles=bool(selected))
    context.checkpoint()
    findings = {item.code for item in diagnostics}
    rows = tuple(observation_row(v) for v in observations)
    failures = {}
    if selected:
        # Keep the common validator strict. Reject the entire affected sheet
        # before it can invalidate other projections from the same material.
        from stratbox.domains.russia.cbr.methods.tables.statistics.matching import keys
        seen = set()
        for row in rows:
            dims = dict(row['dimensions'])
            name = dims['source_sheet']
            identity = (name, keys(dims['source_hierarchy'])[0], row['period'], row['perimeter'])
            if identity in seen:
                failures[roster[name]] = 'cbr.observation_duplicate'
            seen.add(identity)
        if failures:
            rows = tuple(row for row in rows if roster[dict(row['dimensions'])['source_sheet']] not in failures)
            findings.update(failures.values())
            if not rows:
                raise StratboxValueError('cbr.observation_duplicate')
    model_input = None
    if settings.corporate is not None and not selected:
        from stratbox.domains.russia.cbr.methods.tables.corporate_lending.observations import extract_observations
        period = context.parameters.get('corporate_period')
        try:
            model_input = extract_observations(native, settings.corporate,
                periods=(period,) if period is not None else None, checkpoint=context.checkpoint)
        except StratboxValueError as error:
            if period is not None or not error.code.startswith("cbr.corporate."):
                raise
            context.diagnostic(error, stage="interpretation")
            findings.add(error.code)
    assessment = Assessment("partial" if findings else "complete",
        tuple(sorted(findings)),
        qualifications=frozenset({"source_local_semantics"}))
    dataset = SourceDataset(settings.series_id, rows,
        {"interpretation": "source_labels", "source_identity": tables.material.identity.sha256,
         **(dict(sheet_inventory=tabs) if survey else {}),
         **(dict(sheet_roles=roster, sheet_failures=failures, filename=parameters.get('source_name', ''),
                 sheet_findings=tuple((item.sheet, item.code) for item in diagnostics)) if selected else {})},
        issue_id, (tables.material.identity,), assessment, native=model_input,
        source_uses=(source_use(settings.series_id, issue_id, tables.material.identity, asset_id=native.asset_id),))
    return {"dataset": dataset, "assessment": assessment}


def _district(native, settings, context, roster, parameters):
    """The district publications put activities on columns and dates in the heading."""
    from dataclasses import replace
    from stratbox.domains.russia.cbr.methods.records.corporate import record_rows
    from stratbox.domains.russia.cbr.methods.tables.corporate_lending.observations import extract_observations
    grid = extract_observations(native, settings.corporate, checkpoint=context.checkpoint,
                                budget=getattr(context, 'budget', None))
    headings = {sheet.name: next((str(c.value) for c in sheet.cells if c.row == c.column == 1), '')
                for sheet in native.sheets}
    shell = SourceDataset(settings.series_id, (), dict(interpretation='corporate_model_input'),
                          native.issue_id, (native.source_identity,), native=grid)
    from stratbox.domains.russia.cbr.common.workbooks import BOOKS
    from stratbox.domains.russia.cbr.methods.tables.statistics.districts import roster_reason
    book = BOOKS[settings.series_id]
    by_sheet = defaultdict(list)
    accepted, problems, failures = [], list(grid.diagnostics), {}
    for row in record_rows(shell):
        dims = dict(row['dimensions'])
        name = dims['source_sheet']
        measure = 'issued' if dims['source_measure'] == 'issuance' else dims['source_measure']
        time = row['period']
        expected = ((date.fromisoformat(time[-1]) + timedelta(days=1)).isoformat()
                    if isinstance(time, tuple) else time)
        if (roster.get(name) != 'district.' + measure + '.total' or dims['currency'] != 'total'
                or unit_candidates(headings[name]) != {MILLION_RUBLES}
                or native.issue_id and native.issue_id != expected):
            failures[roster[name]] = 'cbr.statistics.layout_unrecognized'
        else:
            by_sheet[name].append(row)
    for name, rows in by_sheet.items():
        key = roster[name]
        reason = roster_reason(book, headings[name], rows)
        if reason == 'district_duplicate':
            failures[key] = 'cbr.observation_duplicate'
        if key in failures:
            problems.append((name, failures[key]))
            continue
        if reason:
            problems.append((name, reason))
        accepted.extend(rows)
    for name, key in roster.items():
        if name not in by_sheet:
            failures.setdefault(key, 'cbr.statistics.layout_unrecognized')
            problems.append((name, failures[key]))
    if not accepted:
        raise StratboxValueError('cbr.statistics.no_admitted_observations')
    status = Assessment('partial' if problems else 'complete', tuple(sorted({c for _, c in problems})))
    meta = dict(interpretation='district_activity', sheet_roles=roster, sheet_failures=failures,
                sheet_findings=tuple(problems), filename=parameters.get('source_name', ''))
    dataset = replace(shell, rows=tuple(accepted), semantics=meta, assessment=status,
                      source_uses=(source_use(settings.series_id, native.issue_id, native.source_identity),))
    return {'dataset': dataset, 'assessment': status}


def _year(value):
    if type(value) in {int, Decimal} and value == int(value) and 1900 <= value <= 2200:
        return int(value)
    match = re.fullmatch(r"((?:19|20|21)\d{2}|2200)(?:\s*г\.?)?", normalized_text(value))
    return int(match[1]) if match else None


def _year_period(year, token, frequency):
    if frequency == "year":
        return month_period(year, 1, "year")
    text = normalized_text(token)
    if frequency == "month":
        month = month_number(text)
        if month is not None:
            return month_period(year, month)
        match = re.fullmatch(rf"({MONTH_TOKEN})\s*[-–—]\s*({MONTH_TOKEN})", text)
        if match:
            first, last = month_number(match[1]), month_number(match[2])
            if first <= last:
                return month_period(year, last, start_month=first)
    if frequency == "quarter":
        match = re.fullmatch(r"([1-4])\s*(?:кварт\.?|квартал)", text)
        if match:
            return month_period(year, (int(match[1]) - 1) * 3 + 1, "quarter")
        if re.fullmatch(r"1\s*полугод(?:\.|ие)?", text):
            return month_period(year, 6, start_month=1)
        if re.fullmatch(r"9\s*мес(?:\.|яцев)?", text):
            return month_period(year, 9, start_month=1)
        if text in {"год", "за год"}:
            return month_period(year, 1, "year")
    return None


def _point(token):
    match = re.fullmatch(r"([A-Z]+)([1-9]\d*)", token)
    column = 0
    for letter in match[1]:
        column = column * 26 + ord(letter) - 64
    return int(match[2]), column


def _merges(sheet):
    return tuple((*_point(value.split(":")[0]), *_point(value.split(":")[-1]))
                 for value in sheet.merged_ranges)


def _cell_value(cell):
    if cell is None or cell.value is None:
        return None, "missing" if cell is not None and cell.formula is not None else "blank", None if cell is None else cell.raw_token
    value = cell.value
    token = cell.raw_token if type(value) in {int, Decimal} else str(value)
    if isinstance(value, str):
        cleaned = value.strip().replace("\xa0", " ")
        if not cleaned:
            return None, "blank", value
        cleaned = re.sub(r"\*+$", "", cleaned).strip()
        if cleaned in {"-", "–", "—"}:
            return None, "dash", value
        if cleaned.lower() in {"...", "…", "н/д", "н.д.", "н.д", "н/д*"}:
            return None, "missing", value
        if cleaned in {"x", "X", "х", "Х"}:
            return None, "withheld", value
        try:
            numeric = Decimal(cleaned.replace(" ", "").replace(",", "."))
            if numeric.is_finite():
                return numeric, "reported", value
        except InvalidOperation:
            pass
        raise StratboxValueError("cbr.statistics.non_numeric_token")
    if type(value) not in {int, Decimal}:
        raise StratboxValueError("cbr.statistics.non_numeric_token")
    return value, "reported", token


def _fact(cell):
    try:
        return _cell_value(cell)[1] != "blank"
    except ValueError:
        return False


@dataclass
class _Axis:
    __semantic_type_id__ = 'domain.cbr.methods.interpretation.statistics._axis'
    start: int
    header: int
    periods: dict
    unresolved: set


def _period_axes(sheet, variant, explicit=()):
    """Bind every physical axis, including repeated sections and merged years."""
    grid = {(cell.row, cell.column): cell for cell in sheet.cells}
    rows = defaultdict(list)
    for cell in sheet.cells:
        rows[cell.row].append(cell)
    merged = _merges(sheet)
    axes = {}
    for row, cells in rows.items():
        periods = period_columns(cells, variant.period_basis)
        if periods:
            axes[row] = _Axis(row, row, periods, set())
    if variant.period_basis in {"month", "quarter", "year"}:
        for row, cells in rows.items():
            years = {cell.column: year for cell in cells if cell.column > 1
                     and (year := _year(cell.value)) is not None}
            if not years:
                continue
            for first_row, first_col, last_row, last_col in merged:
                if first_row == last_row == row and first_col in years:
                    for column in range(first_col, last_col + 1):
                        years.setdefault(column, years[first_col])
            if variant.period_basis == "year":
                # The annual header contains years only; values resembling years
                # inside a numeric data row are never a second axis.
                if any(cell.column > 1 and cell.value not in (None, "") and _year(cell.value) is None for cell in cells):
                    continue
                axes[row] = _Axis(row, row, {column: month_period(year, 1, "year")
                                            for column, year in years.items()}, set())
                continue
            next_cells = {cell.column: cell for cell in rows.get(row + 1, ()) if cell.column > 1}
            recognized = {column for column, cell in next_cells.items()
                          if _year_period(2000, cell.value, variant.period_basis) is not None}
            if not recognized:
                continue
            periods = {column: period for column, year in years.items() if column in next_cells
                       and (period := _year_period(year, next_cells[column].value, variant.period_basis)) is not None}
            unknown = (recognized | set(years)) - set(periods)
            axes[row + 1] = _Axis(row, row + 1, periods, unknown)
    ordered = sorted(axes.values(), key=lambda item: item.header)
    explicit_map = {item.column: item.period for item in explicit}
    if any(type(column) is not int or not 1 < column <= sheet.columns for column in explicit_map):
        raise StratboxValueError("cbr.statistics.period_binding_column_invalid")
    combined = []
    for axis in ordered:
        if combined:
            previous = combined[-1]
            first_column = min(previous.periods or previous.unresolved)
            facts_between = any(
                any(cell.column < first_column and isinstance(cell.value, str) and cell.value.strip() for cell in rows[row])
                and any(cell.column >= first_column and _fact(cell) for cell in rows[row])
                for row in range(previous.header + 1, axis.start))
            if not facts_between:
                conflicts = {column for column in previous.periods.keys() & axis.periods.keys()
                             if previous.periods[column] != axis.periods[column]}
                if conflicts - explicit_map.keys():
                    raise StratboxValueError("cbr.statistics.period_axis_ambiguous")
                combined[-1] = _Axis(previous.start, axis.header,
                                     {**previous.periods, **axis.periods}, previous.unresolved | axis.unresolved)
                continue
        combined.append(axis)
    if not combined and explicit_map:
        combined = [_Axis(0, 0, {}, set())]
    # Column-only overrides cannot express different meanings in two blocks.
    for column in explicit_map:
        published = {axis.periods[column] for axis in combined if column in axis.periods}
        if len(published) > 1:
            raise StratboxValueError("cbr.statistics.period_binding_scope_ambiguous")
    for axis in combined:
        axis.periods.update(explicit_map)
        axis.periods = dict(sorted(axis.periods.items()))
        axis.unresolved.difference_update(axis.periods)
    return tuple(combined)


def period_axis(sheet, variant, explicit=()):
    """Expose a single axis; multi-section sheets require the full aligner."""
    axes = _period_axes(sheet, variant, explicit)
    if len(axes) > 1:
        raise StratboxValueError("cbr.statistics.period_axis_ambiguous")
    if not axes:
        return 0, {}
    if axes[0].unresolved:
        raise StratboxValueError("cbr.statistics.period_column_unresolved")
    return axes[0].header, axes[0].periods


def _unit(text):
    candidates = unit_candidates(text)
    return next(iter(candidates)) if len(candidates) == 1 else None


def _kind(label, variant, unit):
    lower = normalized_text(label)
    if "индекс" in lower:
        return "index"
    if unit == "percent":
        return "ratio"
    if unit == "count":
        return "count"
    if unit == "month" or unit.startswith("RUB_per_"):
        return None
    if variant.variant_id.startswith("reported_"):
        return variant.quantity_kind
    if "за месяц" in lower or "в течение месяца" in lower:
        return "flow"
    if "задолженност" in lower or "остатк" in lower:
        return "stock"
    return variant.quantity_kind


def _period(period, label, variant):
    lower = normalized_text(label)
    if period.kind == "as_of" and ("за месяц" in lower or "в течение месяца" in lower):
        if period.as_of.day != 1:
            raise StratboxValueError("cbr.statistics.month_reference_invalid")
        end = period.as_of - timedelta(days=1)
        return PeriodRef("interval", start=end.replace(day=1), end=end)
    if period.kind == "interval" and "на конец периода" in lower:
        return PeriodRef("as_of", as_of=period.end)
    if period.kind == "interval" and "с начала года" in lower:
        return PeriodRef("interval", start=date(period.end.year, 1, 1), end=period.end)
    return period


def _basis(variant, section):
    text = normalized_text(section)
    if "прироста к декабрю предыдущего года" in text:
        return "reported_growth_ytd"
    if "прироста к предыдущему периоду" in text:
        return "reported_growth_period"
    if "прироста к соответствующему периоду предыдущего года" in text:
        return "reported_growth_comparable_year_period"
    return variant.variant_id if variant.variant_id.startswith("reported_") else "published_level"


def _note(label):
    text = normalized_text(label)
    return text.startswith(("*", "примечани", "источник", "комментари", "дата обновления", "дата последнего обновления")) or bool(re.match(r"(?:\d+\)|[¹²³⁴⁵⁶⁷⁸⁹⁰]+)\s", text))


def _label_cells(row, columns, grid, merged):
    result = []
    for column in columns:
        cell = grid.get((row, column))
        if cell is None or cell.value in (None, ""):
            for first_row, first_col, last_row, last_col in merged:
                if first_row <= row <= last_row and first_col <= column <= last_col and last_col < columns.stop:
                    cell = grid.get((first_row, first_col))
                    break
        if cell is not None and cell.value not in (None, "") and cell not in result:
            result.append(cell)
    return result if any(isinstance(cell.value, str) and cell.value.strip() for cell in result) else []


def _section_title(row, first_column, cells, merged):
    values = [cell for cell in cells if cell.value not in (None, "") and str(cell.value).strip()]
    if len(values) != 1 or not isinstance(values[0].value, str):
        return None
    cell = values[0]
    if cell.column >= first_column and any(r1 == r2 == row and c1 == cell.column and c2 > c1 for r1, c1, r2, c2 in merged):
        return cell.value.strip()
    return None


def _validate_bindings(row_bindings, period_bindings):
    if any(not isinstance(item, RowBinding) or type(item.source_row) is not int or item.source_row < 1
           or not isinstance(item.metric, MetricRef) or not isinstance(item.subject, SubjectRef)
           or not item.subject.namespace or not item.subject.id
           or len(dict(item.dimensions)) != len(item.dimensions)
           or any(type(key) is not str or type(value) is not str or not key for key, value in item.dimensions)
           for item in row_bindings):
        raise StratboxValueError("cbr.statistics.row_bindings_invalid")
    if any(not isinstance(item, ColumnPeriodBinding) or not isinstance(item.period, PeriodRef)
           for item in period_bindings):
        raise StratboxValueError("cbr.statistics.period_bindings_invalid")
    row_map = {(item.series_id, item.sheet, item.source_row): item for item in row_bindings}
    period_map = {(item.series_id, item.sheet, item.column): item for item in period_bindings}
    if len(row_map) != len(row_bindings) or len(period_map) != len(period_bindings):
        raise StratboxValueError("cbr.statistics.duplicate_semantic_binding")
    return row_map, period_map


def _interpret(flakes, settings, *, row_bindings=(), period_bindings=(), strict=False, diagnostic=None, selected_roles=False):
    if not flakes or type(strict) is not bool:
        raise StratboxValueError("cbr.statistics.alignment_request_invalid")
    row_map, period_map = _validate_bindings(row_bindings, period_bindings)
    all_observations, diagnostics, used_rows, used_periods = [], [], set(), set()
    from stratbox.domains.russia.cbr.common.survey_roles import ROLES, role as survey_role
    survey = settings.series_id in ROLES
    for flake in flakes:
        descriptor = flake
        if settings.series_id != flake.series_id:
            raise StratboxValueError("cbr.statistics.source_settings_mismatch")
        observations = []
        finding_start = len(diagnostics)
        cause_refs = deque(maxlen=32)
        from stratbox.domains.russia.cbr.common.workbooks import BOOKS
        book = BOOKS.get(settings.series_id)
        for sheet in flake.sheets:
            if (book or survey) and getattr(sheet, 'visibility', 'visible') != 'visible':
                continue
            if book and book.layout == 'F':
                from stratbox.domains.russia.cbr.methods.tables.statistics.matching import district_role
                heading = next((str(c.value) for c in sheet.cells if c.row == c.column == 1), '')
                variant = settings.variants[0] if district_role(heading) else None
            else:
                variant = sheet_variant(settings, sheet.name)
            if variant is None:
                diagnostics.append(TableDiagnostic("cbr.statistics.layout_unrecognized", sheet.name))
                continue
            if variant.role == "metadata":
                continue
            explicit = tuple(item for key, item in period_map.items() if key[:2] == (flake.series_id, sheet.name))
            try:
                axes = _period_axes(sheet, variant, explicit)
            except StratboxValueError as error:
                diagnostics.append(TableDiagnostic(error.code, sheet.name))
                if diagnostic is not None:
                    cause_refs.append(diagnostic(error, stage="interpretation").diagnostic_id)
                continue
            if not axes:
                diagnostics.append(TableDiagnostic("cbr.statistics.period_axis_unresolved", sheet.name))
                continue
            used_periods.update((item.series_id, item.sheet, item.column) for item in explicit)
            grid = {(cell.row, cell.column): cell for cell in sheet.cells}
            rows = defaultdict(list)
            for cell in sheet.cells:
                rows[cell.row].append(cell)
            notes = ''
            if flake.series_id in FUNDING:
                notes = '\n'.join(c.value for c in sheet.cells if c.column == 1 and territory_note(c.value))
            merged = _merges(sheet)
            occurrences = defaultdict(int)
            for index, axis in enumerate(axes):
                periods = axis.periods
                if not periods:
                    diagnostics.append(TableDiagnostic("cbr.statistics.period_axis_unresolved", sheet.name))
                    continue
                first_column = min(periods.keys() | axis.unresolved)
                label_columns = range(1, first_column)
                end = axes[index + 1].start - 1 if index + 1 < len(axes) else sheet.rows
                context_start = 1
                if index:
                    previous = axes[index - 1]
                    prior_facts = [row for row in range(previous.header + 1, axis.start)
                                   if _label_cells(row, label_columns, grid, merged)
                                   and any(cell.column in previous.periods and _fact(cell) for cell in rows[row])]
                    context_start = max(prior_facts, default=previous.header) + 1
                header_text = _measurement_header(
                    (cell for row in range(context_start, axis.header + 1) for cell in rows[row]), variant)
                accumulated = (flake.series_id in ISSUANCE or book and variant.quantity_kind == 'flow') and year_to_date(header_text)
                table_units = unit_candidates(header_text)
                anchor = getattr(variant, "unit_anchor", None)
                if anchor is not None:
                    anchor_cell = grid.get(_point(anchor))
                    anchor_units = unit_candidates(anchor_cell.value) if anchor_cell is not None else set()
                    if not anchor_units:
                        diagnostics.append(TableDiagnostic("cbr.statistics.unit_anchor_unresolved", sheet.name, anchor))
                    table_units.update(anchor_units)
                section = header_text.strip() if len(axes) > 1 else ""
                section_units = set()
                hierarchy = []
                missing_columns = set(axis.unresolved)
                last_fact_row = max((row for row in range(axis.header + 1, end + 1)
                    if _label_cells(row, label_columns, grid, merged)
                    and any(cell.column in periods and _fact(cell) for cell in rows[row])), default=axis.header)
                for column in sorted(axis.unresolved):
                    diagnostics.append(TableDiagnostic("cbr.statistics.period_column_unresolved", sheet.name,
                                                       f"row{axis.header}.column{column}"))
                for row in range(axis.header + 1, end + 1):
                    section_title = _section_title(row, first_column, rows[row], merged)
                    if section_title:
                        section, section_units, hierarchy = section_title, unit_candidates(section_title), []
                        continue
                    labels = _label_cells(row, label_columns, grid, merged)
                    if not labels:
                        continue
                    label = " | ".join(str(cell.value) for cell in labels)
                    if _note(label):
                        if any(cell.column in periods and _fact(cell) for cell in rows[row]):
                            diagnostics.append(TableDiagnostic("cbr.statistics.source_note_contains_values", sheet.name, labels[-1].coordinate))
                        if row > last_fact_row:
                            break
                        continue
                    data_cells = tuple(grid.get((row, column)) for column in periods)
                    has_facts = any(_fact(cell) for cell in data_cells)
                    binding_key = (flake.series_id, sheet.name, row)
                    binding = row_map.get(binding_key)
                    if binding:
                        used_rows.add(binding_key)
                    for cell in rows[row]:
                        if cell.column >= first_column and cell.column not in periods and _fact(cell) and cell.column not in missing_columns:
                            diagnostics.append(TableDiagnostic("cbr.statistics.period_column_unresolved", sheet.name, cell.coordinate))
                            missing_columns.add(cell.column)
                    merged_heading = any(r1 == r2 == row and c1 < c2 < first_column
                                         and any(cell.row == row and cell.column == c1 for cell in labels)
                                         for r1, c1, r2, c2 in merged)
                    if not binding and not has_facts and (label.strip().isupper() or merged_heading):
                        section, section_units, hierarchy = label.strip(), set(), []
                        continue
                    last_label = str(labels[-1].value)
                    leading = len(last_label) - len(last_label.lstrip())
                    level = labels[-1].indent * 100 + leading
                    while hierarchy and hierarchy[-1][0] >= level:
                        hierarchy.pop()
                    local_units = unit_candidates(label)
                    parent_units = next((entry[2] for entry in reversed(hierarchy) if entry[2]), set())
                    path = tuple(item[1] for item in hierarchy) + (label.strip(),)
                    hierarchy.append((level, label.strip(), local_units))
                    # A fully populated physical matrix row can publish blanks.
                    # Sparse label-only headings and footnotes are not measures.
                    blank_row = all(cell is not None for cell in data_cells) and any(
                        cell.number_format != "General" for cell in data_cells if cell is not None)
                    if not binding and not has_facts and not blank_row:
                        continue
                    if not has_facts and normalized_text(label).rstrip(":") in {"в том числе", "из них"}:
                        continue
                    row_path = " / ".join(((section,) if section else ()) + path)
                    if selected_roles and book and book.layout == 'R':
                        # A district immediately above the subject is a distinct
                        # observation. Formatting indentation must not rename it.
                        row_path = label.strip()
                    else:
                        occurrences[row_path] += 1
                        if occurrences[row_path] > 1:
                            row_path += f" [occurrence {occurrences[row_path]}]"
                    candidates = local_units or parent_units or section_units or table_units
                    unit, scale = next(iter(candidates)) if len(candidates) == 1 else ("source_unspecified", None)
                    if unit == "RUB_per_foreign_currency":
                        for word, currency in (("доллар", "USD"), ("евро", "EUR"), ("юан", "CNY")):
                            if word in normalized_text(label):
                                unit = "RUB_per_" + currency
                                break
                    if (flake.series_id.endswith(".mortgage_ihc") and "на приобретение" in normalized_text(label)
                            and unit == "count" and any("объем" in normalized_text(item[1]) for item in hierarchy[:-1])):
                        diagnostics.append(TableDiagnostic("cbr.statistics.source_unit_conflict", sheet.name, labels[-1].coordinate))
                        unit, scale = "source_conflicting", None
                    if binding:
                        if unit not in {"source_unspecified", "source_conflicting"} and (binding.metric.unit != unit or binding.metric.scale != scale):
                            raise StratboxValueError("cbr.statistics.binding_measurement_mismatch")
                    elif unit == "source_unspecified":
                        code = "cbr.statistics.unit_ambiguous" if len(candidates) > 1 else "cbr.statistics.unit_unresolved"
                        diagnostics.append(TableDiagnostic(code, sheet.name, labels[-1].coordinate))
                    metric_id = flake.series_id + ".m." + sha256(canonical_manifest_bytes([flake.asset_id, sheet.name, row_path])).hexdigest()[:16]
                    semantic_label = " / ".join(path)
                    metric = binding.metric if binding else MetricRef(metric_id, unit, _kind(semantic_label, variant, unit), None, scale)
                    source_row_id = sha256(canonical_manifest_bytes([flake.series_id, flake.asset_id, sheet.name, row_path])).hexdigest()[:24]
                    subject = binding.subject if binding else SubjectRef("cbr.source_row", source_row_id)
                    dimensions = {"source_series": flake.series_id, "source_asset_id": flake.asset_id, "source_sheet": sheet.name,
                                  "source_hierarchy": row_path, "measure_basis": _basis(variant, section),
                                  "seasonal_adjustment": "adjusted" if "с.к" in sheet.name.lower() else "unadjusted",
                                  "mapping_status": "explicit" if binding else "source_identity"}
                    if survey:
                        table_key = survey_role(settings, variant, sheet.name)
                        dimensions["seasonal_adjustment"] = ("adjusted" if table_key and table_key.endswith(".sa")
                                                             else "unadjusted")
                    if (book or survey or flake.series_id in ISSUANCE
                            or (variant.quantity_kind == "stock" and (unit, scale) == MILLION_RUBLES)):
                        # observation_row writes this evidence to annotations, outside the semantic grain.
                        dimensions["source_measurement_header"] = header_text
                    if notes and label.rstrip().endswith("*"):
                        dimensions["source_territory_notes"] = notes
                    if section:
                        dimensions["source_section"] = section
                    if "средневзвешенн" in normalized_text(label):
                        dimensions["source_aggregation"] = "weighted_average"
                    if binding:
                        if any(key in dimensions and dimensions[key] != value for key, value in binding.dimensions):
                            raise StratboxValueError("cbr.statistics.binding_source_dimension_conflict")
                        dimensions.update(binding.dimensions)
                    for column, period in periods.items():
                        cell = grid.get((row, column))
                        try:
                            value, status, token = _cell_value(cell)
                            actual_period = period if (flake.series_id, sheet.name, column) in period_map else _period(period, semantic_label, variant)
                        except StratboxValueError as error:
                            diagnostics.append(TableDiagnostic(error.code, sheet.name, cell.coordinate if cell else None))
                            if diagnostic is not None:
                                cause_refs.append(diagnostic(error, stage="interpretation").diagnostic_id)
                            continue
                        if accumulated:
                            actual_period = accumulated_period(actual_period)
                        cell_dimensions = dict(dimensions)
                        period_cell = grid.get((axis.header, column))
                        if period_cell is not None and isinstance(period_cell.value, str) and period_cell.value.strip().endswith("*"):
                            cell_dimensions["source_period_label"] = period_cell.value
                        if isinstance(token, str) and token.strip().endswith("*"):
                            cell_dimensions["source_value_qualification"] = "annotated"
                        if survey and period_cell is not None:
                            cell_dimensions['source_period_label'] = str(period_cell.value)
                        if (book or survey) and cell is not None:
                            if unit == 'percent' or cell.formula is not None:
                                cell_dimensions['source_number_format'] = cell.number_format
                            if cell.formula is not None:
                                cell_dimensions['source_formula'] = cell.formula or 'shared'
                        if metric.quantity_kind == "flow" and actual_period.kind == "as_of":
                            cell_dimensions["period_qualification"] = "reported_date_interval_unresolved"
                        coordinate = cell.coordinate if cell else f"row{row}.column{column}"
                        observations.append(Observation(subject, metric, actual_period, tuple(sorted(cell_dimensions.items())),
                            binding.perimeter if binding and binding.perimeter else descriptor.series_id,
                            value, status, flake.source_identity.sha256 + ":" + sheet.name + "!" + coordinate, token))
        if not observations:
            # Scientific findings stay deterministic; runtime occurrence IDs
            # belong to the aggregate failure's causal links alone.
            reason_count = len(diagnostics) - finding_start
            reasons = diagnostics[max(finding_start, len(diagnostics) - 32):]
            raise StratboxValueError("cbr.statistics.no_admitted_observations", context={
                "reason_codes": tuple(item.code for item in reasons),
                "reason_count": reason_count,
                "reasons_omitted_count": max(0, reason_count - len(reasons)),
            }, cause_refs=tuple(cause_refs))
        all_observations.extend(observations)
    if set(row_map) != used_rows or set(period_map) != used_periods:
        raise StratboxValueError("cbr.statistics.unused_semantic_binding")
    if strict and diagnostics:
        raise StratboxValueError("cbr.statistics.unresolved_semantics")
    return tuple(all_observations), tuple(diagnostics)
