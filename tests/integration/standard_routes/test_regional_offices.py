"""Cross-check office statements, source records, archived tables and actual observation dates."""

import csv
from datetime import date
from io import BytesIO, StringIO
from types import SimpleNamespace

from openpyxl import Workbook
import pytest

from stratbox.actions.products.regional_mart.periods.catalog import BANK, BANK_NUMBERS, SECTOR, calendar
from stratbox.actions.products.regional_mart.periods.inputs.offices import extract
from stratbox.shared.reference.geography.regional import ROWS, resolve_row
from tests.unit.cbr_offices.helpers import HTML

_COUNTRY = 'Российская Федерация'
_RU = 'sb-ru:ru@source-declared'
_HEAD = ('source_row', 'section_label', 'Регион', 'Головной офис', 'Филиалы', 'Представительства')
_OLD = (*_HEAD, 'Дополнительные офисы', 'Операционные кассы вне кассового узла',
        'Кредитно-кассовые офисы', 'Операционные офисы', 'Передвижные пункты кассовых операций')
_NEW = (*_HEAD, 'Дополнительные офисы', 'Мобильные офисы')
_BANK = ('source_row', 'section_label', 'Регион', 'Наименование КО', 'Рег. № КО',
         'Головные офисы', 'Филиалы', 'Допофисы', 'Всего подразделений')


def _csv(*rows):
    data = StringIO(newline='')
    csv.writer(data, lineterminator='\n').writerows(rows)
    return data.getvalue().encode()


def _probe(data, day, *, target=SECTOR, name='archive.csv', schema=''):
    source = SimpleNamespace(target=target, name=name, day=day, basis='archive', schema=schema, data=lambda: data)
    observations, messages = {}, []

    def emit(metric, row, period, value, **details):
        assert (metric, row) not in observations
        assert details['coordinate'] and details['source_date'] == day
        observations[metric, row] = SimpleNamespace(value=value, period=period, **details)

    sink = SimpleNamespace(months=calendar(date(2026, 12, 31))['monthly'], warn=messages.append, emit=emit,
                           row=lambda label, **kw: resolve_row(label, source=target, **kw))
    extract(source, sink)
    return observations, messages


@pytest.mark.parametrize('day,period,header,numbers,stationary,mobile', [
    (date(2020, 1, 1), date(2019, 12, 31), _OLD, (1, 1, 500, 1, 1, 1, 1, 1), 6, 1),
    (date(2022, 3, 1), date(2022, 2, 28), _OLD, (364, 470, 161, 18480, 614, 1970, 4638, 290), 26536, 290),
    (date(2022, 4, 1), date(2022, 3, 31), (*_HEAD, 'Дополнительные офисы1', _OLD[-1]),
     (365, 467, 161, 25486, 287), 26318, 287),
    (date(2023, 10, 1), date(2023, 9, 30), (*_NEW[:-1], 'Мобильные офисы*'),
     (360, 430, 132, 23842, 308), 24632, 308),
    (date(2026, 12, 1), date(2026, 11, 30), _NEW, (358, 362, 37, 20460, 463), 21180, 463),
])
def test_dated_sector_columns_exclude_representatives(day, period, header, numbers, stationary, mobile):
    values, warnings = _probe(_csv(header, (4, '', _COUNTRY, *numbers)), day)
    assert not warnings
    assert {v.period for v in values.values()} == {period}
    assert values['offices.stationary', _RU].value == stationary
    assert values['offices.mobile', _RU].value == mobile
    assert values['offices.total_service', _RU].value == stationary + mobile
    assert values['offices.total_service', _RU].status == 'calculated'


def test_bad_token_is_local_to_one_mobile_value_and_its_sum():
    data = _csv(_NEW, (4, '', _COUNTRY, 1, 2, 3, 4, 0), (5, '', 'Тюменская область', 1, 2, 3, 4, '4**'),
                (6, '', 'в том числе: Ханты-Мансийский АО - Югра', 0, 1, 0, 0, 1),
                (7, '', 'Ямало-Ненецкий АО', 0, 0, 0, 1, 1),
                (8, '', 'Тюменская область без учета: Ханты-Мансийский АО - Югра, Ямало-Ненецкий АО',
                 1, 1, 3, 3, 2))
    values, warnings = _probe(data, date(2026, 8, 1))
    row = 'sb-ru:tyumen@with-khmao-yanao'
    assert len(warnings) == 1 and '4**' in warnings[0]
    assert values['offices.stationary', row].value == 7
    assert values['offices.mobile', row].status == 'parse_error'
    assert values['offices.mobile', row].raw == '4**'
    assert values['offices.total_service', row].value is None
    assert values['offices.mobile', 'sb-ru:tyumen@without-khmao-yanao'].value == 2
    assert values['offices.mobile', _RU].value == 0


def test_incomplete_staff_categories_never_reuse_the_modern_formula_before_transition():
    values, warnings = _probe(_csv(_NEW, (4, '', _COUNTRY, 1, 2, 3, 4, 5)), date(2022, 3, 1))
    assert warnings and list(values) == [('offices.mobile', _RU)]
    wrong = (*_HEAD, 'Дополнительные офисы7', 'Мобильные офисы')
    values, warnings = _probe(_csv(wrong, (4, '', _COUNTRY, 1, 2, 3, 4, 5)), date(2026, 3, 1))
    assert warnings and ('offices.stationary', _RU) not in values


def test_sector_xlsx_and_retained_records_agree_with_the_wide_table():
    book = Workbook()
    sheet = book.active
    sheet.append(['Данные по состоянию на 01.12.2026'])
    sheet.append(_NEW[2:])
    counts = (358, 362, 37, 20460, 463)
    for label in [_COUNTRY, *(r.display_ru for r in ROWS if r.map_0105a)][:32]:
        sheet.append([label, *counts])
    buf = BytesIO()
    book.save(buf)
    book.close()
    day = date(2026, 12, 1)
    records = _csv(('subject_namespace', 'subject', 'metric', 'period', 'period_kind', 'unit', 'scale',
                    'value', 'value_status', 'raw_token', 'evidence_ref'),
                   *(('cbr.published_territory', _COUNTRY, h.casefold(), day, 'as_of', 'count', '',
                      n, 'reported', n, 'sha256:example#row:3') for h, n in zip(_NEW[3:], counts)))
    xlsx, _ = _probe(buf.getvalue(), day, name='sector.xlsx')
    stored, _ = _probe(records, day, schema='source-observations.v1')
    wide, _ = _probe(_csv(_NEW, (4, '', _COUNTRY, *counts)), day)
    assert len(stored) == len(wide) == 3
    for key in wide:
        assert xlsx[key].value == stored[key].value == wide[key].value
    with pytest.raises(ValueError):
        _probe(records, date(2026, 11, 1), schema='source-observations.v1')


def test_peers_keep_actual_midmonth_dates_and_missing_or_reported_zero():
    rows = [(i + 3, '', 'г. Москва', f'Bank {n}', n, '', '', 1, i) for i, n in enumerate(BANK_NUMBERS)]
    data = _csv(_BANK, *rows, (99, '', 'г. Москва', 'Another', 1110, 1, 2, 3, 6),
                (100, '', 'Белгородская область', 'Bank 1481', 1481, 1, 2, 3, ''))
    day = date(2026, 12, 16)
    values, _ = _probe(data, day, target=BANK, schema='cbr.bank-offices.wide.v1')
    assert len(values) == 13
    assert {o.period for o in values.values()} == {day}
    assert values['offices.bank.1481.stationary', 'sb-ru:moscow@subject'].value == 0
    assert values['offices.bank.1481.stationary', 'sb-ru:belgorod@subject'].value is None
    assert all(row != _RU for _, row in values)


def test_bank_html_uses_registration_number_and_source_total():
    data = HTML.read_bytes().replace(b'3349', b'1481')
    values, _ = _probe(data, date(2026, 11, 30), target=BANK, name='cstat.html')
    assert len(values) == 1
    assert values['offices.bank.1481.stationary', 'sb-ru:belgorod@subject'].value == 19


def test_missing_bank_total_and_duplicate_bank_region_are_invalid():
    row = (4, '', 'г. Москва', 'Bank', 1481, 1, 2, 3, 6)
    with pytest.raises(ValueError, match='published bank office total'):
        _probe(_csv(_BANK[:-1], row[:-1]), date(2026, 11, 30), target=BANK)
    with pytest.raises(ValueError, match='Duplicate bank'):
        _probe(_csv(_BANK, row, (5, *row[1:])), date(2026, 11, 30), target=BANK)
