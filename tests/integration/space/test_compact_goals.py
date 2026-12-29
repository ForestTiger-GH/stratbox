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


def test_population_mix_replays_csv_and_isolates_a_failed_municipal_check(tmp_path):
    from tests.integration.space.test_population_records import january
    from stratbox.domains.russia.rosstat.common.population.editions import BULLETIN
    issue = '2024'
    data = january(2024, broken=True)
    source = Goal('book', target=BULLETIN, issue=issue, result='originals',
                  inputs={'material': data})
    roles = tuple(Goal(role, target=BULLETIN, issue=issue, result='records', table=role,
                       inputs={'material': Ref('book', 'material')},
                       retain=('records',) if role == 'regions' else ())
                  for role in ('regions', 'municipalities', 'averages'))
    with DataSpace.open(tmp_path, mode='offline') as space:
        with space.run(space.preflight(Request((source, *roles), forbid=('originals',)))) as run:
            stock = run.goal('regions').output('dataset')
            assert len(stock) == 87 and tuple(stock[0]) == ('region', 'total', 'urban', 'rural')
            assert len(run.goal('averages').output('dataset')) == len(stock)
            assert not run.goal('municipalities').accepted('dataset')
            ref, = run.goal('regions').output('group')
            assert space.read(ref).splitlines()[0] == b'region,total,urban,rural'
        assert not space.store.list('originals')
    read = Goal('r', target=BULLETIN, issue=issue, result='records', table='regions')
    align = Goal('a', target=BULLETIN, issue=issue, result='aligned', table='regions',
                 select=('population.urban',))
    with DataSpace.open(tmp_path, mode='offline') as space:
        with space.run(space.preflight(Request((read, align), read_from=('records',)))) as run:
            assert run.goal('r').output('dataset') == stock
            projected = run.goal('a').output('dataset')
            assert len(projected.rows) == 87
            assert all(row['metric'] == 'population.urban' and row['period'] == '2024-01-01'
                       and row['value'] == 300 for row in projected.rows)
