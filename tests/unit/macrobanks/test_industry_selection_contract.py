"""Shared publication controls and purpose-specific sector selection."""
from decimal import Decimal

import pytest

from stratbox.domains.russia.cbr.common.industry_formulas import (
    AGRICULTURE, FORESTRY_AGRICULTURE, FOOD, MACHINERY, WOOD, amount, terms, fields_for,
)
from stratbox.domains.russia.cbr.methods.tables.corporate_lending.debt.selection import resolve_industry_codes
from stratbox.domains.russia.cbr.methods.tables.corporate_lending.industry.contracts import IndustrySelection


def test_arithmetic_roles_and_release_controls_are_distinct():
    assert len(fields_for('apk', use='arithmetic')) == 4
    assert len(fields_for('apk', 'lpk', use='arithmetic')) == 5
    assert dict(terms('apk', 'regional'))[AGRICULTURE] == 0
    assert AGRICULTURE not in dict(terms('apk', 'arithmetic'))
    assert dict(terms('lpk', 'regional'))[AGRICULTURE] == -1
    assert set(resolve_industry_codes(IndustrySelection(('lpk',)))) == {AGRICULTURE, FORESTRY_AGRICULTURE, WOOD}
    assert set(resolve_industry_codes(IndustrySelection(('apk',)))) == {
        AGRICULTURE, FORESTRY_AGRICULTURE, WOOD, FOOD, MACHINERY,
    }


def test_one_exact_linear_evaluator_for_stocks_and_flows():
    values = {AGRICULTURE: 70, FORESTRY_AGRICULTURE: 100, WOOD: 20,
              FOOD: Decimal('30.000000000000000000000000001'), MACHINERY: 10}
    assert amount(terms('lpk', 'regional'), values) == 50
    assert amount(terms('apk', 'regional'), values) == Decimal('160.000000000000000000000000001')
    with pytest.raises(ValueError):
        amount(terms('apk', 'regional'), {**values, FOOD: Decimal('NaN')})
