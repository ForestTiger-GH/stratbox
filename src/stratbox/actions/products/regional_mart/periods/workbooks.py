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
    """A formatted prefix followed by optional numeric cells. Links occupy column A."""

    values: tuple
    styles: tuple[str, ...]
    height: int = 20
    number: str | None = None
    link: str | None = None
    merge_to: int = 0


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
    yield _Row((TOC, 'Региональная витрина   /   ' + _ROLES[role]), ('back', 'title'),
               34, link=_target(TOC), merge_to=7)
    yield _Row(('Период', _period(axis) + '. ' + _PERIODS[role]), ('tag', 'text'), 25, merge_to=7)
    yield _Row(('Выпуск', f'{matrix.profile}   ·   {matrix.snapshot_id}'), ('tag', 'text'), 25, merge_to=7)
    plan = matrix.plans[role]
    entries = [matrix.coverage[role][s.metric_id] for s in plan]
    sections = tuple(_sections(plan, entries))
    jump = next((i for i, row in enumerate(sections, 8) if row.values[0] == _SME), None)
    yield _Row(('К разделу МСП' if jump else 'Как читать',
                'Для суммы нужны все месяцы. Пропуск пуст. Целые числа от 16 цифр сохранены текстом.'),
               ('back' if jump else 'tag', 'text'), 29, link=f"'{TOC}'!A{jump}" if jump else None, merge_to=7)
    total = {k: sum(c[k] for c in entries) for k in ('required', 'satisfied', 'calculated')}
    latest = max((c.get('latest_in_scope', c['latest']) for c in entries), default='')
    extra = sum(c.get('supplementary', 0) for c in entries)
    seen = date.fromisoformat(latest).strftime('%d.%m.%Y') if latest else '—'
    yield _Row(('Охват книги', f"{_coverage(total)}   ·   Сверх плана {extra}   ·   "
                f"Последняя дата в плане {seen}"),
               ('tag', 'text'), 26, merge_to=7)
    warnings = matrix.warnings
    missing = {spec.source for spec, counts in zip(plan, entries, strict=True)
               if counts['required'] and not counts['satisfied'] and spec.source.startswith(('ФНС', 'Росстат'))}
    notice = f'Замечаний к сборке {len(warnings)}. ' if warnings else ''
    if missing:
        notice += 'Проверьте местные файлы для пустых рядов. ' + ', '.join(sorted(missing)) + '.'
    if warnings:
        notice += ' Подробности под указателем' + (' (первые 50).' if len(warnings) > 50 else '.')
    yield _Row(('Проверка входов', notice or 'Проверьте охват нужных показателей в указателе.'),
               ('tag', 'notice' if warnings or missing else 'text'), 34, merge_to=7)
    yield _Row(('Лист', 'Показатель', 'Единица', 'Дата в плане', 'Наблюдения',
                'Расчёты', 'Пропуски', 'Заполнено / план'), ('head',) * 8, 32)
    yield from sections
    if warnings:
        yield _Row(('Замечания к исходным данным и сборке',), ('group',), 24, merge_to=7)
        for i, message in enumerate(warnings[:50], 1):
            text = ' '.join(message.split())
            if text:
                yield _Row((f'№ {i}', text if len(text) <= 320 else text[:319] + '…'),
                           ('tag', 'notice'), 48, merge_to=7)


def _sections(plan, entries):
    in_sme = False
    previous = None
    for spec, counts in zip(plan, entries, strict=True):
        if spec.sme and not in_sme:
            yield _Row((_SME,), ('sme',), 30, merge_to=7)
            in_sme = True
        topic = _topic(spec.metric_id)
        if topic != previous:
            yield _Row((topic,), ('group',), 24, merge_to=7)
            previous = topic
        last = counts.get('latest_in_scope', counts['latest'])
        status = 'ok' if counts['required'] and counts['satisfied'] == counts['required'] else 'gap'
        yield _Row((spec.name, spec.title, spec.unit, date.fromisoformat(last) if last else '—',
                    counts['observed'], counts['calculated'], counts['missing'], _coverage(counts)),
                   ('link', 'text', 'text', 'date' if last else 'text', 'count', 'count', 'count', status),
                   39, link=_target(spec.name))


def _detail(matrix, role, axis, spec, audit):
    counts = matrix.coverage[role][spec.metric_id]
    span = min(7, len(axis) + 1)
    yield _Row((TOC, _topic(spec.metric_id) + '   /   ' + _ROLES[role]),
               ('back', 'title'), 31, link=_target(TOC), merge_to=span)
    yield _Row(('Показатель', spec.title), ('tag', 'subtitle'), 40, merge_to=span)
    yield _Row(('Единица измерения', spec.unit), ('tag', 'text'), merge_to=span)
    yield _Row(('Источник', spec.source), ('tag', 'text'), 27, merge_to=span)
    yield _Row(('Период книги', _period(axis)), ('tag', 'text'), merge_to=span)
    extra = counts.get('supplementary', 0)
    yield _Row(('Заполнено / план в этой книге', f'{_coverage(counts)}   ·   Сверх плана {extra}'),
               ('tag', 'text'), merge_to=span)
    source_day = counts['source_date']
    last = date.fromisoformat(source_day).strftime('%d.%m.%Y') if source_day else '—'
    yield _Row(('Последняя дата в исходном ряду', last + '   ·   ' + matrix.snapshot_id),
               ('tag', 'text'), 28, merge_to=span)
    yield _Row(('Код территории', 'Территория', *axis), ('head', 'head') + ('day',) * len(axis), 27)
    for region in matrix.territories:
        values = (expected(matrix, spec.metric_id, region.row_id, role, axis) if audit else
                  matrix.values(spec.metric_id, region.row_id, axis, role))
        if len(values) != len(axis) or any(v is not None and type(v) not in (Decimal, float, int) for v in values):
            raise ValueError(f'Invalid numeric projection for {spec.metric_id} / {region.row_id}.')
        style = {'country': 'country', 'federal_district': 'district', 'other': 'special',
                 'statistical_aggregate': 'special'}.get(region.kind, 'odd' if region.display_order % 2 else 'even')
        number = style + ('_integer' if spec.unit in ('ед.', 'чел.') else '_decimal')
        yield _Row((region.row_id, region.display_ru, *values), (style + '_id', style + '_label'),
                   23 if style in ('country', 'district') else 19, number=number)


def _sheets(matrix, role, *, audit=False):
    axis = matrix.axes[role]
    yield TOC, _home(matrix, role, axis)
    for spec in matrix.plans[role]:
        yield spec.name, _detail(matrix, role, axis, spec, audit)


def _styles(book):
    navy, teal, white = '#16334F', '#006E71', '#FFFFFF'

    def fmt(background=white, color=navy, **options):
        return book.add_format({'font_name': 'Arial', 'font_size': 10, 'font_color': color,
                                'valign': 'vcenter', 'bg_color': background, **options})

    formats = {
        'back': fmt(teal, white, bold=True, underline=True, align='center'),
        'title': fmt(navy, white, bold=True, font_size=15, indent=1),
        'subtitle': fmt('#EFF5F9', bold=True, font_size=11, text_wrap=True, indent=1),
        'tag': fmt('#E6EFF5', bold=True, indent=1),
        'text': fmt(text_wrap=True, indent=1),
        'notice': fmt('#FFF3DA', '#7D4707', text_wrap=True, indent=1),
        'head': fmt(navy, white, bold=True, text_wrap=True, align='center'),
        'group': fmt(teal, white, bold=True, indent=1),
        'link': fmt('#EFF5F9', '#005C86', underline=True, indent=1),
        'day': fmt(navy, white, bold=True, num_format=_DATE_FORMAT, align='center'),
        'date': fmt(num_format=_DATE_FORMAT, align='center'),
        'count': fmt(num_format='#,##0', align='right', indent=1),
        'sme': fmt('#75499E', white, bold=True, indent=1),
        'ok': fmt('#DFF3EC', '#005844', align='center'),
        'gap': fmt('#FFF3DA', '#7D4707', align='center'),
    }
    for kind, background, ink in (
        ('country', '#245679', white), ('district', '#D3EAE8', '#084C4B'),
        ('even', white, navy), ('odd', '#F3F7FA', navy), ('special', '#F0ECE5', '#554635'),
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


def _write(sheet, rows, formats, axis, home, checkpoint):
    sheet.hide_gridlines(2)
    sheet.set_zoom(85)
    sheet.set_landscape()
    sheet.fit_to_pages(1 if home else 0, 0)
    sheet.set_tab_color('#006E71' if home else '#245679')
    if home:
        sheet.freeze_panes(7, 0)
        for col, width in enumerate((33, 53, 17, 17, 15, 13, 12, 21)):
            sheet.set_column(col, col, width)
    else:
        sheet.freeze_panes(8, 2)
        sheet.repeat_rows(0, 7)
        sheet.repeat_columns(0, 1)
        sheet.set_column(0, 0, 40)
        sheet.set_column(1, 1, 53)
        if axis:
            sheet.set_column(2, len(axis) + 1, 16)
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
                sheet.set_tab_color('#75499E')
    body = target.getvalue()
    verify(matrix, role, body, checkpoint=checkpoint)
    return body


# The renderer uses inline text and internal links only. Its container has exactly
# one worksheet part per profile entry and no VBA, external links or shared strings.
_XML = '{http://schemas.openxmlformats.org/spreadsheetml/2006/main}'
_REL = '{http://schemas.openxmlformats.org/officeDocument/2006/relationships}id'
_FIXED = {'[Content_Types].xml', '_rels/.rels', 'xl/_rels/workbook.xml.rels',
          'xl/workbook.xml', 'xl/styles.xml', 'xl/theme/theme1.xml', 'docProps/core.xml', 'docProps/app.xml'}
_CELL, _VALUE, _INLINE, _TEXT = (_XML + name for name in ('c', 'v', 'is', 't'))
_ROW, _LINK, _PANE, _FORMULA = (_XML + name for name in ('row', 'hyperlink', 'pane', 'f'))


def inspect_layout(archive, names):
    expected = _FIXED | {f'xl/worksheets/sheet{i}.xml' for i in range(1, len(names) + 1)}
    entries = archive.infolist()
    if len(entries) != len(expected) or set(archive.namelist()) != expected:
        raise ValueError('Unexpected XLSX package members.')
    if (sum(entry.file_size for entry in entries) > _MAX_EXPANDED
            or any(entry.file_size > (2 if entry.filename in _FIXED else 32) * 1024**2 for entry in entries)):
        raise ValueError('Expanded XLSX exceeds the regional workbook budget.')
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
             if fmt.get('formatCode') == _DATE_FORMAT}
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


def _verify_sheet(stream, name, rows, columns, date_styles, checkpoint):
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
            if ref not in links or links.pop(ref) != element.get('location') or _REL in element.attrib:
                raise ValueError(f'Wrong internal link in {name} at {ref}.')
        elif tag == _FORMULA:
            raise ValueError(f'Formula found in {name}.')
    if links or panes != [('frozen', 'A8' if name == TOC else 'C9')] or next(rows, None) is not None:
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
            date_styles = inspect_layout(archive, names)
            for i, (name, rows) in enumerate(_sheets(matrix, role, audit=True), 1):
                with archive.open(f'xl/worksheets/sheet{i}.xml') as part:
                    _verify_sheet(part, name, rows, columns, date_styles, checkpoint)
    except (BadZipFile, ET.ParseError) as exc:
        raise ValueError('Invalid regional XLSX package.') from exc
