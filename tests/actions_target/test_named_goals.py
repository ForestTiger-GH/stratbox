"""Portable intent and dependency budget independently of the managed SDK."""
from datetime import datetime, timezone

import pytest

from stratbox.actions.preparation.goals import Goal, Members, Ref, Request, ordered
from stratbox.actions.preparation.solver import Limits


def test_freeze_role_closure_and_topological_order():
    original = {'columns': [Ref('a', 'dataset')]}
    product = Goal('b', result='wiki', target='table', inputs=original)
    package = Goal('c', action='operation.delivery.zip',
                   inputs={'selection': Members(Ref('b', 'representation'))})
    request = Request((package, product, Goal('a', result='records', target='source')),
                      known_at='2026-01-01T03:00:00+03:00')
    original['columns'].clear()
    assert request.known_at == datetime(2026, 1, 1, tzinfo=timezone.utc)
    assert [g.key for g in ordered(request)] == ['a', 'b', 'c']
    assert [g.key for g in request.goals] == ['c', 'b', 'a']
    with pytest.raises(TypeError):
        product.inputs['columns'] = ()


def test_refuse_cycle_missing_port_and_unbounded_join():
    producer = Goal('a', result='records', target='source')
    consumer = Goal('b', result='wiki', target='product', inputs={'columns': (Ref('a', 'dataset'),)})
    with pytest.raises(ValueError, match='budget_exhausted'):
        Request((producer, consumer), limits=Limits(depth=1))
    with pytest.raises(ValueError, match='cycle'):
        Request((consumer, Goal('a', action='operation.test', inputs={'b': Ref('b', 'representation')})))
    with pytest.raises(ValueError, match='unknown_port'):
        Request((producer, Goal('c', action='operation.delivery.zip',
                                inputs={'selection': Members(Ref('a', 'group'))})))
    with pytest.raises(ValueError, match='empty_selection'):
        Goal('a', result='records', target='source', select=())
    with pytest.raises(ValueError, match='retention_conflict'):
        Request((producer,), retain=('records',), forbid=('records',))
