"""Streaming, closed-package checks for published statistical workbooks."""
from datetime import date
from decimal import Decimal
from math import isfinite
import re
from xml.etree import ElementTree as ET

from .excel_layout import BACK, DATE_FORMAT, DECIMAL, INTEGER, exact_integer, target
from .regional_mart.contracts import TOC

# Only the contents sheet may carry external report relationships.
_XML = '{http://schemas.openxmlformats.org/spreadsheetml/2006/main}'
_REL = '{http://schemas.openxmlformats.org/officeDocument/2006/relationships}id'
_FIXED = {'[Content_Types].xml', '_rels/.rels', 'xl/_rels/workbook.xml.rels',
          'xl/workbook.xml', 'xl/styles.xml', 'xl/theme/theme1.xml', 'docProps/core.xml', 'docProps/app.xml'}
_CELL, _VALUE, _INLINE, _TEXT = (_XML + name for name in ('c', 'v', 'is', 't'))
_ROW, _LINK, _PANE, _FORMULA = (_XML + name for name in ('row', 'hyperlink', 'pane', 'f'))


_REPORTS = 'xl/worksheets/_rels/sheet1.xml.rels'


def report_links(archive):
    rels = ET.fromstring(archive.read(_REPORTS))
    links = {}
    for rel in rels:
        key, url = rel.get('Id'), rel.get('Target', '')
        if (not key or key in links or rel.get('TargetMode') != 'External'
                or rel.get('Type') != _REL[1:].split('}')[0] + '/hyperlink' or not url.startswith('https://')):
            raise ValueError('Invalid report relationship.')
        links[key] = url
    return links


_XDR = '{http://schemas.openxmlformats.org/drawingml/2006/spreadsheetDrawing}'
_A = '{http://schemas.openxmlformats.org/drawingml/2006/main}'
_REL_BASE = _REL[1:].split('}')[0] + '/'


def _drawing_parts(index):
    return (f'xl/worksheets/_rels/sheet{index+1}.xml.rels', f'xl/drawings/drawing{index}.xml',
            f'xl/drawings/_rels/drawing{index}.xml.rels')


def _relationship(archive, path, kind, expected):
    rels = ET.fromstring(archive.read(path))
    if (len(rels) != 1 or rels[0].get('Id') != 'rId1' or rels[0].get('Type') != _REL_BASE + kind
            or rels[0].get('Target') != expected or rels[0].get('TargetMode', 'Internal') != 'Internal'):
        raise ValueError(f'Unexpected drawing relationship in {path}.')


def _button(archive, index):
    source, part, urls = _drawing_parts(index)
    _relationship(archive, source, 'drawing', f'../drawings/drawing{index}.xml')
    _relationship(archive, urls, 'hyperlink', '#' + target(TOC, 'A1'))
    drawing = ET.fromstring(archive.read(part))
    if (drawing.tag != _XDR + 'wsDr' or len(drawing) != 1 or drawing[0].tag != _XDR + 'twoCellAnchor'
            or drawing[0].get('editAs', 'twoCell') != 'twoCell'
            or [e.tag for e in drawing[0]] != [_XDR + t for t in ('from', 'to', 'sp', 'clientData')]):
        raise ValueError(f'Unexpected XLSX drawing in {part}.')
    start, end, shape, _ = drawing[0]
    for corner, col, line in ((start, '1', '0'), (end, '2', '1')):
        if [(e.tag, e.text) for e in corner] != [
                (_XDR + 'col', col), (_XDR + 'colOff', '0'), (_XDR + 'row', line), (_XDR + 'rowOff', '0')]:
            raise ValueError(f'Button outside B1 in {part}.')
    fill = shape.find(f'{_XDR}spPr/{_A}solidFill/{_A}srgbClr')
    rect = shape.find(f'{_XDR}spPr/{_A}prstGeom')
    if (shape.get('macro') or shape.get('textlink') or rect is None or rect.get('prst') != 'rect'
            or fill is None or fill.get('val') != 'FFEA00'
            or [e.text for e in shape.iter(_A + 't')] != [BACK]
            or [(e.tag, e.get(_REL)) for e in drawing.iter() if _REL in e.attrib] != [(_A + 'hlinkClick', 'rId1')]):
        raise ValueError(f'Invalid index button in {part}.')


def inspect_layout(archive, names, *, reports=None, limit=512 * 1024**2):
    expected = _FIXED | {f'xl/worksheets/sheet{i}.xml' for i in range(1, len(names) + 1)}
    if reports is not None:
        expected.add(_REPORTS)
    for i in range(1, len(names)):
        expected.update(_drawing_parts(i))
    entries = archive.infolist()
    if len(entries) != len(expected) or set(archive.namelist()) != expected:
        raise ValueError('Unexpected XLSX package members.')
    if (sum(entry.file_size for entry in entries) > limit
            or any(entry.file_size > (2 if entry.filename in _FIXED else 32) * 1024**2 for entry in entries)):
        raise ValueError('Expanded XLSX exceeds the regional workbook budget.')
    for i in range(1, len(names)):
        _button(archive, i)
    if reports is not None and sorted(report_links(archive).values()) != sorted(reports):
        raise ValueError('Report destinations differ from the regional catalogue.')
    metadata = {path: ET.fromstring(archive.read(path)) for path in _FIXED}
    workbook = metadata['xl/workbook.xml']
    properties = workbook.find(_XML + 'workbookPr')
    if properties is not None and properties.get('date1904', '0') not in ('0', 'false'):
        raise ValueError('Unexpected XLSX date system.')
    rels = metadata['xl/_rels/workbook.xml.rels']
    if any(rel.get('TargetMode') == 'External' for rel in (*rels, *metadata['_rels/.rels'])):
        raise ValueError('External XLSX relationship.')
    targets = {rel.get('Id'): rel.get('Target') for rel in rels}
    items = workbook.findall(f'{_XML}sheets/{_XML}sheet')
    if len(items) != len(names) or len(targets) != len(rels) or any(
            item.get('name') != name or item.get('state', 'visible') != 'visible'
            or targets.get(item.get(_REL)) != f'worksheets/sheet{i}.xml'
            for i, (item, name) in enumerate(zip(items, names), 1)):
        raise ValueError('XLSX sheet identity or order differs from the regional profile.')
    styles = metadata['xl/styles.xml']

    codes = {fmt.get('numFmtId'): fmt.get('formatCode') for fmt in styles.findall(f'{_XML}numFmts/{_XML}numFmt')}
    fills = [f.find(f'{_XML}patternFill/{_XML}fgColor') for f in styles.find(_XML + 'fills')]
    result = {}
    for i, style in enumerate(styles.findall(f'{_XML}cellXfs/{_XML}xf')):
        alignment = style.find(_XML + 'alignment')
        if alignment is not None and any(alignment.get(flag, '0') not in ('0', 'false')
                                         for flag in ('wrapText', 'shrinkToFit')):
            raise ValueError('Workbook cells must use single lines and fixed font sizes.')
        fill = fills[int(style.get('fillId', '0'))]
        result[str(i)] = (codes.get(style.get('numFmtId')), fill.get('rgb') if fill is not None else None)
    return result


def _matches(cell, target, date_styles):
    if len(cell) != 1:
        return False
    value = cell[0]
    if (digits := exact_integer(target)) is not None:
        target = digits
    if isinstance(target, str):
        if '\r' in target or '\n' in target:
            return False
        literal = re.sub(r'_(x[0-9a-fA-F]{4}_)', r'_x005F_\1', target) if '_x' in target else target
        return (cell.get('t') == 'inlineStr' and value.tag == _INLINE and len(value) == 1
                and value[0].tag == _TEXT and value[0].text == literal)
    if value.tag != _VALUE or cell.get('t', 'n') != 'n':
        return False
    is_date = cell.get('s') in date_styles
    if isinstance(target, date):
        return is_date and value.text == str((target - date(1899, 12, 30)).days)
    if type(target) is int or isinstance(target, Decimal) and target == target.to_integral_value():
        literal = '-0' if not target and str(target).startswith('-') else str(int(target))
        return not is_date and (value.text or '') == literal
    # Fractional observations retain their exact decimal in the evidence ledger.
    return (not is_date and type(target) in (Decimal, int, float) and isfinite(float(target))
            and (value.text or '').upper() == format(float(target), '.16G'))


def _height_matches(points, actual):
    # XlsxWriter can serialize the point value or its nearest whole pixel at 96 dpi.
    # An integral 48 px button still requires exactly 36 pt.
    pixels = (4 * points + 1) // 3
    return actual in (str(points), format(pixels * 0.75, 'g'))


def verify_sheet(stream, name, rows, columns, formats, checkpoint, reports, pane, *, date_format=DATE_FORMAT):
    home = name == TOC
    offset = int(not home)
    row_no = 0
    links, merges = {}, set()
    panes, hidden, outlines, drawings = [], [], [], []
    dates = {key for key, (code, _) in formats.items() if code == date_format}
    for _, element in ET.iterparse(stream):
        tag = element.tag
        if tag == _ROW:
            checkpoint()
            row_no += 1
            expected = next(rows, None)
            if (expected is None or element.get('r') != str(row_no)
                    or element.get('hidden', '0') != str(int(home and expected.detail))
                    or element.get('outlineLevel', '0') != str(int(expected.detail))
                    or element.get('collapsed', '0') != str(int(home and expected.band))
                    or not _height_matches(expected.height, element.get('ht'))):
                raise ValueError(f'Unexpected row in {name} at {row_no}.')
            if expected.link:
                links[f'{columns[offset]}{row_no}'] = expected.link
            if expected.report:
                links[f'D{row_no}'] = expected.report
            for col, destination in expected.jumps:
                links[f'{columns[col + offset]}{row_no}'] = destination
            span = expected.span
            if span:
                merges.add(f'{columns[offset+span[0]]}{row_no}:{columns[offset+span[1]]}{row_no}')
            pending = {f'{columns[i+offset]}{row_no}': (value, i) for i, value in enumerate(expected.values)
                       if value is not None}
            number = DECIMAL if (expected.number or '').endswith('_decimal') else INTEGER
            for cell in element:
                ref = cell.get('r')
                if cell.tag != _CELL or not ref or not home and ref == f'A{row_no}':
                    raise ValueError(f'Invalid or reserved cell in {name} at {ref}.')
                code, color = formats.get(cell.get('s'), (None, None))
                if ((expected.band and color != 'FF087454')
                        or (not home and ref == 'B1' and color != 'FFFFEA00')):
                    raise ValueError(f'Unexpected fill in {name} at {ref}.')
                if not len(cell):
                    continue
                if ref not in pending:
                    raise ValueError(f'Unexpected cell in {name} at {ref}.')
                value, pos = pending.pop(ref)
                if (not _matches(cell, value, dates)
                        or pos >= len(expected.styles) and expected.number and code != number):
                    raise ValueError(f'Unexpected value or format in {name} at {ref}.')
            if pending:
                raise ValueError(f'Missing cell in {name} at {next(iter(pending))}.')
            element.clear()
        elif tag == _XML + 'mergeCell':
            if element.get('ref') not in merges:
                raise ValueError(f'Unexpected merge in {name}.')
            merges.remove(element.get('ref'))
        elif tag == _XML + 'outlinePr':
            outlines.append(element.get('summaryBelow'))
        elif tag == _XML + 'drawing':
            drawings.append(element.get(_REL))
        elif tag == _XML + 'col' and element.get('hidden', '0') != '0':
            hidden.append((element.get('min'), element.get('max')))
        elif tag == _PANE:
            split = {'A8': ('0', '7'), 'A7': ('0', '6'), 'C7': ('2', '6'), 'E7': ('4', '6')}
            if (element.get('xSplit', '0'), element.get('ySplit', '0')) != split[pane]:
                raise ValueError(f'Wrong pane split in {name}.')
            panes.append((element.get('state'), element.get('topLeftCell')))
        elif tag == _LINK:
            ref = element.get('ref')
            target = links.pop(ref, None)
            if target and target.startswith('https://'):
                if (not home or element.get('location') is not None
                        or reports.pop(element.get(_REL), None) != target):
                    raise ValueError(f'Wrong report in {name} at {ref}.')
            elif not target or target != element.get('location') or _REL in element.attrib:
                raise ValueError(f'Wrong internal link in {name} at {ref}.')
        elif tag == _FORMULA:
            raise ValueError(f'Formula found in {name}.')

    if (reports or links or merges or panes != [('frozen', pane)] or outlines != ['0']
            or hidden != ([] if home else [('1', '1')]) or drawings != ([] if home else ['rId1'])
            or next(rows, None) is not None):
        raise ValueError(f'Incomplete sheet or navigation in {name}.')
