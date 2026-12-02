"""rosstat / common / cells."""
from __future__ import annotations
from stratbox.shared.evidence import UsedInputReceipt


def _cells(sheet):
    return {(cell.row, cell.column): cell for cell in sheet.cells}


def _text(cell):
    return str(cell.value or "").strip() if cell is not None else ""


def _lineage(workbook):
    return (*workbook.lineage, UsedInputReceipt("physical_workbook", workbook.identity, "application/vnd.stratbox.dataset", "inline"))
