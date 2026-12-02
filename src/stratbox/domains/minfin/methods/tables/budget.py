"""minfin / methods / tables / budget."""
from stratbox.shared.errors import StratboxTypeError, StratboxValueError
from stratbox.shared.data.physical import TableEvidenceSet, WorkbookEvidence
from stratbox.domains.minfin.common.periods import normalize_period
from stratbox.domains.minfin.common.cells import _text


def _columns(sheet, settings):
    cells = {(cell.row, cell.column): cell for cell in sheet.cells}
    options = []
    for row in range(1, min(settings.max_header_rows, sheet.rows) + 1):
        columns = []
        for column in range(settings.first_period_column, sheet.columns + 1):
            raw = _text(cells.get((row, column)))
            if not raw:
                continue
            try:
                period = normalize_period(raw, settings.frequency)
            except ValueError:
                continue
            columns.append((column, raw, period))
        if len(columns) >= settings.minimum_periods:
            options.append((row, tuple(columns)))
    if not options:
        return None
    header_row, columns = max(options, key=lambda item: (len(item[1]), -item[0]))
    periods = tuple(column[2] for column in columns)
    if len(set(periods)) != len(periods) or tuple(sorted(periods)) != periods:
        raise StratboxValueError("minfin.table.periods_ambiguous")
    return header_row, columns


def extract(inputs, settings, context):
    physical = inputs["physical"]
    if not isinstance(physical, WorkbookEvidence):
        raise StratboxTypeError("minfin.table.workbook_evidence_required")
    if physical.material.source_id not in {None, settings.source_id}:
        raise StratboxValueError("minfin.table.source_mismatch")
    candidates = []
    for sheet in physical.workbook.sheets:
        context.checkpoint()
        if sheet.rows > settings.max_rows or sheet.columns > 20_000:
            raise StratboxValueError("minfin.table.geometry_unsupported")
        selected = _columns(sheet, settings)
        if selected is not None:
            candidates.append((sheet, selected))
    choice = getattr(context, "parameters", {}).get("sheet")
    if choice is not None:
        candidates = [item for item in candidates if item[0].name == choice]
    if len(candidates) != 1:
        raise StratboxValueError("minfin.table.single_reviewed_sheet_required")
    sheet, (header_row, columns) = candidates[0]
    metadata = {**physical.material.metadata, "header_row": header_row,
                "columns": columns, "selected_sheet": sheet.name,
                "sheet_inventory": tuple(item.name for item in physical.workbook.sheets)}
    tables = TableEvidenceSet((sheet,), physical.material, settings.source_id,
        str(metadata.get("issue_id", "")), physical.assessment, metadata)
    return {"tables": tables, "coverage": physical.assessment}
