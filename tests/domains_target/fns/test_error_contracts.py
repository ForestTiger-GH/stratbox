"""Historical table validation preserves stable errors and bounded field context."""
from datetime import date

import pytest

from stratbox.domains.fns.domain import DOMAIN
from stratbox.domains.fns.methods.tables import legal_rows
from stratbox.shared.errors import StratboxError


class Sheet:
    def __init__(self, rows):
        self.rows=rows
        self.nrows=len(rows)
        self.ncols=len(rows[0])
    def cell_value(self,row,column):
        return self.rows[row][column]


class Book:
    def __init__(self,sheets):self.sheets=sheets
    def sheet_names(self):return tuple(self.sheets)
    def sheet_by_name(self,name):return self.sheets[name]


def fixture_book(monkeypatch, *, conflicting_header=False, invalid_count=False):
    kinds=tuple(str(1000+index) for index in range(12))
    sheets={'Российская Федерация':Sheet([['Legal kind '+kind,kind] for kind in kinds])}
    for kind in kinds:
        sheets[kind]=Sheet([['A','B','01','02']])
    if conflicting_header:
        sheets[kinds[1]]=Sheet([['A','B','01','99']])
    if invalid_count:
        sheets[kinds[0]]=Sheet([['A','B','01','02'],['01','Region','1.5','2']])
    monkeypatch.setattr(legal_rows,'indicator_plan',lambda sheet:(0,
        {'total':(2,'c01','1'),'ceased_bankruptcy':(3,'c02','2')}))
    return Book(sheets)


def test_conflicting_indicator_number_is_context_not_a_dynamic_code(monkeypatch):
    with pytest.raises(legal_rows.HistoryError) as failure:
        legal_rows.project_book(fixture_book(monkeypatch,conflicting_header=True),date(2020,1,1))
    assert failure.value.code=='fns.source.indicator_code_differs_between_kinds'
    assert dict(failure.value.context)=={'kind':'1001','meaning':'ceased_bankruptcy'}


def test_invalid_source_and_control_counts_have_explicit_declared_codes(monkeypatch):
    with pytest.raises(StratboxError) as source:
        legal_rows.project_book(fixture_book(monkeypatch,invalid_count=True),date(2020,1,1))
    assert source.value.code=='fns.source.source_count_not_integer'
    book=Book({'01':Sheet([['Kind','1000','1.5']])})
    with pytest.raises(StratboxError) as control:
        legal_rows._kind_control(book,('01','Region'),('1000',),
            {'1000':{'total':(2,'c01','1')}},{'1000':{'total':'1'}})
    assert control.value.code=='fns.source.control_value_not_integer'
    specification=DOMAIN.series['fns.1yur'].commands['command.table.interpret']
    declared={ref.code for ref in specification.direct_errors}
    assert {source.value.code,control.value.code}<=declared
