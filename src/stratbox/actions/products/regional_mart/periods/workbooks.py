"""Regional XLSX projections and independent verification against the pinned source matrix."""
from __future__ import annotations

from datetime import datetime
from decimal import Decimal
from io import BytesIO
from xml.etree import ElementTree as ET
from zipfile import BadZipFile, ZipFile

from stratbox.actions.products.excel_checks import inspect_layout, report_links, verify_sheet
from stratbox.actions.products.excel_layout import (
    HEADER_HEIGHT, REGIONAL_TITLE_COLUMNS, Row, as_date, navigation, number_style, spacer, styles, target, write,
)
from stratbox.actions.products.regional_mart.periods.controls import check_plan, expected
from stratbox.actions.products.regional_mart.contracts import TOC
from stratbox.core.storage.bytes import OutputBuffer
from stratbox.shared.data.harmonisation.evaluate import convert

_MAX_BOOK = 96 * 1024**2
_MAX_EXPANDED = 512 * 1024**2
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


def _topic(metric):
    parts = metric.split('.')
    key = '.'.join(parts[:2]) if parts[0] in ('fns', 'credit') else parts[0]
    return _TOPICS.get(key, 'Другие показатели')


def _period(axis):
    if not axis:
        return 'В этом календаре нет отчётных дат'
    return f'{axis[0]:%d.%m.%Y} – {axis[-1]:%d.%m.%Y}   ·   Всего дат {len(axis)}'


def _coverage(counts):
    required = counts['required']
    return f"{counts['satisfied']:,} / {required:,}".replace(',', ' ') if required else 'Вне охвата'


def _home(matrix, role, axis):
    yield Row(('Региональные данные   /   ' + _ROLES[role],), ('title',), 34, span=(0, 6))
    yield Row(('Период', _period(axis)), ('tag', 'text'), HEADER_HEIGHT, span=(1, 6))
    yield Row(('Что входит в период', _PERIODS[role]), ('tag', 'text'), HEADER_HEIGHT, span=(1, 6))
    plan = matrix.plans[role]
    entries = [matrix.coverage[role][s.metric_id] for s in plan]

    yield Row(('Как читать', 'Суммы меньше 0,5 млрд руб. могут отображаться как 0. '
               'Пустая ячейка означает отсутствие данных.'), ('tag', 'text'), HEADER_HEIGHT, span=(1, 6))
    total = {k: sum(c[k] for c in entries) for k in ('required', 'satisfied', 'missing')}
    yield Row(('Заполнено / план', _coverage(total)), ('tag', 'text'), HEADER_HEIGHT, span=(1, 6))
    notice = ('Есть пропуски. Сверьте строки с источниками ведомств.' if total['missing'] or matrix.warnings
              else 'Все предусмотренные наблюдения заполнены.')
    yield Row(('Полнота данных', notice), ('tag', 'notice' if total['missing'] else 'text'), HEADER_HEIGHT, span=(1, 6))

    yield Row(('Показатель', 'Единица измерения', 'Ведомство', 'Источник', 'Последняя дата',
               'Заполнено / план', 'Пропуски'), ('head',) * 7, HEADER_HEIGHT)
    previous = None
    for spec, counts in zip(plan, entries, strict=True):
        topic = _topic(spec.metric_id)
        if topic != previous:
            yield Row((topic,), ('group',), HEADER_HEIGHT, span=(0, 6), band=True)
            previous = topic
        status = 'ok' if not counts['missing'] else 'gap'
        if not spec.report.startswith('https://') or not spec.source or not spec.title:
            raise ValueError('Missing domain display metadata.')
        yield Row((spec.title, spec.unit, spec.source, 'Открыть источник', as_date(counts['latest']),
                   _coverage(counts), counts['missing']),
                  ('link', 'text', 'text', 'link', 'date', status, 'count'),
                  link=target(spec.name), report=spec.report, detail=True)


def _project(value, spec, audit):
    if value is None:
        return None
    if type(value) not in (int, Decimal) or (isinstance(value, Decimal) and not value.is_finite()):
        raise ValueError(f'Invalid numeric projection for {spec.metric_id}.')
    if spec.native_scale == spec.output_scale:
        return value
    if audit:
        # Independently check the only permitted scale change, after temporal aggregation.
        if (spec.native_unit, spec.native_scale, spec.output_scale) != ('RUB', 10**6, 10**9):
            raise ValueError('Unexpected regional quantity conversion.')
        sign, digits, exponent = Decimal(value).as_tuple()
        return Decimal((sign, digits, exponent - 3)) if value else 0
    return convert(value, spec.native_unit, spec.native_scale, spec.native_unit, spec.output_scale)


def _detail(matrix, role, axis, spec, audit):
    yield navigation()
    yield spacer()
    yield Row(('Показатель', spec.title), ('tag', 'heading'), HEADER_HEIGHT, span=(1, REGIONAL_TITLE_COLUMNS))
    yield Row(('Единица измерения', spec.unit), ('tag', 'text'), HEADER_HEIGHT, span=(1, REGIONAL_TITLE_COLUMNS))
    yield spacer()
    yield Row(('Территория', *axis), ('head',) + ('day',) * len(axis), HEADER_HEIGHT)
    for region in matrix.territories:
        values = (expected(matrix, spec.metric_id, region.row_id, role, axis) if audit else
                  matrix.values(spec.metric_id, region.row_id, axis, role))
        if len(values) != len(axis):
            raise ValueError(f'Invalid numeric projection for {spec.metric_id} / {region.row_id}.')
        style = {'country': 'country', 'federal_district': 'district', 'other': 'special',
                 'statistical_aggregate': 'special'}.get(region.kind, 'odd' if region.display_order % 2 else 'even')

        displayed = tuple(_project(value, spec, audit) for value in values)
        yield Row((region.display_ru, *displayed), (style + '_label',),
                  number=number_style(style, spec.native_unit))


def _sheets(matrix, role, *, audit=False):
    axis = matrix.axes[role]
    yield TOC, _home(matrix, role, axis)
    for spec in matrix.plans[role]:
        yield spec.name, _detail(matrix, role, axis, spec, audit)


def render(matrix, role: str, *, checkpoint) -> bytes:
    """Publishable bytes require a complete round trip through the projected cell contract."""
    import xlsxwriter

    buffer = OutputBuffer(None, limit=_MAX_BOOK)
    axis = matrix.axes[role]
    with xlsxwriter.Workbook(buffer, {'constant_memory': True, 'strings_to_formulas': False,
                                       'strings_to_urls': False}) as book:
        book.set_properties({'title': 'Региональные данные', 'created': datetime(2000, 1, 1)})
        formats = styles(book)
        sme = {s.name for s in matrix.plans[role] if s.sme}
        for name, rows in _sheets(matrix, role):
            sheet = book.add_worksheet(name)
            write(sheet, rows, formats, axis, name == TOC, checkpoint)
            if name in sme:
                sheet.set_tab_color('#075940')
    body = buffer.getvalue()
    verify(matrix, role, body, checkpoint=checkpoint)
    return body


def verify(matrix, role: str, data: bytes, *, checkpoint) -> None:
    """Validate the complete carrier against this projection without retaining any second matrix."""
    from xlsxwriter.utility import xl_col_to_name

    if len(data) > _MAX_BOOK:
        raise ValueError('Regional workbook exceeds the compressed package budget.')
    check_plan(matrix, role)
    names = [TOC, *(s.name for s in matrix.plans[role])]
    columns = tuple(xl_col_to_name(i) for i in range(max(REGIONAL_TITLE_COLUMNS, len(matrix.axes[role])) + 2))
    checkpoint()
    try:
        with ZipFile(BytesIO(data)) as archive:
            formats = inspect_layout(archive, names, reports=[s.report for s in matrix.plans[role]],
                                     limit=_MAX_EXPANDED)
            for i, (name, rows) in enumerate(_sheets(matrix, role, audit=True), 1):
                with archive.open(f'xl/worksheets/sheet{i}.xml') as part:
                    verify_sheet(part, name, rows, columns, formats, checkpoint,
                                  report_links(archive) if i == 1 else {}, 'A8' if i == 1 else 'C7')
    except (BadZipFile, ET.ParseError) as exc:
        raise ValueError('Invalid regional XLSX package.') from exc
