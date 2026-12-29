"""A carrier never changes the publisher's amount, basis or reporting period."""
from datetime import date
from decimal import Decimal

import pytest

from stratbox.domains.russia.cbr.methods.interpretation.measurement import (
    MeasurementError, parse_header, parse_period, qualify_measurement,
)
from stratbox.domains.russia.cbr.series.regional_finance import FINANCIAL_TABLES
from stratbox.shared.data.observations import PeriodRef


_FLOW = FINANCIAL_TABLES['cbr.corporate_lending.corp_new_loans_subj']
_STOCK = FINANCIAL_TABLES['cbr.funding.funds_org']
_REVISION = 'b' * 64


def test_dates_and_accumulations_require_source_evidence():
    header = parse_header(_FLOW, 'Итого', 'Выдано с начала года, млн руб.',
                          revision=_REVISION, expected_kind='flow')
    point = date(2020, 3, 1)
    args = dict(coordinate='Итого!B3', raw_token='30')
    with pytest.raises(MeasurementError) as error:
        qualify_measurement(header, parse_period(point, period_basis='source_interval'), **args)
    assert error.value.reason == 'flow_period'
    displayed = parse_period(point, number_format='mmm yyyy', period_basis='source_interval')
    qualified = qualify_measurement(header, displayed, **args)
    assert (qualified.kind, qualified.unit, qualified.scale, qualified.period_kind) == (
        'flow', 'RUB', 1_000_000, 'interval')
    assert (qualified.start, qualified.end, qualified.reset) == (date(2020, 1, 1), date(2020, 3, 31), '01-01')
    assert qualified.evidence.revision == _REVISION and qualified.raw_token == '30'
    row = dict(retained_kind='flow', retained_unit='RUB', retained_scale=Decimal(1_000_000))
    with pytest.raises(MeasurementError) as error:
        qualify_measurement(header, displayed, **args, **row)
    assert error.value.reason == 'interval_conflict'
    retained = PeriodRef('interval', start=qualified.start, end=qualified.end)
    assert qualify_measurement(header, retained, **args, **row) == qualified


def test_table_declaration_and_source_header_both_constrain_kind():
    with pytest.raises(MeasurementError) as error:
        parse_header(_STOCK, 'Итого', 'Выдано за месяц, млн руб.', revision=_REVISION, expected_kind='stock')
    assert error.value.reason == 'basis_conflict'
    with pytest.raises(MeasurementError) as error:
        parse_header(_FLOW, 'Итого', 'Средства, млн руб.', revision=_REVISION, expected_kind='stock')
    assert error.value.reason == 'kind_conflict'
