"""Property closure and predicate admission are observable before opening a file."""
import json

from stratbox.sdk import DataSpace, Goal, Request
from .fixtures import SME, SME_DAY
from .qualified_fixture import complete_sme


def test_catalog_profile_drives_transient_wiki_rules(tmp_path):
    with DataSpace.open(tmp_path, mode='offline') as space:
        bound = space.preflight(Request((
            Goal('aligned', target=SME, issue=SME_DAY, result='wiki', profile='aligned',
                 inputs={'material': complete_sme()}),
            Goal('date', target=SME, issue=SME_DAY, result='standardised',
                 parameters={'properties': ('aligned_date',)}, inputs={'material': complete_sme()}),
        ), forbid=('records', 'originals', 'wiki')))
        graph, = bound.resolutions
        assert 'comparable' in graph.routes[0].demand.properties
        assert 'territory' in graph.routes[0].demand.properties
        assert graph.routes[1].demand.properties == ('aligned_date',)
        full, = (step for step in graph.steps if step.action == 'operation.observations.align')
        date_only, = (step for step in graph.steps if step.action == 'operation.observations.standardise')
        assert full.requires == (date_only.index,)
        assert not any(step.kind.startswith('save') for step in graph.steps)
        assert not space.store.list()


def test_no_cross_product_or_widening_of_a_saved_predicate(tmp_path):
    data = json.loads(complete_sme())
    data.append(dict(data[-1], ssrf='01', name='Республика Адыгея', cnt_name='Республика Адыгея'))
    material = json.dumps(data, ensure_ascii=False).encode()
    common = dict(target=SME, issue=SME_DAY, result='records', profile='R3')
    goals = (Goal('a', regions=('71',), select=('M04',), inputs={'material': material},
                  retain=('records',), **common),
             Goal('b', regions=('01',), select=('M05',), inputs={'material': material}, **common))
    with DataSpace.open(tmp_path, mode='offline') as space:
        with space.run(Request(goals)) as result:
            assert result.outcome == 'succeeded', result.coverage()
            assert result.manifest['work']['admitted']['extract'] == 1
            for key, code, member in (('a', '71', 'M04'), ('b', '01', 'M05')):
                row, = result.goal(key).output('dataset').rows
                assert (row['region_code'], row['member']) == (code, member)
        question = Request((Goal('narrow', regions=('71',), select=('M04',), **common),
                            Goal('broad', select=('M04',), **common)), read_from=('records',))
        review = space.preflight(question)
        assert review.counts == {'missing': 1, 'reuse': 1}
        with space.run(review) as result:
            assert result.goal('narrow').accepted('dataset')
            assert not result.goal('broad').accepted('dataset')
