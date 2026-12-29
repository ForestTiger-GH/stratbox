"""rosstat / methods / interpretation / population."""
from __future__ import annotations
from stratbox.shared.errors import StratboxValueError
from datetime import date
from decimal import Decimal
import re
from stratbox.shared.data.coverage import SnapshotCoverage
from stratbox.shared.identity import canonical_manifest_bytes
from stratbox.domains.russia.rosstat.common.tables import SourceTable, SourceValue, RowDecision, SectionEvidence
from stratbox.domains.russia.rosstat.common.cells import raw_token
from stratbox.domains.russia.rosstat.common.tokens import cell_token
from stratbox.domains.russia.rosstat.common.cells import _cells
from stratbox.domains.russia.rosstat.common.cells import _lineage
from stratbox.domains.russia.rosstat.common.cells import _text


from stratbox.domains.russia.rosstat.common.population.editions import BULLETIN, LAYOUTS

# The standard table path and the grouped record path share one edition registry.
POPULATION_EDITIONS = {
    int(year): (layout.sheet, layout.first, 2 if layout.codes else 1,
                (3, 4, 5) if layout.codes else (2, 3, 4), 1 if layout.codes else None)
    for (target, year), layout in LAYOUTS.items() if target == BULLETIN and not layout.members
}


def extract_population(workbook, *, selected_rows=(), checkpoint=None):
    """Read the three actual annual bulletin layouts under their native edition."""
    if workbook.series_id != "rosstat.population_municipalities":
        raise StratboxValueError("rosstat.population_series_mismatch")
    title = next((sheet for sheet in workbook.sheets if sheet.name == "Титул"), None)
    if title is None:
        raise StratboxValueError("rosstat.population_title_missing")
    label = _text(_cells(title).get((14, 2)))
    match = re.fullmatch(r"НА 1 ЯНВАРЯ\s+(\d{4}) года", label)
    if match is None or int(match[1]) not in POPULATION_EDITIONS:
        raise StratboxValueError("rosstat.population_layout_unsupported")
    year = int(match[1])
    if workbook.issue_id != str(year):
        raise StratboxValueError("rosstat.population_issue_date_mismatch")
    name, first_row, label_column, columns, code_column = POPULATION_EDITIONS[year]
    sheet = next((sheet for sheet in workbook.sheets if sheet.name == name), None)
    if sheet is None:
        raise StratboxValueError("rosstat.population_table_missing")
    cells = _cells(sheet)
    title_row, title_column = (3, 2) if year == 2024 else (4, 1)
    if _text(cells.get((title_row, title_column))) != "ПО МУНИЦИПАЛЬНЫМ ОБРАЗОВАНИЯМ на 1 января " + str(year) + " года":
        raise StratboxValueError("rosstat.population_stock_date_unreviewed")
    header = 6 if year == 2024 else 7
    if tuple(_text(cells.get((header, column))) for column in columns) != ("население", "городское", "сельское"):
        raise StratboxValueError("rosstat.population_columns_unreviewed")
    if _text(cells.get((header + 1, columns[0]))) != "(человек)":
        raise StratboxValueError("rosstat.population_units_unreviewed")
    if year == 2024 and (_text(cells.get((6, 1))), _text(cells.get((7, 1)))) != ("Коды территорий", "ТЕРСОН-МО"):
        raise StratboxValueError("rosstat.population_code_system_unreviewed")
    if (not isinstance(selected_rows, tuple) or len(set(selected_rows)) != len(selected_rows)
            or any(type(row) is not int or not first_row <= row <= sheet.rows for row in selected_rows)):
        raise StratboxValueError("rosstat.population_selection_invalid")
    rows = selected_rows or tuple(sorted({row for row, column in cells if column == label_column and row >= first_row}))
    if checkpoint is not None:
        checkpoint()
    values, decisions, diagnostics = [], [], []
    edition = "rosstat.population." + str(year)
    for row in rows:
        if checkpoint is not None:
            checkpoint()
        literal = _text(cells.get((row, label_column)))
        if not literal:
            if selected_rows:
                raise StratboxValueError("rosstat.population_selected_row_missing")
            continue
        source_cells = {str(column): raw_token(cells.get((row, column))) for column in (label_column, *columns, *((code_column,) if code_column else ()))}
        code = raw_token(cells.get((row, code_column))) if code_column else None
        # Row membership remains part of source-native identity: actual 2024
        # originals contain repeated/annotated TERSON-MO codes.
        namespace = "rosstat.terson-mo" if code_column else "rosstat.population.row"
        identifier = code or (str(year) + ":" + str(row))
        scope = "publisher.population." + str(year) + ".row." + str(row)
        dimensions = (("geography_edition", edition), ("source_geography_label", literal),
            ("source_geography_code", code or ""), ("source_row", str(row)))
        for column, category in zip(columns, ("total", "urban", "rural")):
            cell = cells.get((row, column))
            token = cell_token(cell)
            raw = token.raw
            value, status, footnotes = token.qualified('person')
            if token.status == 'reported' and status == 'unparsed':
                raise StratboxValueError("rosstat.population_count_invalid")
            if status == "unparsed":
                diagnostics.append("rosstat.population.unparsed:" + str(row) + ":" + str(column))
            if value is not None and (value < 0 or value != value.to_integral_value()):
                raise StratboxValueError("rosstat.population_count_invalid")
            values.append(SourceValue("population", "Permanent population", category, "annual",
                date(year, 1, 1), date(year, 1, 1), date(year, 1, 1), value, status, raw,
                "(человек)", "person", Decimal(1), "count", namespace, identifier,
                sheet.name + "!" + (cell.coordinate if cell else "R" + str(row) + "C" + str(column)),
                sheet.name, row, column, footnotes, dimensions, scope, "as_of",
                cell.kind if cell else "absent", cell.number_format if cell else "General", cell.formula if cell else None,
                str(year), label))
        decisions.append(RowDecision("population", "total_urban_rural", sheet.name, row, year, True,
            "explicit_source_rows" if selected_rows else "published_population_row", canonical_manifest_bytes(source_cells).decode()))
    if not values:
        raise StratboxValueError("rosstat.population_values_required")
    if selected_rows and len(decisions) != len(selected_rows):
        raise StratboxValueError("rosstat.population_selection_incomplete")
    coverage = "complete" if not diagnostics and (selected_rows or workbook.coverage.status == "complete") else "partial"
    publisher_notes = tuple(_text(cell) for source_sheet in workbook.sheets if source_sheet.name == "Предисловие"
        for cell in source_sheet.cells if cell.value is not None and cell.row >= 4)
    section = SectionEvidence("population", "total_urban_rural", sheet.name, title_row, None, first_row, sheet.rows,
        label, tuple(_text(cells.get((header, column))) for column in columns), "(человек)",
        (*publisher_notes, "Nested publisher territorial rows are separate source facts; totals and descendants must not be summed together.",
         "TERSON-MO codes and names-only editions require an explicit reviewed crosswalk for canonical municipal geography."))
    return SourceTable(workbook.series_id, workbook.issue_id, workbook.asset_id,
        workbook.source_identity, workbook.identity, "rosstat.population.bulletin", tuple(values), (section,),
        tuple(decisions), _lineage(workbook), SnapshotCoverage(coverage,
            "Exact total, urban and rural stock counts from the explicitly selected source rows; territorial edition " + edition + "."), tuple(diagnostics))
