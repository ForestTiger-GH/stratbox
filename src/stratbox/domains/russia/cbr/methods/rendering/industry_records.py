"""Owned XLSX layout for a CBR publication plus separate Stratbox columns."""
from decimal import Decimal
from io import BytesIO

from stratbox.core.formats.spreadsheets.workbook_bytes import openpyxl_bytes
from stratbox.domains.russia.cbr.methods.rendering.industries import render as _render_history


_NOTE = 'Расчёт Stratbox по данным Банка России. Пустая ячейка означает отсутствие числового значения.'
_FORMAT = '#,##0.000'
_DERIVED = 'FFE0A6'


def _check(condition):
    if not condition:
        raise ValueError('cbr.industry_workbook_verification_failed')


def _number(cell, expected):
    value = cell.value
    if expected is None:
        _check(value is None)
    else:
        _check(cell.data_type == 'n' and value is not None and Decimal(str(value)) == expected)


def history(value, checkpoint=lambda: None):
    """Reuse the reviewed history design and re-read every value, label and date."""
    from openpyxl import load_workbook
    data = _render_history(value, checkpoint)
    book = load_workbook(BytesIO(data), read_only=True, data_only=False)
    try:
        labels = [title for title, _, _, _ in value['sheets']]
        _check(book.sheetnames == labels + (['Metadata'] if value['include_metadata'] else []))
        captions = (tuple(period[5:7] + '.' + period[:4] for period in value['periods']) if value['flow']
                    else tuple(day[8:] + '.' + day[5:7] + '.' + day[:4] for day in value['dates']))
        for title, _, _, rows in value['sheets']:
            checkpoint()
            sheet = book[title]
            _check(sheet.max_column == len(captions) + 1 and sheet.max_row == len(rows) + 3)
            cells = sheet.iter_rows(min_row=3)
            _check(tuple(cell.value for cell in next(cells)[1:]) == captions)
            for actual, expected in zip(cells, rows, strict=True):
                _check(actual[0].value == expected[1])
                for cell, number in zip(actual[1:], expected[4:], strict=True):
                    _number(cell, number)
        return data
    finally:
        book.close()


def issue(value, checkpoint=lambda: None):
    from openpyxl import Workbook
    from openpyxl.comments import Comment
    from openpyxl.styles import Alignment, Font, PatternFill
    from openpyxl.utils import get_column_letter
    book = Workbook()
    book.remove(book.active)
    book.properties.creator = 'Stratbox'
    last_native = value['native'] + 1
    last = len(value['headers']) + 1
    try:
        for title, caption, rows in value['sheets']:
            checkpoint()
            sheet = book.create_sheet(title)
            sheet.freeze_panes = 'B5'
            sheet.sheet_view.showGridLines = False
            sheet.column_dimensions['A'].width = 45
            for line, text in ((1, caption), (2, _NOTE)):
                sheet.merge_cells(start_row=line, start_column=1, end_row=line, end_column=last)
                sheet.cell(line, 1, text).font = Font(name='Times New Roman', size=16 if line == 1 else 12,
                                                    color='153D57', bold=line == 1)
                sheet.row_dimensions[line].height = 25
            for start, end, label, fill in ((2, last_native, 'Данные Банка России', '215B78'),
                                           (last_native + 1, last, 'Расчёт Stratbox', '945000')):
                if start < end:
                    sheet.merge_cells(start_row=3, start_column=start, end_row=3, end_column=end)
                marker = sheet.cell(3, start, label)
                marker.fill = PatternFill('solid', fgColor=fill)
                marker.font = Font(color='FFFFFF', bold=True)
                marker.alignment = Alignment(horizontal='center')
            sheet.row_dimensions[4].height = 145
            for index, label in enumerate(('Территория', *value['headers']), 1):
                cell = sheet.cell(4, index, label)
                cell.fill = PatternFill('solid', fgColor=_DERIVED if index > last_native else 'D5EAF3')
                cell.font = Font(name='Times New Roman', size=11, bold=True)
                cell.alignment = Alignment(horizontal='center', vertical='center', wrap_text=True)
                if index > 1:
                    sheet.column_dimensions[get_column_letter(index)].width = 20
            for line, (label, kind, amounts) in enumerate(rows, 5):
                checkpoint()
                total = kind in ('country_total', 'federal_district_total')
                sheet.cell(line, 1, label)
                for index, (amount, status) in enumerate(amounts, 2):
                    cell = sheet.cell(line, index, amount)
                    cell.number_format = _FORMAT
                    if amount is None:
                        cell.comment = Comment(status, 'Stratbox')
                for index in range(1, last + 1):
                    cell = sheet.cell(line, index)
                    cell.font = Font(name='Times New Roman', size=11, bold=total)
                    if index > last_native or total:
                        cell.fill = PatternFill('solid', fgColor=_DERIVED if index > last_native else 'DCEDF2')
        data = openpyxl_bytes(book, literal_text=True)
    finally:
        book.close()
    _verify_issue(data, value, checkpoint)
    return data


def _verify_issue(data, value, checkpoint):
    from openpyxl import load_workbook
    book = load_workbook(BytesIO(data), data_only=False)
    try:
        _check(book.sheetnames == [name for name, _, _ in value['sheets']])
        for title, caption, rows in value['sheets']:
            checkpoint()
            sheet = book[title]
            _check(sheet.max_row == 4 + len(rows) and sheet.max_column == len(value['headers']) + 1)
            _check(sheet['A1'].value == caption and sheet['A2'].value == _NOTE)
            _check(sheet.cell(3, 2).value == 'Данные Банка России' and
                   sheet.cell(3, value['native'] + 2).value == 'Расчёт Stratbox')
            _check(tuple(cell.value for cell in sheet[4][1:]) == tuple(value['headers']))
            for actual, (label, _, amounts) in zip(sheet.iter_rows(min_row=5), rows, strict=True):
                _check(actual[0].value == label)
                for index, (cell, (expected, status)) in enumerate(zip(actual[1:], amounts, strict=True)):
                    _number(cell, expected)
                    _check(cell.number_format == _FORMAT)
                    _check((cell.fill.fgColor.rgb == '00' + _DERIVED) == (index >= value['native']))
                    if expected is None:
                        _check(cell.comment and cell.comment.text == status)
    finally:
        book.close()
