"""Bounded OOXML cells with exact numeric lexemes and cached formula evidence.

This reader assigns no business meaning to headers, sheets, dates or missing
values. Formula expressions are retained as data and are never evaluated.
"""
from __future__ import annotations

from dataclasses import dataclass
from datetime import date, datetime, time, timedelta
from decimal import Decimal, InvalidOperation
from io import BytesIO
from posixpath import normpath
import re
from typing import Callable
from zipfile import ZipFile

from stratbox.core.formats.xml import parse_xml
from stratbox.core.runtime.dependencies import require_extra
from stratbox.shared.identity import ByteIdentity
from stratbox.shared.errors import StratboxError
from stratbox.core.formats.spreadsheets.workbook_input import WorkbookError, workbook_profile_stream

_NS = "{http://schemas.openxmlformats.org/spreadsheetml/2006/main}"
_REL = "{http://schemas.openxmlformats.org/officeDocument/2006/relationships}"


from stratbox.shared.data.workbook_cells import WorkbookCell, SheetCells, WorkbookCells, SelectedWorkbookCells
from stratbox.shared.data.workbook_cells import validate_sheet_cells as _validate_sheet_cells


def validate_sheet_cells(sheet, *, checkpoint=None):
    try:
        _validate_sheet_cells(sheet, checkpoint=checkpoint)
    except StratboxError as exc:
        raise WorkbookError(exc.ref, context=exc.context) from exc


def _text(element):
    if element is None:
        return ""
    # Phonetic annotations do not belong to the visible cell text.
    return "".join(node.text or "" for child in element
                   if child.tag != _NS + "rPh" for node in child.iter(_NS + "t"))


def read_workbook_cells(data: bytes, *, budget=None, checkpoint=None, _profile=None) -> WorkbookCells:
    """Read admitted physical cells through the shared seekable reader."""
    return read_workbook_cells_stream(BytesIO(data), ByteIdentity.of(data), budget=budget,
                                     checkpoint=checkpoint, _profile=_profile)


@dataclass(frozen=True, slots=True)
class WorkbookSheetSelector:
    """An authored rule for materializing sheet evidence from a complete inventory."""

    rule: str
    first_sheet: Callable[[tuple[str, ...]], str]
    related_sheets: Callable[[SheetCells, tuple[str, ...]], tuple[str, ...]]
    visible_only: bool = False


def read_workbook_cells_stream(stream, identity: ByteIdentity, *, budget=None,
                               checkpoint=None, _profile=None, progress=None,
                               selector: WorkbookSheetSelector | None = None, _probe=None) -> WorkbookCells | SelectedWorkbookCells | tuple:
    """Preserve exact numeric lexemes and cached formulas from a seekable package.

    Cell materialization remains bounded independently of the original carrier.
    Formula expressions are retained as evidence and are never executed. The
    selector runs only after package-wide admission and sees the full inventory.
    """
    profile = _profile if _profile is not None else workbook_profile_stream(
        stream, identity.size, budget=budget, checkpoint=checkpoint)
    if profile.kind not in {"xlsx", "xlsm"}:
        raise WorkbookError("workbook.cells.ooxml_required")
    require_extra("openpyxl", "excel")
    from openpyxl.styles.numbers import BUILTIN_FORMATS, is_date_format, is_timedelta_format
    from openpyxl.utils.cell import coordinate_to_tuple
    from openpyxl.utils.datetime import CALENDAR_MAC_1904, CALENDAR_WINDOWS_1900, from_excel

    stream.seek(0)
    with ZipFile(stream) as package:
        def xml(name):
            return parse_xml(package.read(name))

        workbook = xml("xl/workbook.xml")
        if workbook.tag != _NS + "workbook":
            raise WorkbookError("workbook.cells.namespace_unsupported")
        rels = {node.get("Id"): node for node in xml("xl/_rels/workbook.xml.rels")}
        strings = ()
        if "xl/sharedStrings.xml" in package.namelist():
            strings = tuple(_text(item) for item in xml("xl/sharedStrings.xml"))
        formats, styles = dict(BUILTIN_FORMATS), [("General", 0)]
        if "xl/styles.xml" in package.namelist():
            root = xml("xl/styles.xml")
            formats.update({int(node.get("numFmtId")): node.get("formatCode", "General")
                            for node in root.findall(_NS + "numFmts/" + _NS + "numFmt")})
            styles = []
            for node in root.findall(_NS + "cellXfs/" + _NS + "xf"):
                alignment = node.find(_NS + "alignment")
                styles.append((formats.get(int(node.get("numFmtId", "0")), "General"),
                               int(alignment.get("indent", "0")) if alignment is not None else 0))
            styles = styles or [("General", 0)]
        properties = workbook.find(_NS + "workbookPr")
        epoch = CALENDAR_MAC_1904 if properties is not None and properties.get("date1904") in {"1", "true"} else CALENDAR_WINDOWS_1900
        paths = {}
        declared_sheets = workbook.findall(_NS + "sheets/" + _NS + "sheet")
        for index, sheet in enumerate(declared_sheets):
            relation = rels.get(sheet.get(_REL + "id"))
            if relation is None or relation.get("TargetMode") == "External":
                raise WorkbookError("workbook.cells.sheet_relation_invalid")
            target = relation.get("Target", "")
            path = normpath(target.lstrip("/") if target.startswith("/") else "xl/" + target)
            if not path.startswith("xl/") or path not in package.namelist():
                raise WorkbookError("workbook.cells.sheet_relation_invalid")
            if relation.get("Type", "").rsplit("/", 1)[-1] != "worksheet" or path not in profile.worksheet_parts:
                raise WorkbookError("workbook.cells.sheet_kind_unsupported")
            name = sheet.get("name", "")
            if not name or len(name) > 255 or name in paths:
                raise WorkbookError("workbook.cells.sheets_invalid")
            paths[name] = index, path
        inventory = tuple(paths)
        if not inventory:
            raise WorkbookError("workbook.cells.sheets_invalid")

        if _probe is not None:
            rows, columns = _probe
            if not (1 <= rows <= 32 and 1 <= columns <= 256):
                raise ValueError('workbook.probe_bounds')
            summary, statistics = [], {}

        def read_sheet(name):
            index, path = paths[name]
            root = xml(path)
            if root.tag != _NS + "worksheet":
                raise WorkbookError("workbook.cells.sheet_kind_unsupported")
            cells, positions = [], set()
            occupied = formulas = max_row = max_col = 0
            min_row, min_col = 1_048_577, 16_385
            types = {}
            for offset, node in enumerate(root.findall(_NS + "sheetData/" + _NS + "row/" + _NS + "c")):
                coordinate = node.get("r", "")
                try:
                    row, column = coordinate_to_tuple(coordinate)
                    if (row, column) in positions or not 1 <= row <= 1_048_576 or not 1 <= column <= 16_384:
                        raise ValueError
                    if _probe is not None:
                        if checkpoint and not (offset % 4096):
                            checkpoint()
                        formula_node = node.find(_NS + 'f')
                        if (formula_node is not None or node.find(_NS + 'v') is not None
                                or node.find(_NS + 'is') is not None):
                            occupied += 1
                            formulas += int(formula_node is not None)
                            kind = node.get('t', 'n')
                            if kind not in {'n', 'inlineStr', 's', 'str', 'b', 'd', 'e'}:
                                kind = 'other'
                            types[kind] = types.get(kind, 0) + 1
                            min_row, min_col = min(min_row, row), min(min_col, column)
                            max_row, max_col = max(max_row, row), max(max_col, column)
                        if row > _probe[0] or column > _probe[1]:
                            continue
                    positions.add((row, column))
                    style_index = int(node.get("s", "0"))
                    if style_index < 0:
                        raise ValueError
                    number_format, indent = styles[style_index]
                    kind = node.get("t", "n")
                    raw_node = node.find(_NS + "v")
                    raw = raw_node.text if raw_node is not None else None
                    formula_node = node.find(_NS + "f")
                    formula = (formula_node.text or "") if formula_node is not None else None
                    attrs = tuple(sorted(formula_node.attrib.items())) if formula_node is not None else ()
                    if kind == "inlineStr":
                        value = _text(node.find(_NS + "is"))
                    elif kind in {"str", "e"} and raw_node is not None:
                        raw = raw or ""
                        value = raw
                    elif raw is None or raw == "":
                        value = None
                    elif kind == "s":
                        if not raw.isdigit():
                            raise ValueError
                        value = strings[int(raw)]
                    elif kind in {"str", "e"}:
                        value = raw
                    elif kind == "b":
                        if raw not in {"0", "1"}:
                            raise ValueError
                        value = raw == "1"
                    elif kind == "d":
                        value = datetime.fromisoformat(raw.replace("Z", "+00:00"))
                    elif kind == "n":
                        numeric = Decimal(raw)
                        if not numeric.is_finite():
                            raise ValueError
                        if is_timedelta_format(number_format):
                            value = from_excel(float(numeric), epoch, timedelta=True)
                        elif is_date_format(number_format):
                            value = from_excel(float(numeric), epoch)
                        else:
                            value = int(raw) if raw.lstrip("-+").isdigit() else numeric
                    else:
                        raise ValueError
                except (ValueError, TypeError, IndexError, KeyError, InvalidOperation, OverflowError):
                    raise WorkbookError("workbook.cells.invalid_cell") from None
                cells.append(WorkbookCell(row, column, coordinate, value, raw, kind,
                                          formula, number_format, indent, attrs))
                if budget is not None:
                    budget.checkpoint()
                if checkpoint is not None:
                    checkpoint()
            cells.sort(key=lambda cell: (cell.row, cell.column))
            rows = max((cell.row for cell in cells), default=0)
            columns = max((cell.column for cell in cells), default=0)
            if len(cells) > 5_000_000:
                raise WorkbookError("workbook.materialization_limit")
            merges = tuple(node.get("ref", "") for node in root.findall(_NS + "mergeCells/" + _NS + "mergeCell"))
            dimension = root.find(_NS + "dimension")
            extents = (*merges, *((dimension.get("ref", ""),) if dimension is not None else ()))
            for extent in extents:
                if not extent:
                    continue
                for coordinate in extent.split(":"):
                    try:
                        r, c = coordinate_to_tuple(coordinate)
                        if not 1 <= r <= 1_048_576 or not 1 <= c <= 16_384:
                            raise ValueError
                    except (ValueError, TypeError, KeyError):
                        raise WorkbookError("workbook.cells.extent_invalid") from None
                    rows, columns = max(rows, r), max(columns, c)
            if _probe is not None:
                statistics[name] = dict(occupied=occupied, formulas=formulas, cell_types=types,
                    used_bounds=(min_row, min_col, max_row, max_col) if occupied else (),
                    merge_count=len(merges), dimension=dimension.get('ref', '') if dimension is not None else '')
            value = SheetCells(name, index, rows, columns, tuple(cells), merges,
                               visibility=declared_sheets[index].get('state', 'visible'))
            validate_sheet_cells(value, checkpoint=checkpoint)
            return value
        if _probe is not None:
            for name in inventory:
                if checkpoint:
                    checkpoint()
                index, path = paths[name]
                sheet = read_sheet(name)
                node = declared_sheets[index]
                summary.append(dict(name=name, part=path, ordinal=index,
                                    visibility=node.get('state', 'visible'),
                                    relation=node.get(_REL + 'id'), rows=sheet.rows,
                                    columns=sheet.columns, merges=sheet.merged_ranges[:64],
                                    **statistics[name],
                                    anchor_types=tuple((c.coordinate, c.kind, c.number_format[:128],
                                                        c.formula is not None)
                                                       for c in sheet.cells if c.value is not None),
                                    anchors=tuple((c.coordinate, str(c.value)[:512])
                                                  for c in sheet.cells if c.value is not None)))
            return tuple(summary)
        if selector is None:
            if progress is not None:
                progress(0, len(inventory))
            sheets = []
            for name in inventory:
                sheets.append(read_sheet(name))
                if progress is not None:
                    progress(len(sheets), len(inventory))
            return WorkbookCells(tuple(sheets), identity)

        available = tuple(name for name in inventory if not getattr(selector, 'visible_only', False)
                          or declared_sheets[paths[name][0]].get('state', 'visible') == 'visible')
        first_name = selector.first_sheet(available)
        if first_name not in available:
            raise WorkbookError("workbook.cells.sheets_invalid")
        if progress is not None:
            progress(0, None)
        first = read_sheet(first_name)
        selected = set(selector.related_sheets(first, available)) | {first_name}
        if not selected <= set(available):
            raise WorkbookError("workbook.cells.sheets_invalid")
        if progress is not None:
            progress(1, len(selected))
        sheets = []
        completed = 1
        for name in inventory:
            if name == first_name:
                sheets.append(first)
            elif name in selected:
                sheets.append(read_sheet(name))
                completed += 1
                if progress is not None:
                    progress(completed, len(selected))
        return SelectedWorkbookCells(tuple(sheets), identity, inventory, selector.rule)


def probe_workbook(data, *, rows=8, columns=32, checkpoint=None):
    """Report sheet parts and bounded anchors after normal package admission.

    The structural scan still covers the package. Probes never masquerade as
    complete workbook evidence and cannot be passed to statistical readers.
    """
    identity = ByteIdentity.of(data)
    return read_workbook_cells_stream(BytesIO(data), identity, checkpoint=checkpoint,
                                      _probe=(rows, columns))
