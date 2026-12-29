"""rosstat / methods / rendering / monthly."""
from __future__ import annotations
from stratbox.shared.errors import StratboxValueError
from datetime import date, timedelta
from stratbox.shared.data.products import EncodedProduct, View
from stratbox.shared.data.codecs.identity import fingerprint
from stratbox.domains.russia.rosstat.common.kep2 import KEP2_INDICATORS, KEP2_MEASURES
from stratbox.domains.russia.rosstat.common.monthly import _settings


def render_monthly(inputs, settings, context):
    """Render one logical monthly selection through its admitted profile."""
    from stratbox.shared.data.configuration import parameter
    format = parameter(context.parameters, settings, 'format', 'csv')
    view = inputs['view']
    if not isinstance(view, View) or view.settings.get('view_id') != 'rosstat.kep2.monthly':
        raise StratboxValueError('rosstat.kep2.monthly_view_required')
    if format == 'xlsx':
        return render_monthly_workbook(inputs, settings, context)
    if format == 'csv':
        from stratbox.core.commands.products import product_render
        return product_render(inputs, {'format': 'csv'}, context)
    raise StratboxValueError('rosstat.kep2.format_unsupported')


def render_monthly_workbook(inputs, settings, context):
    view = inputs["view"]
    if not isinstance(view, View) or view.settings.get("view_id") != "rosstat.kep2.monthly":
        raise StratboxValueError("rosstat.kep2.monthly_view_required")
    from stratbox.core.runtime.dependencies import require_extra
    from stratbox.core.formats.spreadsheets.workbook_bytes import openpyxl_bytes, set_cell_value
    openpyxl = require_extra("openpyxl", "excel")
    from openpyxl.styles import Alignment, Font, PatternFill
    from openpyxl.utils import get_column_letter
    dataset = view.value
    layout = _settings(view.settings)
    index, dates, reported_dates = {}, set(), set()
    selected_indicators = set(view.settings.get("requested_indicators", ()))
    selected_measures = set(view.settings.get("requested_measures", ()))
    for row in dataset.rows:
        context.checkpoint()
        display = row["display_date"]
        end = row["period_end"]
        display = date.fromisoformat(display) if isinstance(display, str) else display
        end = date.fromisoformat(end) if isinstance(end, str) else end
        if row["frequency"] != "monthly" or display != end + timedelta(days=1):
            raise StratboxValueError("rosstat.kep2.display_date_invalid")
        key = row["indicator_id"], row["measure"], display
        if key in index:
            raise StratboxValueError("rosstat.kep2.product_duplicate_cell")
        index[key] = row
        selected_indicators.add(row["indicator_id"])
        selected_measures.add(row["measure"])
        if layout.include_empty_periods or row["value"] is not None:
            dates.add(display)
        if layout.include_metadata and row["value"] is not None:
            start = row["period_start"]
            reported_dates.add(date.fromisoformat(start) if isinstance(start, str) else start)
    periods = tuple(sorted(dates))
    if not periods:
        raise StratboxValueError("rosstat.kep2.product_empty")
    book = openpyxl.Workbook()
    try:
        sheet = book.active
        sheet.title = layout.sheet_name
        sheet.sheet_view.showGridLines = False
        titles = tuple((text, bold) for text, bold in ((layout.title, True), (layout.subtitle, False))
                       if text is not None)
        for row, (text, bold) in enumerate(titles, layout.header_row - len(titles)):
            sheet.cell(row, 1, text).font = Font(bold=bold, size=13 if bold else 11)
        sheet.column_dimensions["A"].width = 45
        sheet.column_dimensions["B"].width = 28
        headings = tuple(period.isoformat() for period in periods) if layout.date_cells == "iso" else periods
        for column, value in enumerate((*layout.headers, *headings), 1):
            cell = sheet.cell(layout.header_row, column, value)
            cell.font = Font(bold=True)
            cell.fill = PatternFill("solid", fgColor="DAE3F3")
            if column > 2:
                cell.number_format = layout.date_format
                sheet.column_dimensions[get_column_letter(column)].width = 13
        ordinal = layout.header_row + 1
        for measure, label, _ in KEP2_MEASURES:
            if measure not in selected_measures:
                continue
            for indicator in KEP2_INDICATORS:
                if indicator.id not in selected_indicators:
                    continue
                sheet.cell(ordinal, 1, indicator.label).alignment = Alignment(wrap_text=True)
                sheet.cell(ordinal, 2, label)
                for column, period in enumerate(periods, 3):
                    observed = index.get((indicator.id, measure, period), {})
                    value = observed.get("value")
                    if value is None and layout.missing_display == "source_token":
                        value = observed.get("raw_token")
                    cell = set_cell_value(sheet.cell(ordinal, column), value)
                    cell.number_format = layout.number_format
                ordinal += 1
            ordinal += 1
        sheet.freeze_panes = layout.freeze_panes or "C" + str(layout.header_row + 1)
        sheet.auto_filter.ref = f"A{layout.header_row}:{sheet.cell(max(layout.header_row, ordinal - 2), len(periods) + 2).coordinate}"
        if layout.include_evidence:
            evidence = book.create_sheet("Evidence")
            names = ("indicator_id", "measure", "issue_id", "period_start", "period_end", "display_date",
                "value", "value_status", "unit", "scale", "unit_literal", "dimensions", "raw_token", "footnotes",
                "number_format", "formula", "source_kind", "source_sheet", "source_row", "source_column",
                "source_year_literal", "period_label_literal", "evidence_ref")
            evidence.append(names)
            for row in dataset.rows:
                context.checkpoint()
                evidence.append(tuple(str(row.get(name)) if row.get(name) is not None else None for name in names))
            evidence.freeze_panes = "A2"
            evidence.auto_filter.ref = evidence.dimensions
        if layout.include_metadata:
            metadata = book.create_sheet("Metadata")
            metadata.append(("source_id", dataset.source_id))
            metadata.append(("issue_id", dataset.issue_id))
            if reported_dates:
                metadata.append(("first_reported_month", min(reported_dates).isoformat()))
                metadata.append(("last_reported_month", max(reported_dates).isoformat()))
            metadata.append(("dataset_identity", dataset.identity))
            metadata.append(("coverage", dataset.assessment.status))
            metadata.append(("scope", "Explicit monthly subset of reviewed source indicators; native index bases preserved."))
            metadata.append(("settings_identity", fingerprint(layout)))
        data = openpyxl_bytes(book, literal_text=True)
    finally:
        book.close()
    return {"product": EncodedProduct(data,
        "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet", view.lineage,
        {"view_id": "rosstat.kep2.monthly", "source_basis": dataset.identity,
         "settings_identity": fingerprint(layout)}, source_uses=view.source_uses, assessment=view.assessment)}
