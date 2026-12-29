"""Methods rendering products."""
from stratbox.shared.errors import StratboxValueError
from collections import defaultdict
from collections.abc import Mapping
from io import StringIO
import csv
import json
from decimal import Decimal
from stratbox.core.execution.context import command_progress
from stratbox.shared.data.products import EncodedProduct, View


def _csv(rows):
    stream = StringIO(newline="")
    columns = tuple(dict.fromkeys(key for row in rows for key in row))
    writer = csv.DictWriter(stream, fieldnames=columns)
    writer.writeheader()
    writer.writerows(rows)
    return stream.getvalue().encode("utf-8")


def _pivot(rows, *, region_order=(), period_order=(), missing_display="source_token"):
    periods = period_order or sorted({str(row["period"]) for row in rows})
    subjects = tuple(region_order) or sorted({str(row["subject"]) for row in rows})
    cells = {}
    for row in rows:
        key = str(row["subject"]), str(row["period"])
        if key in cells:
            raise StratboxValueError("cbr.product_pivot_duplicate")
        cells[key] = _display_value(row, missing_display)
    return (tuple(["Subject", *periods]), *(
        tuple([subject, *(cells.get((subject, period)) for period in periods)]) for subject in subjects))


def _display_value(row, missing_display):
    value = row.get("value")
    if value is None and missing_display == "source_token" and row.get("value_status") != "blank":
        return row.get("raw_token")
    return value


def _escrow_workbook(view, checkpoint, progress):
    import pandas as pd
    from stratbox.core.formats.spreadsheets.workbook_bytes import openpyxl_bytes
    from stratbox.domains.russia.cbr.common.escrow import REVEALED_INDICATORS
    from stratbox.domains.russia.cbr.products._common import Sheet
    from stratbox.domains.russia.cbr.products.project_finance.workbook import build_escrow_workbook

    sheets = tuple(Sheet(**item) for item in view.settings["sheets"])
    periods = view.settings["period_order"]
    regions = view.settings["region_order"]
    geographic_issue = view.settings.get("geography_issue")
    missing_display = view.settings.get("missing_display", "source_token")
    cells_by_metric = {sheet.metric: {} for sheet in sheets}
    geography, period_bases = {}, defaultdict(dict)
    progress.report(phase='render_rows', unit='rows', completed=0, total=len(view.value))
    for ordinal, row in enumerate(view.value):
        if ordinal % 1024 == 0:
            checkpoint()
            progress.report(phase='render_rows', unit='rows', completed=ordinal, total=len(view.value))
        if view.settings.get("packed_columns"):
            subject, period, metric, value, kind, district, basis = row
        else:
            subject, period = str(row["subject"]), str(row.get("reporting_date", row["period"]))
            metric = row["metric"]
            value = _display_value(row, missing_display)
            dimensions = dict(row.get("dimensions", ()))
            kind, district = dimensions.get("row_kind", ""), dimensions.get("federal_district")
            basis = dimensions.get("source_period_basis")
        cells = cells_by_metric.get(metric)
        if cells is not None:
            coordinate = subject, period
            if coordinate in cells:
                raise StratboxValueError("cbr.product_pivot_duplicate")
            cells[coordinate] = value
            if metric in REVEALED_INDICATORS:
                if period_bases[metric].setdefault(period, basis) != basis:
                    raise StratboxValueError("cbr.product_pivot_duplicate")
        previous = geography.get(subject)
        if ((geographic_issue is None or geographic_issue == period)
                and (previous is None or period > previous[0])):
            geography[subject] = period, kind, district
    progress.report(phase='render_rows', unit='rows', completed=len(view.value), total=len(view.value))
    pivots = {}
    for sheet in sheets:
        checkpoint()
        cells = cells_by_metric[sheet.metric]
        pivots[sheet.metric] = pd.DataFrame(
            (tuple(cells.get((subject, period)) for period in periods) for subject in regions),
            index=pd.Index(regions, name="Регион"), columns=periods, dtype=object)
    metadata = tuple((subject, kind, district) for subject, (_, kind, district) in geography.items())
    def report_sheets(completed):
        progress.report(phase='render_sheets', unit='sheets', completed=completed, total=len(sheets))

    report_sheets(0)
    workbook = build_escrow_workbook(pivots, sheets, checkpoint=checkpoint, row_metadata=metadata,
        period_bases=period_bases, progress=report_sheets)
    try:
        progress.report(phase='render_finalize', unit='files', completed=0, total=1)
        return openpyxl_bytes(workbook, literal_text=True)
    finally:
        workbook.close()


def render(inputs, settings, context):
    view = inputs["view"]
    if not isinstance(view, View):
        raise StratboxValueError("cbr.prepared_view_required")
    fmt = context.parameters.get("format", "xlsx")
    progress = command_progress(context)
    if isinstance(view.value, Mapping) and view.value.get("kind") == "prepared_industry_issue":
        if fmt != "xlsx" or settings.kind != "industry_issue":
            raise StratboxValueError("cbr.product_industry_format_unsupported")
        from stratbox.domains.russia.cbr.methods.rendering.industry_records import issue
        return {"product": EncodedProduct(issue(view.value, context.checkpoint),
            "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
            view.lineage, source_uses=view.source_uses, assessment=view.assessment)}
    if isinstance(view.value, Mapping) and view.value.get("kind") == "prepared_industry":
        if fmt != "xlsx":
            raise StratboxValueError("cbr.product_industry_format_unsupported")
        from stratbox.domains.russia.cbr.methods.rendering.industries import render as render_industry
        data = render_industry(view.value, context.checkpoint)
        return {"product": EncodedProduct(data, "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet", view.lineage, source_uses=view.source_uses, assessment=view.assessment)}
    if isinstance(view.value, Mapping) and view.value.get("kind") == "prepared_form":
        if fmt != "xlsx":
            raise StratboxValueError("cbr.product_form_format_unsupported")
        from stratbox.domains.russia.cbr.products.reporting_forms.output import render_form_workbook
        import pandas as pd
        sheets = {name: pd.DataFrame(rows, columns=columns, dtype=object)
            for name, columns, rows in view.value["sheets"]}
        styles = context.provider('excel_styles').registry()
        data = render_form_workbook(sheets, profile=view.value["layout"], style_registry=styles)
        return {"product": EncodedProduct(data, "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet", view.lineage, source_uses=view.source_uses, assessment=view.assessment)}
    if fmt == "xlsx" and view.settings.get("kind") == "escrow":
        data = _escrow_workbook(view, context.checkpoint, progress)
        return {"product": EncodedProduct(data, "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
            view.lineage, source_uses=view.source_uses, assessment=view.assessment)}
    rows = tuple(dict(row) for row in view.value)
    if fmt == "csv":
        return {"product": EncodedProduct(_csv(rows), "text/csv", view.lineage, source_uses=view.source_uses, assessment=view.assessment)}
    if fmt in {"json", "jsonl"}:
        data = ("\n".join(json.dumps(row, ensure_ascii=False, default=str) for row in rows) if fmt == "jsonl"
            else json.dumps(rows, ensure_ascii=False, default=str)).encode()
        return {"product": EncodedProduct(data, "application/x-ndjson" if fmt == "jsonl" else "application/json", view.lineage, source_uses=view.source_uses, assessment=view.assessment)}
    if fmt != "xlsx":
        raise StratboxValueError("cbr.product_format_unsupported")
    from openpyxl import Workbook
    from openpyxl.styles import Font, PatternFill
    workbook = Workbook()
    workbook.remove(workbook.active)
    sheets = tuple(view.settings.get("sheets", ()))
    groups = defaultdict(list)
    if sheets:
        for sheet in sheets:
            selected = tuple(row for row in rows if row["metric"] == sheet["metric"])
            if selected:
                groups[(sheet["name"], sheet["title"], sheet["number_format"])].extend(selected)
    elif view.settings.get("kind") == "industries":
        order = (("debt", "rubles", "Рубли"), ("overdue_debt", "rubles", "Рубли просроч."),
            ("debt", "foreign_currency_and_precious_metals", "Валюта"),
            ("overdue_debt", "foreign_currency_and_precious_metals", "Валюта просроч."),
            ("debt", "total", "Итого"), ("overdue_debt", "total", "Итого просроч."))
        for measure, currency, name in order:
            selected = [row for row in rows if dict(row.get("dimensions", ())).get("measure") == measure
                and dict(row.get("dimensions", ())).get("currency_scope") == currency]
            if selected:
                groups[(name, name, "#,##0.##########")].extend(selected)
    else:
        for row in rows:
            name = "Office counts" if view.settings.get("kind") == "offices" else str(row.get("form") or "Statistics")
            groups[(name, name, "#,##0.##########")].append(row)
    used = set()
    progress.report(phase='render_sheets', unit='sheets', completed=0, total=len(groups))
    for completed, ((name, title, number_format), selected) in enumerate(groups.items(), 1):
        context.checkpoint()
        name = "".join(c for c in name if c not in "[]:*?/\\")[:31] or "Table"
        if name.casefold() in used:
            raise StratboxValueError("cbr.product_sheet_duplicate")
        used.add(name.casefold())
        sheet = workbook.create_sheet(name)
        sheet.cell(2, 1, title)
        content = _pivot(selected, region_order=view.settings.get("region_order", ()),
            missing_display=view.settings.get("missing_display", "source_token")) if sheets else (tuple(selected[0]), *(
            tuple(row.get(column) for column in selected[0]) for row in selected))
        for ordinal, values in enumerate(content, 4):
            for column, value in enumerate(values, 1):
                if isinstance(value, (tuple, list, Mapping)):
                    value = json.dumps(value, ensure_ascii=False,
                        default=lambda item: dict(item) if isinstance(item, Mapping) else str(item))
                if view.settings.get("kind") in {"statistics", "offices"} and isinstance(value, Decimal):
                    value = str(value)
                cell = sheet.cell(ordinal, column, value)
                if ordinal == 4:
                    cell.font = Font(bold=True)
                    cell.fill = PatternFill("solid", fgColor="BDD7EE")
                elif column > 1:
                    cell.number_format = number_format
        sheet.freeze_panes = "B5"
        sheet.sheet_view.showGridLines = False
        progress.report(phase='render_sheets', unit='sheets', completed=completed, total=len(groups))
    if not workbook.worksheets:
        raise StratboxValueError("cbr.product_no_sheets")
    from stratbox.core.formats.spreadsheets.workbook_bytes import openpyxl_bytes
    try:
        progress.report(phase='render_finalize', unit='files', completed=0, total=1)
        data = openpyxl_bytes(workbook, literal_text=True)
    finally:
        workbook.close()
    return {"product": EncodedProduct(data,
        "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet", view.lineage, source_uses=view.source_uses, assessment=view.assessment)}
