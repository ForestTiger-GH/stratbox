"""Locate a single fiscal matrix from its calendar, title and line anchors."""
from datetime import date
import re

from stratbox.shared.errors import StratboxTypeError, StratboxValueError
from stratbox.shared.data.physical import TableEvidenceSet, WorkbookEvidence
from stratbox.domains.russia.minfin.common.periods import normalize_period
from stratbox.domains.russia.minfin.common.cells import _text
from stratbox.domains.russia.minfin.statistics.layouts import normalized

_ANNEX = {'minfin.fedbud': '3', 'minfin.conbud': '8', 'minfin.subbud': '6'}
_FREQ = {'monthly': '3', 'quarterly': '2', 'annual': '1'}


def _title_valid(title, settings):
    annex = re.findall(r'приложение\s*(\d+)\.(\d+)', title)
    expected = (_ANNEX.get(settings.family_id), _FREQ[settings.frequency])
    if annex and set(annex) != {expected}:
        return False
    markers = {'minfin.fedbud': 'исполнении федерального бюджета',
               'minfin.conbud': 'исполнении консолидированного бюджета',
               'minfin.subbud': 'исполнении консолидированных бюджетов субъектов',
               'minfin.nwf': 'фонд национального благосостояния'}
    if any(v in title and k != settings.family_id for k, v in markers.items()):
        return False
    if 'млн' in title or 'тыс.' in title:
        return False
    if annex or 'исполнении' in title or markers['minfin.nwf'] in title:
        return markers[settings.family_id] in title and bool(re.search(r'млрд\.?\s*руб', title))
    return True


def _header(cell, frequency):
    """Distinguish a month label encoded as an Excel date from a published day."""
    if cell is not None and frequency == 'monthly' and isinstance(cell.value, date):
        fmt = re.sub(r'\[[^]]*\]|"[^"]*"|\\.', '', cell.number_format.casefold())
        if 'y' in fmt and 'm' in fmt and 'd' not in fmt:
            return cell.value.strftime('%Y-%m')
    return _text(cell)


def _columns(sheet, settings, rules):
    cells = {(cell.row, cell.column): cell for cell in sheet.cells}
    labels = {normalized(rule.label) for rule in rules}
    # Locate the first rows with recognised numeric codes and source labels.
    anchors = [(r, c) for (r, c), cell in cells.items()
               if r <= settings.max_header_rows + 16 and c <= 12
               and re.fullmatch(r'\d+(?:\.\d+)*\.?', _text(cell))
               and normalized(_text(cells.get((r, c + 1)))) in labels]
    if not anchors:
        return None
    offsets = {c for _, c in anchors}
    if len(offsets) != 1:
        raise StratboxValueError("minfin.table.geometry_unsupported")
    code = offsets.pop()
    first = code + 2
    options = []
    for row in range(1, min(settings.max_header_rows + 1, min(r for r, _ in anchors))):
        columns = []
        for column in range(first, sheet.columns + 1):
            raw = _header(cells.get((row, column)), settings.frequency)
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
    if len(options) != 1:
        raise StratboxValueError("minfin.table.periods_ambiguous")
    header, columns = options[0]
    title = normalized(" ".join(_text(cell) for (r, _), cell in cells.items() if r < header))
    if not _title_valid(title, settings):
        return None
    periods = tuple(column[2] for column in columns)
    last = first + len(columns) - 1
    if (tuple(sorted(set(periods))) != periods
            or columns[0][0] != first or columns[-1][0] != last
            or any(c > last and r == header and _text(cell) for (r, c), cell in cells.items())):
        raise StratboxValueError("minfin.table.periods_ambiguous")
    return header, columns, code


def extract(inputs, settings, context):
    physical = inputs["physical"]
    if not isinstance(physical, WorkbookEvidence):
        raise StratboxTypeError("minfin.table.workbook_evidence_required")
    if (physical.material.source_id not in {None, settings.source_id}
            or physical.material.identity != physical.workbook.identity):
        raise StratboxValueError("minfin.table.source_mismatch")
    candidates = []
    for sheet in physical.workbook.sheets:
        context.checkpoint()
        if sheet.visibility != 'visible':
            continue
        if sheet.rows > settings.max_rows or sheet.columns > 20_000:
            raise StratboxValueError("minfin.table.geometry_unsupported")
        selected = _columns(sheet, settings, context.parameters.get("row_rules", settings.rows))
        if selected is not None:
            candidates.append((sheet, selected))
    choice = getattr(context, "parameters", {}).get("sheet")
    if choice is not None:
        candidates = [item for item in candidates if item[0].name == choice]
    if len(candidates) != 1:
        raise StratboxValueError("minfin.table.single_reviewed_sheet_required")
    sheet, (header_row, columns, code_column) = candidates[0]
    metadata = {**physical.material.metadata, "header_row": header_row,
                "code_column": code_column, "columns": columns, "selected_sheet": sheet.name,
                "sheet_inventory": tuple(item.name for item in physical.workbook.sheets)}
    tables = TableEvidenceSet((sheet,), physical.material, settings.source_id,
        str(metadata.get("issue_id", "")), physical.assessment, metadata)
    return {"tables": tables, "coverage": physical.assessment}
