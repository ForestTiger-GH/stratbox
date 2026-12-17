"""Differences and calendar-year totals on the production regional evidence store."""

from calendar import monthrange
from contextlib import closing
from datetime import date
from decimal import Decimal
import json

import pytest

from stratbox.actions.products.regional_mart.derived import derive
from stratbox.actions.products.regional_mart.evidence import Matrix, Sink, Source


ROW = 'sb-ru:belgorod@subject'
OTHER = 'sb-ru:adygea@subject'


def _insert(matrix, metric, day, value, *, row=ROW):
    target, = matrix.bindings[metric]
    source = Source(target, 'source-observations.v1', 'records', 'sample.csv',
                    day.isoformat(), None, day)
    ordinal = len(matrix.sources)
    matrix.sources.append(source)
    sink = Sink(matrix, source, ordinal)
    sink.emit(metric, row, day, value, coordinate='A1',
              status='observed' if value is not None else 'suppressed')


@pytest.mark.parametrize('profile', ['ru-core', 'ru-macro', 'ru-full'])
def test_non_ddu_and_opening_ytd_use_hidden_inputs_and_selected_profile(tmp_path, profile):
    opening = date(2019, 12, 31)
    with closing(Matrix(tmp_path, profile, opening, 'synthetic', lambda: None)) as matrix:
        for month in range(1, 13):
            end = date(2019, month, monthrange(2019, month)[1])
            for group, amount, count in [('all', '12.8', 5), ('ddu', '2.7', 1)]:
                _insert(matrix, f'mortgage.{group}.issued.total', end, amount)
                _insert(matrix, f'mortgage.{group}.count.total', end, count)
        derive(matrix)
        assert matrix.axes['monthly'] == (opening,)
        assert matrix.facts('mortgage.non_ddu.issued.total', ROW)[opening] == Decimal('10.1')
        assert matrix.facts('mortgage.non_ddu.count.total', ROW)[opening] == 4
        for group, amount, count in [('all', '153.6', 60), ('ddu', '32.4', 12), ('non_ddu', '121.2', 48)]:
            assert matrix.facts(f'mortgage.{group}.issued_ytd.total', ROW) == {opening: Decimal(amount)}
            assert matrix.facts(f'mortgage.{group}.count_ytd.total', ROW) == (
                {opening: count} if profile == 'ru-full' else {})
        record, = matrix.db.execute(
            "SELECT coordinate FROM cells WHERE metric = 'mortgage.non_ddu.issued_ytd.total'").fetchone()
        inputs = json.loads(record)
        assert len(inputs) == 12 and inputs[0] == ['mortgage.non_ddu.issued.total', '2019-01-31']


def test_differences_require_both_operands_never_clamp_and_preserve_zero(tmp_path):
    day = date(2020, 1, 31)
    with closing(Matrix(tmp_path, 'ru-core', day, 'synthetic', lambda: None)) as matrix:
        for measure, total, ddu in [('debt', 20, 20), ('overdue', 2, 3), ('debt_with_claims', 40, 8),
                                    ('issued', 80, None)]:
            _insert(matrix, f'mortgage.all.{measure}.total', day, total)
            _insert(matrix, f'mortgage.ddu.{measure}.total', day, ddu)
        _insert(matrix, 'mortgage.all.claims.total', day, 9)
        _insert(matrix, 'mortgage.ddu.claims.total', day, 3, row=OTHER)
        derive(matrix)
        assert matrix.facts('mortgage.non_ddu.debt.total', ROW) == {day: 0}
        assert matrix.facts('mortgage.non_ddu.overdue.total', ROW) == {day: None}
        assert matrix.facts('mortgage.non_ddu.debt_with_claims.total', ROW) == {day: 32}
        assert not matrix.facts('mortgage.non_ddu.claims.total', ROW)
        assert not matrix.facts('mortgage.non_ddu.issued.total', ROW)
        assert not matrix.facts('mortgage.non_ddu.issued_ytd.total', ROW)
        assert len(matrix.warnings) == 1


def test_credit_ytd_all_perimeters_stop_on_gaps_restart_in_january(tmp_path):
    jan, feb, mar, next_jan = date(2020, 1, 31), date(2020, 2, 29), date(2020, 3, 31), date(2021, 1, 31)
    with closing(Matrix(tmp_path, 'ru-core', next_jan, 'synthetic', lambda: None)) as matrix:
        keys = [f'credit.{group}.issued.{currency}' for group in ('corp', 'sme', 'sme_ip', 'apk', 'households')
                for currency in ('total', 'rub', 'source_fx')]
        for source in keys:
            for day, value in [(jan, 1), (feb, 0), (mar, 2), (next_jan, 9)]:
                if day == feb and source.endswith('.rub'):
                    continue
                _insert(matrix, source, day, None if day == feb and source.endswith('.source_fx') else value)
        derive(matrix)
        for source in keys:
            expected = {jan: 1, next_jan: 9}
            if source.endswith('.total'):
                expected.update({feb: 1, mar: 3})
            assert matrix.facts(source.replace('.issued.', '.issued_ytd.'), ROW) == expected
