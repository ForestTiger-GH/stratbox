"""Historical and comparable amounts stay separate after alignment."""
from dataclasses import replace
from decimal import Decimal
from types import SimpleNamespace

import pytest

from stratbox.domains.russia.cbr.common.contracts import MappingRules
from stratbox.domains.russia.cbr.common.escrow_indicators import BALANCE, CONTRACTS, SOURCE
from stratbox.domains.russia.cbr.methods.alignment.project_finance import align
from stratbox.shared.data.datasets.models import SourceDataset
from stratbox.shared.errors import StratboxValueError


def _survey(issue, contracts, balance, early=False):
    def row(metric, unit, scale, kind, value):
        return dict(metric=metric, reporting_date=issue, period=issue, period_kind='as_of',
                    subject='Итого по РФ', subject_namespace='cbr.published_territory',
                    dimensions=(('source_period_basis', 'as_of'),), unit=unit,
                    scale=scale, measure_kind=kind, value=Decimal(value), raw_token=value)
    rows = (
        row('historical_credit_contracts_count' if early else 'active_credit_contracts_count',
            'count', 1, 'count', contracts),
        row('historical_escrow_balance_mln_rub' if early else 'escrow_balance_mln_rub',
            'RUB', 1_000_000, 'stock', balance),
    )
    return SourceDataset(SOURCE, rows, {'source': 'escrow'}, issue)


def _align(dataset):
    return align({'dataset': dataset}, MappingRules(SOURCE), SimpleNamespace(checkpoint=lambda: None))['dataset']


def test_october_and_december_are_different_populations():
    earlier = _survey('2020-10-01', '1912', '730492.3', early=True)
    assert _align(earlier).rows == earlier.rows
    native = _survey('2020-12-01', '2026', '1019371.5')
    aligned = _align(native)
    count, balance = aligned.rows
    assert (count['metric'], count['value']) == (CONTRACTS.id, 2026)
    assert (balance['metric'], balance['value']) == (BALANCE.id, Decimal('1019.3715'))
    assert balance['scale'] == 1_000_000_000 and balance['source_scale'] == 1_000_000
    assert native.rows[1]['value'] == balance['source_value'] == Decimal('1019371.5')
    assert set(balance['indicator_titles']) == {'ru', 'en'}
    with pytest.raises(StratboxValueError):
        _align(aligned)


def test_november_only_admits_active_contracts():
    count, balance = _align(_survey('2020-11-01', '100', '5')).rows
    assert count['metric'] == CONTRACTS.id
    assert balance['metric'] == 'escrow_balance_mln_rub'


def test_row_dates_cannot_override_the_source_issue():
    native = _survey('2020-12-01', '2026', '1019371.5')
    with pytest.raises(StratboxValueError) as caught:
        _align(replace(native, issue_id='2020-11-01'))
    assert caught.value.code == 'cbr.issue_input_conflict'
