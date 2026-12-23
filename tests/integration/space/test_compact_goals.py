"""Exercise the public planner without contacting publishers."""
import pytest

from stratbox.sdk import DataSpace, Goal, Ref, Request
from stratbox.sdk.space.planning.named import bind, intent


def test_one_fiscal_discovery_per_family_with_independent_selections(tmp_path):
    targets = tuple('minfin.fedbud.annex3.' + f for f in ('monthly', 'quarterly', 'annual'))
    request = Request(tuple(Goal('b' + str(i), target=name, result='records', table='budget')
                            for i, name in enumerate(targets)),
                      network='registered', read_from=('external',))
    with DataSpace.open(tmp_path, network='registered') as space:
        if not all(space.network_allowed(name) for name in targets):
            pytest.skip('External providers are unavailable in this host profile')
        graph = bind(space, intent(space, request))
        assert not any(route.rejection for route in graph.routes)
        assert [step.kind for step in graph.steps].count('index') == 1
        assert [step.kind for step in graph.steps].count('check') == 3
        assert [step.kind for step in graph.steps].count('extract') == 3


def test_one_population_release_returns_two_roles_and_saves_only_one(tmp_path):
    target = 'rosstat.population_municipalities'
    source = Goal('book', target=target, issue='2024', result='originals',
                  inputs={'material': b'preview only'})
    roles = tuple(Goal(role, target=target, issue='2024', result='records', table=role,
                       inputs={'material': Ref('book', 'material')},
                       retain=('records',) if role == 'municipalities' else ())
                  for role in ('regions', 'municipalities'))
    request = Request((*roles, source), network='offline', forbid=('originals', 'wiki'))
    with DataSpace.open(tmp_path, mode='offline') as space:
        graph = bind(space, intent(space, request))
        assert not any(route.rejection for route in graph.routes)
        assert [step.kind for step in graph.steps].count('extract') == 1
        assert set(graph.routes[0].mask) == {'regions', 'municipalities'}
        assert not graph.outputs[0].writes and not graph.outputs[2].writes
        assert len(graph.outputs[1].writes) == 1
        assert not space.store.list('records')


def test_mixed_issue_material_reference_is_refused(tmp_path):
    target = 'rosstat.population_municipalities'
    request = Request((Goal('book', target=target, issue='2024', result='originals'),
                       Goal('bad', target=target, issue='2023', result='records',
                            inputs={'material': Ref('book', 'material')})))
    with DataSpace.open(tmp_path, mode='offline') as space:
        with pytest.raises(ValueError, match='material_reference_mismatch'):
            intent(space, request)
