"""Exact conversions and deterministic closure, without loading a real currency series."""
from decimal import Decimal, localcontext

import pytest

from stratbox.shared.data.harmonisation.evaluate import convert, closure
from stratbox.shared.data.harmonisation.specs import RuleSpec


def test_exact_millions_to_billions():
    with localcontext() as context:
        context.prec = 3
        assert convert(123456789, 'RUB', 10**6, 'RUB', 10**9) == Decimal('123456.789')
        assert convert(0, 'RUB', 10**6, 'RUB', 10**9) == 0
    for target, scale in (('USD', 1), ('RUB', 3), ('RUB', 0)):
        with pytest.raises(ValueError):
            convert(1, 'RUB', 1, target, scale)


def test_declared_closure():
    graph = {key: RuleSpec(key, key, key, 'test', prerequisites=parents) for key, parents in
             [('role', ()), ('quantity', ('role',)), ('aligned_date', ())]}
    assert closure(graph, ('aligned_date',)) == ('aligned_date',)
    assert closure(graph, ('quantity',)) == ('role', 'quantity')
    with pytest.raises(ValueError):
        closure(graph, ('other',))
