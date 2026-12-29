"""Finite numeric OOXML tokens survive without a float serialization step."""
from datetime import date
from decimal import Decimal
from io import BytesIO
from types import SimpleNamespace
from xml.etree import ElementTree as ET
from zipfile import ZipFile

import openpyxl
import pytest

from stratbox.core.formats.spreadsheets.workbook_bytes import openpyxl_bytes, set_cell_value
from stratbox.shared.errors import StratboxValueError

NS = {'s': 'http://schemas.openxmlformats.org/spreadsheetml/2006/main'}


def cells(raw):
    with ZipFile(BytesIO(raw)) as archive:
        root = ET.fromstring(archive.read('xl/worksheets/sheet1.xml'))
    return {cell.attrib['r']: cell for cell in root.findall('.//s:sheetData/s:row/s:c', NS)}


@pytest.mark.parametrize('value', (
    Decimal('67.599999999999994'),
    Decimal('2632.8999999999996'),
    Decimal('2953.2000000000007'),
    Decimal('123456789012345678901234567890.123456789'),
    Decimal('1.234567890123456789E+100'),
    Decimal('-1.2300E-25'),
    Decimal('-0.00'),
    Decimal('0E+25'),
    Decimal('0'),
    123456789012345678901234567890123456789,
    -9007199254740993,
    0,
))
def test_numeric_cell_preserves_exact_token_sign_exponent_and_format(value):
    book = openpyxl.Workbook()
    try:
        cell = book.active['A1']
        cell.number_format = '0.00'
        set_cell_value(cell, value)
        raw = openpyxl_bytes(book, literal_text=True)
        encoded = cells(raw)['A1']
        assert encoded.attrib['t'] == 'n'
        assert encoded.find('s:f', NS) is None
        token = encoded.find('s:v', NS).text
        expected = Decimal(value) if type(value) is int else value
        assert token == str(expected)
        assert Decimal(token).as_tuple() == expected.as_tuple()
        assert cell.number_format == '0.00'
        # A normal Excel reader still recognizes a number, including tokens
        # beyond its own binary64 display precision.
        reopened = openpyxl.load_workbook(BytesIO(raw), data_only=True)
        try:
            assert reopened.active['A1'].data_type == 'n'
            assert reopened.active['A1'].number_format == '0.00'
        finally:
            reopened.close()
    finally:
        book.close()


@pytest.mark.parametrize('value', (Decimal('NaN'), Decimal('sNaN'), Decimal('Infinity'), Decimal('-Infinity')))
def test_nonfinite_decimal_is_refused_before_cell_mutation(value):
    book = openpyxl.Workbook()
    try:
        cell = book.active['A1']
        cell.value = 'unchanged'
        with pytest.raises(StratboxValueError, match='cells.scalar_unsupported'):
            set_cell_value(cell, value)
        assert cell.value == 'unchanged' and cell.data_type == 's'
    finally:
        book.close()


def test_numeric_token_is_refused_before_public_setter_truncation():
    book = openpyxl.Workbook()
    try:
        cell = book.active['A1']
        cell.value = 'unchanged'
        with pytest.raises(StratboxValueError, match='workbook.numeric_token_limit'):
            set_cell_value(cell, Decimal('9' * 32768))
        assert cell.value == 'unchanged' and cell.data_type == 's'
    finally:
        book.close()


def test_ordinary_boolean_text_and_explicit_decimal_as_text_keep_their_types():
    book = openpyxl.Workbook()
    try:
        sheet = book.active
        set_cell_value(sheet['A1'], True)
        set_cell_value(sheet['A2'], '=1+2')
        set_cell_value(sheet['A3'], str(Decimal('12345678901234567890.00')))
        encoded = cells(openpyxl_bytes(book, literal_text=True))
        assert encoded['A1'].attrib['t'] == 'b'
        assert encoded['A2'].attrib['t'] == 'inlineStr'
        assert encoded['A2'].find('s:f', NS) is None
        assert encoded['A3'].attrib['t'] == 'inlineStr'
        assert encoded['A3'].find('s:is/s:t', NS).text == '12345678901234567890.00'
    finally:
        book.close()


def test_kep2_renderer_uses_exact_numeric_cells_in_all_three_native_blocks():
    from stratbox.domains.russia.rosstat.methods.rendering.monthly import render_monthly_workbook
    from stratbox.shared.data.datasets.models import SourceDataset
    from stratbox.shared.data.products import View
    values = (Decimal('67.599999999999994'), Decimal('2632.8999999999996'), Decimal('-0.00'))
    measures = ('absolute', 'year_on_year_index', 'previous_period_index')
    rows = tuple({'indicator_id': 'investment', 'measure': measure, 'frequency': 'monthly',
        'period_end': date(2026, 1, 31), 'display_date': date(2026, 2, 1), 'value': value}
        for measure, value in zip(measures, values))
    dataset = SourceDataset('rosstat.short_term_indicators', rows)
    view = View(dataset, {'view_id': 'rosstat.kep2.monthly',
        'workbook_settings': {'include_evidence': False, 'include_metadata': False}})
    context = SimpleNamespace(parameters={}, checkpoint=lambda: None)
    product = render_monthly_workbook({'view': view}, {}, context)['product']
    encoded = cells(product.data)
    for coordinate, expected in zip(('C2', 'C4', 'C6'), values):
        assert encoded[coordinate].attrib['t'] == 'n'
        assert encoded[coordinate].find('s:v', NS).text == str(expected)


@pytest.mark.parametrize(('value', 'code'), (
    (Decimal('Infinity'), 'cells.scalar_unsupported'),
    (Decimal('9' * 32768), 'workbook.numeric_token_limit'),
))
def test_selected_kep2_sdk_renderer_reports_its_declared_numeric_refusals(value, code):
    from stratbox.sdk import StrategyBox
    from stratbox.shared.data.datasets.models import SourceDataset
    from stratbox.shared.data.products import View
    dataset = SourceDataset('rosstat.short_term_indicators', ({
        'indicator_id': 'investment', 'measure': 'absolute', 'frequency': 'monthly',
        'period_end': date(2026, 1, 31), 'display_date': date(2026, 2, 1), 'value': value},))
    view = View(dataset, {'view_id': 'rosstat.kep2.monthly',
        'workbook_settings': {'include_evidence': False, 'include_metadata': False}})
    with StrategyBox() as box:
        with box.invoke('command.product.render', target='rosstat.kep2.monthly',
                inputs={'view': view}, parameters={'format': 'xlsx'}) as result:
            assert result.outcome == 'failed'
            codes = {item.code for item in result.diagnostics}
            assert code in codes
            assert not any('undeclared' in item for item in codes)
            assert not result.effects
