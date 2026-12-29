"""rosstat / methods / interpretation / regional industry."""
from __future__ import annotations
from stratbox.shared.errors import StratboxValueError
from calendar import monthrange
from datetime import date
from decimal import Decimal
import re
from stratbox.shared.data.coverage import SnapshotCoverage
from stratbox.domains.russia.rosstat.common.tables import SourceTable, SourceValue, SectionEvidence
from stratbox.domains.russia.rosstat.common.cells import raw_token
from stratbox.domains.russia.rosstat.common.tokens import cell_token
from stratbox.domains.russia.rosstat.common.cells import _cells
from stratbox.domains.russia.rosstat.common.cells import _lineage
from stratbox.domains.russia.rosstat.common.cells import _text


INDUSTRY_EDITIONS = frozenset(("2026-06", "2026-08"))

_MONTHS = ("январь", "февраль", "март", "апрель", "май", "июнь", "июль", "август", "сентябрь", "октябрь", "ноябрь", "декабрь")


_INDEX_SHEETS = (
    (" к соотв. месяцу", "В % к соответствующему месяцу предыдущего года", "year_on_year_index", "monthly", "same_month_previous_year"),
    ("к соотв. периоду", "В % к соответствующему периоду предыдущего года", "year_on_year_index", "ytd", "same_year_to_date_previous_year"),
    ("к пред. месяцу", "В % к предыдущему месяцу", "previous_period_index", "monthly", "previous_month"),
)


def extract_regional_industrial_indices(workbook, *, selected_rows=(), selected_years=(), checkpoint=None):
    """Interpret the reviewed three-sheet regional industrial index workbook."""
    if workbook.series_id not in {"rosstat.socioeconomic_regions", "rosstat.socioeconomic_regions.industrial_production"}:
        raise StratboxValueError("rosstat.regional_series_mismatch")
    if workbook.issue_id not in INDUSTRY_EDITIONS:
        raise StratboxValueError("rosstat.regional_index_edition_unsupported")
    if tuple(sheet.name for sheet in workbook.sheets) != tuple(item[0] for item in _INDEX_SHEETS):
        raise StratboxValueError("rosstat.regional_index_sheets_unreviewed")
    for selection in (selected_rows, selected_years):
        if not isinstance(selection, tuple) or len(set(selection)) != len(selection) or any(type(value) is not int for value in selection):
            raise StratboxValueError("rosstat.regional_index_selection_invalid")
    values, sections, diagnostics = [], [], []
    for ordinal, (sheet, (name, basis, measure, frequency, comparison)) in enumerate(zip(workbook.sheets, _INDEX_SHEETS)):
        cells = _cells(sheet)
        title = _text(cells.get((1, 1)))
        if ((ordinal == 0 and title != "Индекс промышленного производства1")
                or (ordinal > 0 and title != "продолжение")):
            raise StratboxValueError("rosstat.regional_index_title_unreviewed")
        if _text(cells.get((2, 1))) != basis:
            raise StratboxValueError("rosstat.regional_index_basis_unreviewed")
        notes = tuple(_text(cell) for (row, column), cell in cells.items() if column == 1 and row > 100 and _text(cell))
        periods = []
        year = None
        for column in range(2, sheet.columns + 1):
            value = _text(cells.get((3, column)))
            if value:
                match = re.fullmatch(r"(\d{4}) год", value)
                if match is None:
                    raise StratboxValueError("rosstat.regional_index_year_unreviewed")
                year = int(match[1])
            if year is None or not 2016 <= year <= 2026:
                raise StratboxValueError("rosstat.regional_index_year_unreviewed")
            month = (column - 2) % 12 + 1
            literal = _text(cells.get((4, column)))
            expected = _MONTHS[month - 1] if frequency == "monthly" or month == 1 else "январь-" + _MONTHS[month - 1]
            if literal != expected:
                raise StratboxValueError("rosstat.regional_index_period_unreviewed")
            if not selected_years or year in selected_years:
                periods.append((column, year, month, literal))
        if selected_years and set(selected_years) - {year for _, year, _, _ in periods}:
            raise StratboxValueError("rosstat.regional_index_year_missing")
        rows = selected_rows or tuple(range(5, 101))
        if any(not 5 <= row <= 100 for row in rows):
            raise StratboxValueError("rosstat.regional_index_row_unreviewed")
        if checkpoint is not None:
            checkpoint()
        for row in rows:
            if checkpoint is not None:
                checkpoint()
            literal_label = _text(cells.get((row, 1)))
            if not literal_label:
                raise StratboxValueError("rosstat.regional_index_geography_missing")
            label = re.sub(r"[12]$", "", literal_label).strip()
            for column, year, month, literal in periods:
                cell = cells.get((row, column))
                token = cell_token(cell)
                raw = token.raw
                value, status, footnotes = token.qualified('percent')
                if status == "unparsed":
                    diagnostics.append("rosstat.regional_index.unparsed:" + sheet.name + ":" + str(row) + ":" + str(column))
                start = date(year, 1 if frequency == "ytd" else month, 1)
                end = date(year, month, monthrange(year, month)[1])
                dimensions = (("comparison_basis", comparison), ("geography_edition", "rosstat.regional-industrial.2026"),
                    ("source_geography_label", literal_label), ("source_period_label", literal))
                values.append(SourceValue("industrial_production", "Industrial production index", measure, frequency,
                    start, end, end, value, status, raw, basis, "percent", Decimal(1), "index",
                    "rosstat.region.label", label, sheet.name + "!" + (cell.coordinate if cell else "R" + str(row) + "C" + str(column)),
                    sheet.name, row, column, (*footnotes, *notes), dimensions, "publisher.regional-industrial." + label,
                    "interval", cell.kind if cell else "absent", cell.number_format if cell else "General", cell.formula if cell else None,
                    str(year), literal))
        sections.append(SectionEvidence("industrial_production", measure, sheet.name, 1, 2, 5, 100, title,
            tuple(period[3] for period in periods), basis, notes))
    if not values:
        raise StratboxValueError("rosstat.regional_index_values_required")
    coverage = "complete" if not diagnostics and (workbook.coverage.status == "complete" or selected_rows and selected_years) else "partial"
    return SourceTable(workbook.series_id, workbook.issue_id, workbook.asset_id,
        workbook.source_identity, workbook.identity, "rosstat.regional.industrial_indices", tuple(values), tuple(sections), (),
        _lineage(workbook), SnapshotCoverage(coverage,
            "Reviewed three-sheet industrial index layout; monthly and YTD bases remain distinct; source labels retain publisher geography."), tuple(diagnostics))
