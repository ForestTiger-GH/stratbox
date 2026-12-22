from stratbox.actions.preparation.goals import Goal, Request, Ref
from stratbox.actions.preparation.lowering import lower
from stratbox.actions.preparation.selection import Demand
from stratbox.actions.preparation.sharing import Entrance
from stratbox.actions.preparation.solver import Limits


def test_common_source_union_requires_safe_coverage_and_keeps_writes_separate():
    req = Request((Goal('micro', target='sample', result='aligned', select=('x',)),
                   Goal('register', target='sample', result='records', retain=('records',)),
                   Goal('panel', target='product', result='wiki',
                        inputs={'columns': (Ref('micro', 'dataset'),)})))
    demands = (Demand('micro', 'sample', '2026-01-10', 'wide', ('x',), ('z',), partition='a'),
               Demand('register', 'sample', '2026-01-10', 'compact', ('x', 'y'), partition='a'),
               Demand('panel', product='product'))
    choices = (Entrance('records', rejection='missing_control'), Entrance('external', 'a'))
    graph = lower(req, demands, {'micro': choices, 'register': choices}, 'policy')
    kinds = [s.kind for s in graph.steps]
    assert kinds.count('fetch') == kinds.count('extract') == kinds.count('save_records') == 1
    assert kinds.count('project') == 2
    assert graph.routes[0].mask == ('x', 'z', 'y')
    assert graph.outputs[1].writes[0] not in graph.steps[graph.outputs[-1].value].requires
    assert graph.routes[0].eliminated


def test_budget_does_not_invent_a_successful_plan():
    req = Request((Goal('a', target='sample', result='records'),), limits=Limits(joins=1))
    demand = Demand('a', 'sample', '2026-01-10', 'compact', ('x',), partition='a')
    graph = lower(req, (demand,), {'a': (Entrance('external', 'a'),)}, 'policy')
    assert graph.routes[0].rejection == 'budget_exhausted'
    assert [s.kind for s in graph.steps] == ['gap']
