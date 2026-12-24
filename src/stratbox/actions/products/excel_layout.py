"""Shared coordinates, literal values, print layout and navigation for statistical books."""
from __future__ import annotations

from dataclasses import dataclass
from datetime import date
from decimal import Decimal
from math import isfinite

from .regional_mart.contracts import TOC

BACK = 'В ОГЛАВЛЕНИЕ'
BUTTON_HEIGHT = 36
HEADER_HEIGHT = 18
ROW_HEIGHT = 16.5
# A dedicated title span accommodates full domain names without resizing the time axis.
REGIONAL_TITLE_COLUMNS = 13
DATE_FORMAT = 'dd.mm.yyyy'
INTEGER = '#,##0;[Red](#,##0);0'
DECIMAL = '#,##0.0;[Red](#,##0.0);0.0'


@dataclass(frozen=True, slots=True)
class Row:
    """A formatted prefix followed by optional numeric cells and typed links."""

    values: tuple
    styles: tuple[str, ...]
    height: float = ROW_HEIGHT
    number: str | None = None
    link: str | None = None
    report: str | None = None
    jumps: tuple = ()
    detail: bool = False
    band: bool = False
    span: tuple[int, int] | None = None


def target(sheet, address='B1'):
    return "'" + sheet.replace("'", "''") + "'!" + address


def navigation():
    return Row((BACK,), ('back',), BUTTON_HEIGHT, link=target(TOC, 'A1'))


def spacer():
    return Row((None,), ('space',), HEADER_HEIGHT)


def as_date(iso):
    return date.fromisoformat(iso) if iso else '—'


def number_style(kind, unit):
    return kind + ('_decimal' if unit == 'percent' else '_integer')


def styles(book):
    navy, teal, white = '#104D42', '#087454', '#FFFFFF'

    def fmt(background=white, color=navy, **options):
        return book.add_format({'font_name': 'Arial', 'font_size': 10, 'font_color': color,
                                'valign': 'vcenter', 'bg_color': background, **options})

    formats = {
        'space': fmt(),
        'back': fmt('#FFEA00', navy, bold=True, font_size=11, underline=True, align='center'),
        'title': fmt(navy, white, bold=True, font_size=15, indent=1),
        'heading': fmt('#F2FAF6', bold=True, font_size=14, indent=1),
        'date_link': fmt('#F2FAF6', '#075940', underline=True, align='center', num_format=DATE_FORMAT),
        'subtitle': fmt('#F2FAF6', indent=1),
        'tag': fmt('#CFECE0', bold=True, indent=1),
        'text': fmt(indent=1),
        'notice': fmt('#FFF3DA', '#7D4707', indent=1),
        'head': fmt(navy, white, bold=True, align='center'),
        'group': fmt(teal, white, bold=True, indent=1),
        'link': fmt('#F2FAF6', '#075940', underline=True, indent=1),
        'day': fmt(navy, white, bold=True, num_format=DATE_FORMAT, align='center'),
        'monthly': fmt(navy, white, bold=True, num_format='mm.yyyy', align='center'),
        'quarterly': fmt(navy, white, bold=True, num_format='mmm yyyy', align='center'),
        'annual': fmt(navy, white, bold=True, num_format='yyyy', align='center'),
        'date': fmt(num_format=DATE_FORMAT, align='center'),
        'count': fmt(num_format='#,##0', align='right', indent=1),
        'ok': fmt('#DFF3EC', '#005844', align='center'),
        'gap': fmt('#FFF3DA', '#7D4707', align='center'),
    }
    for kind, background, ink in (
        ('country', '#104D42', white), ('district', '#CFECE0', '#084C4B'),
        ('even', white, navy), ('odd', '#F2FAF6', navy), ('special', '#F0ECE5', '#554635'),
    ):
        strong = kind in ('country', 'district')
        formats[kind + '_label'] = fmt(background, ink, indent=1, bold=strong)
        formats[kind + '_integer'] = fmt(background, ink, bold=strong, num_format=INTEGER)
        formats[kind + '_decimal'] = fmt(background, ink, bold=strong, num_format=DECIMAL)
    return formats


def exact_integer(value):
    """Keep long integer observations as literal digits through Excel's 15-digit limit."""
    if type(value) not in (int, Decimal) or -10**15 < value < 10**15:
        return None
    if isinstance(value, Decimal) and value != value.to_integral_value():
        return None
    return str(int(value))


def _geometry(sheet, count, home, national):
    sheet.hide_gridlines(2)
    sheet.set_zoom(85)
    sheet.set_landscape()
    sheet.set_paper(9)  # A4
    if home:
        sheet.fit_to_pages(1, 0)
    else:
        sheet.set_print_scale(55 if national else 48)
    sheet.set_tab_color('#087454' if home else '#104D42')
    sheet.outline_settings(True, False, True, False)
    last = 6 if home and not national else 5
    sheet.repeat_rows(0, last)
    if home:
        sheet.freeze_panes(last + 1, 0)
        widths = (148, 26, 26, 26, 20) if national else (148, 22, 18, 22, 18, 19, 13)
        for col, width in enumerate(widths):
            sheet.set_column(col, col, width)
        return
    frozen = 4 if national else 2
    sheet.freeze_panes(6, frozen)
    sheet.repeat_columns(1, frozen - 1)
    sheet.set_column(0, 0, None, None, {'hidden': True})
    width = 994 if national else 376
    sheet.set_column_pixels(1, 1, width)
    if national:
        sheet.set_column(2, 2, 19)
        sheet.set_column(3, 3, 22)
        sheet.set_column(4, max(4, 3 + count), 20)
    else:
        sheet.set_column_pixels(2, 1 + max(REGIONAL_TITLE_COLUMNS, count), 117)
    result = sheet.insert_textbox('B1', BACK, {
        'width': width, 'height': BUTTON_HEIGHT * 4 // 3, 'object_position': 1,
        'description': BACK, 'url': 'internal:' + target(TOC, 'A1'),
        'fill': {'color': '#FFEA00'}, 'line': {'none': True},
        'align': {'vertical': 'middle', 'horizontal': 'center'},
        'font': {'name': 'Arial', 'size': 11, 'color': '#104D42', 'bold': True, 'underline': True},
    })
    if result:
        raise ValueError('XLSX navigation button rejected.')


def write(sheet, rows, formats, axis, home, checkpoint, *, national=False):
    _geometry(sheet, len(axis), home, national)
    offset = 0 if home else 1
    for index, row in enumerate(rows):
        checkpoint()
        default = formats.get(row.number)
        options = dict(level=int(row.detail), hidden=home and row.detail, collapsed=home and row.band)
        sheet.set_row(index, row.height, default, options)
        if row.span:
            start, end = row.span
            sheet.merge_range(index, offset + start, index, offset + end, '', formats[row.styles[start]])
        if row.band and not home:
            for column in range(4, 4 + len(axis)):
                sheet.write_blank(index, column, None, formats['group'])
        if row.values == (None,):
            sheet.write_blank(index, offset, None, formats['space'])
        jumps = dict(row.jumps)
        if row.link:
            jumps[0] = row.link
        for pos, value in enumerate(row.values):
            if value is None:
                continue
            col = pos + offset
            style = formats[row.styles[pos]] if pos < len(row.styles) else default
            if pos in jumps:
                label = value.strftime('%d.%m.%Y') if isinstance(value, date) else value
                status = sheet.write_url(index, col, 'internal:' + jumps[pos], style, label)
                # Replacing the label preserves the hyperlink and gives Excel a sortable date.
                if not status and isinstance(value, date):
                    status = sheet.write_datetime(index, col, value, style)
            elif home and col == 3 and row.report:
                status = sheet.write_url(index, col, row.report, style, value)
            elif isinstance(value, str):
                status = sheet.write_string(index, col, value, style)
            elif isinstance(value, date):
                status = sheet.write_datetime(index, col, value, style)
            elif (literal := exact_integer(value)) is not None:
                status = sheet.write_string(index, col, literal, style)
            else:
                number = float(value)
                if not isfinite(number) or (not number and value != 0) or isinstance(value, bool):
                    raise ValueError('Value cannot be represented as an Excel number.')
                status = sheet.write_number(index, col, number, style)
            if status:
                raise ValueError(f'XLSX cell rejected at row {index + 1}, column {col + 1}.')
