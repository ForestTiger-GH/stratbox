"""Public multi-output accounting and offline fiscal replay."""
from decimal import Decimal
import pytest

from stratbox.sdk import DataSpace, Goal, Ref, Request
from stratbox.domains.russia.minfin import records, derived_records
from stratbox.shared.data.datasets.calculations import calculate_change, calculate_ratio
from stratbox.domains.russia.minfin.calculations.budget.changes import BUDGET_CHANGES
from stratbox.domains.russia.minfin.calculations.budget.ratios import BUDGET_RATIOS
from stratbox.shared.errors.failures import ExecutionFailure
from tests.domains_target.minfin.test_matrix import HEADLINES, matrix
from tests.domains_target.minfin.test_static_domain import workbook

SOURCE = 'minfin.fedbud.annex3.monthly'


def test_detached_matrix_requires_only_path_and_csv(tmp_path):
    with DataSpace.open(tmp_path, mode='offline') as space:
        route = space.routes.resolve(SOURCE, purpose='originals')
        file = space.root / 'records' / route.prefix / records.filename(SOURCE, '2026-10-09')
        file.parent.mkdir(parents=True, exist_ok=True)
        file.write_bytes(records.encode(matrix(HEADLINES)))
        selected = Goal('row', target=SOURCE, result='records', issue='2026-10-09',
                        read_from=('records',), select=('budget.expenditure',), periods=('2011-02',))
        with space.run(space.preflight(Request((selected,)))) as run:
            row, = run.goal('row').output('dataset').rows
            assert row['value'] == Decimal(11)
        assert not space.store.list('originals')


def test_share_matrix_retain_only_flow_then_reopen(tmp_path):
    raw = workbook(HEADLINES, headers=('Jan-11', 'February 2011')).data
    request = Request((
        Goal('ytd', target=SOURCE, issue='2026-10-09', result='records', inputs={'material': raw}),
        Goal('flow', target=derived_records.FLOW, result='records', retain=('records',),
             inputs={'dataset': Ref('ytd', 'dataset')}),
        Goal('view', target='minfin.budget.overview', result='wiki',
             inputs={'reported': Ref('ytd', 'dataset'), 'flows': Ref('flow', 'dataset')}),
    ), network='offline', forbid=('originals', 'wiki'))
    with DataSpace.open(tmp_path, mode='offline') as space:
        with space.run(space.preflight(request)) as run:
            data = run.goal('flow').output('dataset')
            assert len(data.rows) == 6 and all(r['value_basis'] == 'period_flow' for r in data.rows)
            ref, = run.goal('flow').output('group')
            assert b'period_flow' in run.goal('view').output('representation').data
        assert not space.store.list('originals') and not space.store.list('wiki')
    reopen = Goal('again', target=derived_records.FLOW, result='records', inputs={'reference': ref})
    with DataSpace.open(tmp_path, mode='offline') as space:
        with space.run(space.preflight(Request((reopen,)))) as run:
            again = run.goal('again').output('dataset')
            assert [r['value'] for r in data.rows] == [r['value'] for r in again.rows]


def test_calendar_lag_and_ratio_round_trip():
    source = matrix(HEADLINES, headers=('January 2011', 'January 2012'))
    values = [records.select(source, metrics=(m,)) for m in ('budget.revenue', 'budget.expenditure')]
    change = calculate_change({'observations': values[0]}, BUDGET_CHANGES.settings, {})['dataset']
    ratio = calculate_ratio(dict(zip(('numerator', 'denominator'), values)), BUDGET_RATIOS.settings, {})['dataset']
    for target, result in ((derived_records.BUDGET_CHANGE, change), (derived_records.RATIO, ratio)):
        data = derived_records.encode(target, result)
        restored = derived_records.decode(target, SOURCE, data, issue='rolling',
                                          basis=result.identity, assessment=result.assessment)
        assert restored.rows[0]['value'] == result.rows[0]['value']
    gap = matrix(HEADLINES, headers=('January 2011', 'January 2013'))
    with pytest.raises(ExecutionFailure, match='selected_period_missing'):
        calculate_change({'observations': gap}, BUDGET_CHANGES.settings, {})


def test_all_fund_tables_share_an_index_but_conversion_is_local(tmp_path):
    from stratbox.sdk.space.planning.named import bind, intent
    goals = tuple(Goal(name, target='minfin.nwf.' + name, result='records')
                  for name in ('volume', 'preferred_shares', 'veb_deposits', 'flows'))
    with DataSpace.open(tmp_path, network='registered') as space:
        if not all(space.network_allowed(goal.target) for goal in goals):
            pytest.skip('External providers are unavailable in this host profile')
        graph = bind(space, intent(space, Request(goals, network='registered', read_from=('external',))))
        assert sum(step.kind == 'index' for step in graph.steps) == 1
        assert sum(step.action == 'operation.series.extract_document' for step in graph.steps) == 3
        assert sum(step.action == 'operation.series.extract_workbook' for step in graph.steps) == 1


def test_shared_directory_preserves_fiscal_sources_and_derived_proof(tmp_path):
    from copy import deepcopy
    from stratbox.sdk.space.results.shared_index import restore
    from tests.integration.space.test_shared_evidence import _release, _rejected

    raw = workbook(HEADLINES, headers=('Jan-11', 'February 2011')).data
    issue = '2026-10-09'
    request = Request((
        Goal('ytd', target=SOURCE, issue=issue, result='records', inputs={'material': raw},
             retain=('records',)),
        Goal('flow', target=derived_records.FLOW, result='records', retain=('records',),
             inputs={'dataset': Ref('ytd', 'dataset')}),
    ), network='offline', forbid=('originals',))
    with DataSpace.open(tmp_path / 'writer', mode='offline') as space:
        with space.run(space.preflight(request)) as run:
            refs = tuple(run.goal(key).output('group')[0] for key in ('ytd', 'flow'))
            directory, doc = _release(tmp_path, space, refs)
    for index in range(2):
        bad = deepcopy(doc)
        bad['groups'][index]['metadata']['table_sha256'] = '0' * 64
        _rejected(directory, bad)
    with DataSpace.open(tmp_path / 'reader', mode='offline') as reader:
        assert restore(reader, directory) == 2
        derived, = [r for r in reader.store.list('records') if r.metadata.get('calculation')]
        assert derived.metadata['derivation_id'] == refs[1].metadata['derivation_id']
        request = Request((
            Goal('source', target=SOURCE, issue=issue, result='records', read_from=('records',)),
            Goal('again', target=derived_records.FLOW, result='records', inputs={'reference': derived}),
        ), network='offline')
        with reader.run(reader.preflight(request)) as run:
            assert len(run.goal('source').output('dataset').rows) == 6
            assert len(run.goal('again').output('dataset').rows) == 6
        assert restore(reader, directory) == 0
