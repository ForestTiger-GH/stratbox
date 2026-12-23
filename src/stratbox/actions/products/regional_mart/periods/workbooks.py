"""Write and read back each projection of the same pinned regional matrix, one row at a time."""

from __future__ import annotations

from dataclasses import dataclass
from datetime import date, datetime
from decimal import Decimal
from io import BytesIO
from math import isfinite
import re
from xml.etree import ElementTree as ET
from zipfile import BadZipFile, ZipFile

from stratbox.actions.products.regional_mart.periods.controls import check_plan, expected
from stratbox.actions.products.regional_mart.contracts import TOC
from stratbox.core.storage.bytes import OutputBuffer

_MAX_BOOK = 96 * 1024**2
_MAX_EXPANDED = 512 * 1024**2
_DATE_FORMAT = 'dd.mm.yyyy'
_ROLES = {'monthly': 'По месяцам', 'quarterly': 'По кварталам', 'annual': 'По годам'}
_PERIODS = {
    'monthly': 'Включены все закрытые месяцы.',
    'quarterly': 'Потоки за квартал, остатки на конец квартала.',
    'annual': 'Потоки за год, остатки на конец года.',
}
_TOPICS = {
    'credit.corp': 'Кредитование ЮЛ и ИП', 'credit.households': 'Кредитование физических лиц',
    'credit.apk': 'Кредитование АПК', 'funding': 'Привлечённые средства',
    'project_finance': 'Проектное финансирование', 'fns.1yur': 'Юридические лица',
    'population': 'Демография', 'industrial_production': 'Промышленность',
    'credit.sme': 'МСП · кредитование', 'credit.sme_ip': 'МСП · в том числе ИП',
    'fns.sme': 'МСП · реестр ФНС',
}
_SME = 'Малое и среднее предпринимательство'


@dataclass(frozen=True, slots=True)
class _Row:
    """A formatted prefix followed by optional numeric cells and typed links."""

    values: tuple
    styles: tuple[str, ...]
    height: int = 20
    number: str | None = None
    link: str | None = None
    merge_to: int = 0
    report: str | None = None
    jumps: tuple = ()


def _topic(metric):
    parts = metric.split('.')
    key = '.'.join(parts[:2]) if parts[0] in ('fns', 'credit') else parts[0]
    return _TOPICS.get(key, 'Другие показатели')


def _target(sheet):
    return "'" + sheet.replace("'", "''") + "'!A1"


def _period(axis):
    if not axis:
        return 'В этом календаре нет отчётных дат'
    return f'{axis[0]:%d.%m.%Y} – {axis[-1]:%d.%m.%Y}   ·   Всего дат {len(axis)}'


def _coverage(counts):
    required = counts['required']
    return f"{counts['satisfied']:,} / {required:,}".replace(',', ' ') if required else 'Вне охвата'


def _home(matrix, role, axis):
    yield _Row(('Региональная витрина   /   ' + _ROLES[role],), ('title',), 34, merge_to=5)
    yield _Row(('Период', _period(axis)), ('tag', 'text'), 25, merge_to=5)
    yield _Row(('Что входит в период', _PERIODS[role]), ('tag', 'text'), 25, merge_to=5)
    plan = matrix.plans[role]
    entries = [matrix.coverage[role][s.metric_id] for s in plan]
    sections = tuple(_sections(plan, entries))
    jump = next((i for i, row in enumerate(sections, 8) if row.values[0] == _SME), None)
    yield _Row(('К разделу МСП' if jump else 'Как читать',
                'Итог включает все месяцы периода. Пустая ячейка означает, что значения нет.'),
               ('link' if jump else 'tag', 'text'), 29, link=f"'{TOC}'!A{jump}" if jump else None, merge_to=5)
    total = {k: sum(c[k] for c in entries) for k in ('required', 'satisfied', 'missing')}
    yield _Row(('Заполнено / план', _coverage(total)), ('tag', 'text'), 26, merge_to=5)
    notice = ('Есть пропуски. Сверьте строки с отчётами ведомств.' if total['missing'] or matrix.warnings
              else 'Все предусмотренные наблюдения заполнены.')
    yield _Row(('Полнота данных', notice), ('tag', 'notice' if total['missing'] else 'text'), 26, merge_to=5)
    yield _Row(('Показатель', 'Единица измерения', 'Ведомство', 'Отчёт', 'Заполнено / план', 'Пропуски'),
               ('head',) * 6, 32)
    yield from sections


def _sections(plan, entries):
    in_sme = False
    previous = None
    for spec, counts in zip(plan, entries, strict=True):
        if spec.sme and not in_sme:
            yield _Row((_SME,), ('sme',), 30, merge_to=5)
            in_sme = True
        topic = _topic(spec.metric_id)
        if topic != previous:
            yield _Row((topic,), ('group',), 24, merge_to=5)
            previous = topic
        status = 'ok' if not counts['missing'] else 'gap'
        if not spec.report.startswith('https://') or not spec.source or not spec.title:
            raise ValueError('Missing domain display metadata.')
        yield _Row((spec.title, spec.unit, spec.source, 'Открыть отчёт', _coverage(counts), counts['missing']),
                   ('link', 'text', 'text', 'link', status, 'count'), 49,
                   link=_target(spec.name), report=spec.report)


def _detail(matrix, role, axis, spec, audit):
    span = min(9, max(6, len(axis)))
    yield _Row(('ГЛАВНАЯ', None), ('back', 'title'), 29, link=_target(TOC), merge_to=span)
    yield _Row((None,), ('space',), 6, merge_to=span)
    yield _Row(('Показатель', spec.title), ('tag', 'subtitle'), 45, merge_to=span)
    yield _Row(('Единица измерения', spec.unit), ('tag', 'text'), 24, merge_to=span)
    yield _Row((None,), ('space',), 6, merge_to=span)
    yield _Row(('Территория', *axis), ('head',) + ('day',) * len(axis), 27)
    for region in matrix.territories:
        values = (expected(matrix, spec.metric_id, region.row_id, role, axis) if audit else
                  matrix.values(spec.metric_id, region.row_id, axis, role))
        if len(values) != len(axis) or any(v is not None and type(v) not in (Decimal, float, int) for v in values):
            raise ValueError(f'Invalid numeric projection for {spec.metric_id} / {region.row_id}.')
        style = {'country': 'country', 'federal_district': 'district', 'other': 'special',
                 'statistical_aggregate': 'special'}.get(region.kind, 'odd' if region.display_order % 2 else 'even')
        number = style + ('_integer' if spec.unit in ('ед.', 'чел.') else '_decimal')
        yield _Row((region.display_ru, *values), (style + '_label',),
                   23 if style in ('country', 'district') else 19, number=number)


def _sheets(matrix, role, *, audit=False):
    axis = matrix.axes[role]
    yield TOC, _home(matrix, role, axis)
    for spec in matrix.plans[role]:
        yield spec.name, _detail(matrix, role, axis, spec, audit)


def _styles(book):
    navy, teal, white = '#104D42', '#087454', '#FFFFFF'

    def fmt(background=white, color=navy, **options):
        return book.add_format({'font_name': 'Arial', 'font_size': 10, 'font_color': color,
                                'valign': 'vcenter', 'bg_color': background, **options})

    formats = {
        'space': fmt(),
        'section_start': fmt('#DDF3E9', bold=True, font_size=11, text_wrap=True, indent=1,
                             top=2, top_color=teal),
        'back': fmt('#FFEA00', navy, bold=True, underline=True, align='center'),
        'title': fmt(navy, white, bold=True, font_size=15, indent=1),
        'subtitle': fmt('#F2FAF6', bold=True, font_size=11, text_wrap=True, indent=1),
        'tag': fmt('#CFECE0', bold=True, indent=1),
        'text': fmt(text_wrap=True, indent=1),
        'notice': fmt('#FFF3DA', '#7D4707', text_wrap=True, indent=1),
        'head': fmt(navy, white, bold=True, text_wrap=True, align='center'),
        'group': fmt(teal, white, bold=True, indent=1),
        'link': fmt('#F2FAF6', '#075940', text_wrap=True, underline=True, indent=1),
        'day': fmt(navy, white, bold=True, num_format=_DATE_FORMAT, align='center'),
        'monthly': fmt(navy, white, bold=True, num_format='mm.yyyy', align='center'),
        'quarterly': fmt(navy, white, bold=True, num_format='mmm yyyy', align='center'),
        'annual': fmt(navy, white, bold=True, num_format='yyyy', align='center'),
        'date': fmt(num_format=_DATE_FORMAT, align='center'),
        'count': fmt(num_format='#,##0', align='right', indent=1),
        'sme': fmt('#075940', white, bold=True, indent=1),
        'ok': fmt('#DFF3EC', '#005844', align='center'),
        'gap': fmt('#FFF3DA', '#7D4707', align='center'),
    }
    for kind, background, ink in (
        ('country', '#104D42', white), ('district', '#CFECE0', '#084C4B'),
        ('even', white, navy), ('odd', '#F2FAF6', navy), ('special', '#F0ECE5', '#554635'),
    ):
        strong = kind in ('country', 'district')
        formats[kind + '_id'] = fmt(background, ink, font_size=8, indent=1)
        formats[kind + '_label'] = fmt(background, ink, indent=1, bold=strong)
        formats[kind + '_integer'] = fmt(background, ink, bold=strong, num_format='#,##0;[Red](#,##0);0')
        formats[kind + '_decimal'] = fmt(background, ink, bold=strong,
                                         num_format='#,##0.00######;[Red](#,##0.00######);0')
        formats[kind + '_tiny'] = fmt(background, ink, bold=strong, num_format='0.00E+00')
    return formats


def _exact_integer(value):
    """Keep long integer observations as literal digits through Excel's 15-digit limit."""
    if type(value) not in (int, Decimal) or not isfinite(float(value)) or -10**15 < value < 10**15:
        return None
    if isinstance(value, Decimal) and value != value.to_integral_value():
        return None
    return str(int(value))


def _write(sheet, rows, formats, axis, home, checkpoint, *, national=False):
    sheet.hide_gridlines(2)
    sheet.set_zoom(85)
    sheet.set_landscape()
    sheet.fit_to_pages(1 if home else 0, 0)
    sheet.set_tab_color('#087454' if home else '#104D42')
    if national:
        sheet.freeze_panes(2 if home else 6, 0 if home else 3)
        sheet.repeat_rows(0, 1 if home else 5)
        widths = (72, 20, 20, 20) if home else (66, 22, 21)
        for col, width in enumerate(widths):
            sheet.set_column(col, col, width)
        if not home:
            sheet.set_column(3, max(5, len(axis) + 2), 20)
            sheet.repeat_columns(0, 2)
    elif home:
        sheet.freeze_panes(7, 0)
        for col, width in enumerate((68, 17, 21, 21, 20, 14)):
            sheet.set_column(col, col, width)
    else:
        sheet.freeze_panes(6, 1)
        sheet.repeat_rows(0, 5)
        sheet.repeat_columns(0, 0)
        sheet.set_column(0, 0, 53)
        sheet.set_column(1, max(8, len(axis)), 16)
    for index, row in enumerate(rows):
        checkpoint()
        default = formats.get(row.number)
        sheet.set_row(index, row.height, default)
        if row.merge_to >= len(row.values):
            sheet.merge_range(index, len(row.values) - 1, index, row.merge_to, '', formats[row.styles[-1]])
        for col, value in enumerate(row.values):
            if value is None:
                continue
            style = formats[row.styles[col]] if col < len(row.styles) else default
            if col == 0 and row.link:
                status = sheet.write_url(index, col, 'internal:' + row.link, style, value)
            elif row.jumps and col in dict(row.jumps):
                status = sheet.write_url(index, col, 'internal:' + dict(row.jumps)[col], style, value)
            elif home and col == 3 and row.report:
                status = sheet.write_url(index, col, row.report, style, value)
            elif isinstance(value, str):
                status = sheet.write_string(index, col, value, style)
            elif (literal := _exact_integer(value)) is not None:
                status = sheet.write_string(index, col, literal, style)
            elif isinstance(value, date):
                status = sheet.write_datetime(index, col, value, style)
            else:
                number = float(value)
                if not isfinite(number) or (not number and value != 0) or isinstance(value, bool):
                    raise ValueError('Regional value cannot be represented as an Excel number.')
                if row.number and 0 < abs(number) < 1e-8:
                    style = formats[row.number.rsplit('_', 1)[0] + '_tiny']
                status = sheet.write_number(index, col, number, style)
            if status:
                raise ValueError(f'XLSX cell rejected at row {index + 1}, column {col + 1}.')


def render(matrix, role: str, *, checkpoint) -> bytes:
    """Publishable bytes require a complete round trip through the projected cell contract."""
    import xlsxwriter

    target = OutputBuffer(None, limit=_MAX_BOOK)
    axis = matrix.axes[role]
    with xlsxwriter.Workbook(target, {'constant_memory': True, 'strings_to_formulas': False,
                                       'strings_to_urls': False}) as book:
        book.set_properties({'title': 'Региональная витрина', 'created': datetime(2000, 1, 1)})
        formats = _styles(book)
        sme = {s.name for s in matrix.plans[role] if s.sme}
        for name, rows in _sheets(matrix, role):
            sheet = book.add_worksheet(name)
            _write(sheet, rows, formats, axis, name == TOC, checkpoint)
            if name in sme:
                sheet.set_tab_color('#075940')
    body = target.getvalue()
    verify(matrix, role, body, checkpoint=checkpoint)
    return body


# Only the contents sheet may carry external report relationships.
_XML = '{http://schemas.openxmlformats.org/spreadsheetml/2006/main}'
_REL = '{http://schemas.openxmlformats.org/officeDocument/2006/relationships}id'
_FIXED = {'[Content_Types].xml', '_rels/.rels', 'xl/_rels/workbook.xml.rels',
          'xl/workbook.xml', 'xl/styles.xml', 'xl/theme/theme1.xml', 'docProps/core.xml', 'docProps/app.xml'}
_CELL, _VALUE, _INLINE, _TEXT = (_XML + name for name in ('c', 'v', 'is', 't'))
_ROW, _LINK, _PANE, _FORMULA = (_XML + name for name in ('row', 'hyperlink', 'pane', 'f'))


_REPORTS = 'xl/worksheets/_rels/sheet1.xml.rels'


def _reports(archive):
    rels = ET.fromstring(archive.read(_REPORTS))
    links = {}
    for rel in rels:
        key, url = rel.get('Id'), rel.get('Target', '')
        if (not key or key in links or rel.get('TargetMode') != 'External'
                or rel.get('Type') != _REL[1:].split('}')[0] + '/hyperlink' or not url.startswith('https://')):
            raise ValueError('Invalid report relationship.')
        links[key] = url
    return links


def inspect_layout(archive, names, *, reports=None, date_format=_DATE_FORMAT):
    expected = _FIXED | {f'xl/worksheets/sheet{i}.xml' for i in range(1, len(names) + 1)}
    if reports is not None:
        expected.add(_REPORTS)
    entries = archive.infolist()
    if len(entries) != len(expected) or set(archive.namelist()) != expected:
        raise ValueError('Unexpected XLSX package members.')
    if (sum(entry.file_size for entry in entries) > _MAX_EXPANDED
            or any(entry.file_size > (2 if entry.filename in _FIXED else 32) * 1024**2 for entry in entries)):
        raise ValueError('Expanded XLSX exceeds the regional workbook budget.')
    if reports is not None and sorted(_reports(archive).values()) != sorted(reports):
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
    dates = {fmt.get('numFmtId') for fmt in styles.findall(f'{_XML}numFmts/{_XML}numFmt')
             if fmt.get('formatCode') == date_format}
    return {str(i) for i, style in enumerate(styles.findall(f'{_XML}cellXfs/{_XML}xf'))
            if style.get('numFmtId') in dates}


def _matches(cell, target, date_styles):
    if len(cell) != 1:
        return False
    value = cell[0]
    if (digits := _exact_integer(target)) is not None:
        target = digits
    if isinstance(target, str):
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


def _verify_sheet(stream, name, rows, columns, date_styles, checkpoint, reports, pane, *, home=TOC):
    row_no = 0
    links = {}
    panes = []
    for _, element in ET.iterparse(stream):
        tag = element.tag
        if tag == _ROW:
            checkpoint()
            row_no += 1
            expected = next(rows, None)
            if (expected is None or element.get('r') != str(row_no)
                    or element.get('hidden', '0') not in ('0', 'false')):
                raise ValueError(f'Unexpected row in {name} at {row_no}.')
            if expected.link:
                links[f'A{row_no}'] = expected.link
            if expected.report:
                links[f'D{row_no}'] = expected.report
            for col, destination in expected.jumps:
                links[f'{columns[col]}{row_no}'] = destination
            pending = {f'{columns[i]}{row_no}': value for i, value in enumerate(expected.values)
                       if value is not None}
            for cell in element:
                if cell.tag != _CELL or not len(cell):
                    continue
                ref = cell.get('r')
                if ref not in pending or not _matches(cell, pending.pop(ref), date_styles):
                    raise ValueError(f'Unexpected regional cell in {name} at {ref}.')
            if pending:
                raise ValueError(f'Missing regional cell in {name} at {next(iter(pending))}.')
            element.clear()
        elif tag == _PANE:
            panes.append((element.get('state'), element.get('topLeftCell')))
        elif tag == _LINK:
            ref = element.get('ref')
            target = links.pop(ref, None)
            if target and target.startswith('https://'):
                if (name != home or element.get('location') is not None
                        or reports.pop(element.get(_REL), None) != target):
                    raise ValueError(f'Wrong report in {name} at {ref}.')
            elif not target or target != element.get('location') or _REL in element.attrib:
                raise ValueError(f'Wrong internal link in {name} at {ref}.')
        elif tag == _FORMULA:
            raise ValueError(f'Formula found in {name}.')
    if reports or links or panes != [('frozen', pane)] or next(rows, None) is not None:
        raise ValueError(f'Incomplete sheet or navigation in {name}.')


def verify(matrix, role: str, data: bytes, *, checkpoint) -> None:
    """Validate the complete carrier against this projection without retaining any second matrix."""
    from xlsxwriter.utility import xl_col_to_name

    if len(data) > _MAX_BOOK:
        raise ValueError('Regional workbook exceeds the compressed package budget.')
    check_plan(matrix, role)
    names = [TOC, *(s.name for s in matrix.plans[role])]
    columns = tuple(xl_col_to_name(i) for i in range(max(8, len(matrix.axes[role]) + 2)))
    checkpoint()
    try:
        with ZipFile(BytesIO(data)) as archive:
            date_styles = inspect_layout(archive, names, reports=[s.report for s in matrix.plans[role]])
            for i, (name, rows) in enumerate(_sheets(matrix, role, audit=True), 1):
                with archive.open(f'xl/worksheets/sheet{i}.xml') as part:
                    _verify_sheet(part, name, rows, columns, date_styles, checkpoint,
                                  _reports(archive) if i == 1 else {}, 'A8' if i == 1 else 'B7')
    except (BadZipFile, ET.ParseError) as exc:
        raise ValueError('Invalid regional XLSX package.') from exc
