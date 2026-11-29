"""Build a workbook for interactive use from a literal UTF-8 CSV."""

from csv import reader
from io import StringIO

from stratbox.core.formats.spreadsheets.workbook_bytes import openpyxl_bytes
from stratbox.core.limits import BudgetMeter, ExecutionBudget
from stratbox.core.runtime.dependencies import require_extra
from stratbox.shared.data.products import EncodedProduct

CSV = "text/csv"
XLSX = "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"


def spreadsheet_view(
    source: EncodedProduct, *, limits: ExecutionBudget | None = None,
) -> EncodedProduct:
    """Preserve literal fields as text cells and keep the original CSV separate."""
    if source.media_type != CSV or source.descriptor.get("encoding") not in {None, "utf-8"}:
        raise ValueError("Expected a literal UTF-8 CSV representation")
    meter = BudgetMeter(ExecutionBudget.intersect(
        limits, ExecutionBudget(input_bytes=16 * 1024**2, cells=1_000_000)
    ))
    meter.charge("input_bytes", source.identity.size)
    workbook = require_extra("openpyxl", "excel").Workbook()
    sheet = workbook.active
    for index, row in enumerate(reader(StringIO(source.data.decode("utf-8"), newline=""), strict=True), 1):
        meter.checkpoint()
        meter.charge("cells", len(row))
        if index > 1_048_576 or len(row) > 16_384 or any(len(value) > 32_767 for value in row):
            raise ValueError("CSV field exceeds the spreadsheet format")
        sheet.append(row)
        for cell in sheet[index]:
            cell.data_type = "s"
    data = openpyxl_bytes(workbook, literal_text=True, budget=meter)
    result = EncodedProduct(data, XLSX, source.lineage, {"format": "spreadsheet.literal-text"})
    meter.account_output("returned", result.identity)
    return result
