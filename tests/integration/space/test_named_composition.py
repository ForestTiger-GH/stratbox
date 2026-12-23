"""Composed goals share values, never an ambient storage or network grant."""
import pytest

from stratbox.sdk import DataSpace, Goal, Request, Ref
from stratbox.sdk.space.planning.named import bind, intent
from tests.domains_target.minfin.test_matrix import HEADLINES
from tests.domains_target.minfin.test_static_domain import workbook

SOURCE = 'minfin.fedbud.annex3.monthly'


def test_scenario_references_share_one_producer_and_keep_two_results(tmp_path):
    source = Goal('ytd', target=SOURCE, issue='2026-10-09', result='records',
                  inputs={'material': workbook(HEADLINES, headers=('Jan-11', 'Feb-11')).data})
    def calculation(key):
        return Goal(key, action='scenario.analysis.prepare', target='minfin.budget.period_flows',
                    inputs={'dataset': Ref('ytd', 'dataset')},
                    parameters={'calculation': 'operation.calculate.flow'})
    req = Request((calculation('first'), source, calculation('second')), network='offline')
    with DataSpace.open(tmp_path, mode='offline') as space:
        graph = bind(space, intent(space, req))
        assert graph.outputs[0].value == graph.outputs[2].value
        with space.run(space.preflight(req)) as result:
            assert result.goal('first').output('dataset').identity == result.goal('second').output('dataset').identity
            work = result.manifest['work']
            assert work['observed']['project_rows'] == 6 and work['observed']['extracted_tables'] == 1
            assert work['logical_goals'] == 3 and work['admitted']['call'] == 1
            assert work['settled_steps'] == work['planned_steps']


@pytest.mark.parametrize('bad', [
    {'inputs': {'location': '.'}},
    {'inputs': {'material': b'body'}, 'parameters': {'result_port': 'reference'}}, {'inputs': {'material': b'body', 'destination': 'path'}},
    {'inputs': {'material': b'body'}, 'parameters': {'ingest': True}},
    {'action_id': 'scenario.release.publish', 'inputs': {}},
    {'action_id': 'scenario.analysis.prepare', 'inputs': {'dataset': b'body'},
     'parameters': {'calculation': 'operation.product.retain'}},
])
def test_nested_members_cannot_expand_authority(tmp_path, bad):
    req = Request((Goal('cascade', action='cascade.sources.refresh', inputs={'members': (bad,)}),))
    with DataSpace.open(tmp_path, mode='offline') as space:
        with pytest.raises(ValueError, match='bound_authority'):
            intent(space, req)
