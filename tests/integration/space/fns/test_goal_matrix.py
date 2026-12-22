"""P18 end-to-end cold and warm execution using only finite publisher responses."""
from collections import Counter
from io import BytesIO
from zipfile import ZipFile

from stratbox.sdk import DataSpace, Goal, Members, Ref, Request

from .fixtures import (
    LEGAL, LEGAL_INDEX, LEGAL_PAGE, LEGAL_URL, SME, SME_DATA, SME_DAY, Counters, Publisher,
)
from .qualified_fixture import complete_sme


BOUNDARY = '2026-12-01'


def request(*, warm=False, retain_legal=False):
    return Request(
        network='offline' if warm else 'registered',
        read_from=('records',) if warm else ('records', 'originals', 'external'),
        forbid=('originals', 'readables'),
        goals=(
            Goal('legal', target=LEGAL, result='aligned', aligned_date=BOUNDARY,
                 select=('Y2',), retain=('records',) if retain_legal else ()),
            Goal('micro', target=SME, result='aligned', aligned_date=BOUNDARY, select=('M04',)),
            Goal('register', target=SME, result='records', issue=SME_DAY,
                 profile='R3', retain=('records',)),
            Goal('panel', target='regional_mart', result='wiki', profile='aligned',
                 inputs={'columns': (Ref('legal', 'dataset'), Ref('micro', 'dataset'))},
                 # The fixture has synthetic regional labels. Their absence is a finding.
                 parameters={'allow_partial': True}, retain=('wiki',)),
            Goal('package', action='operation.delivery.zip', inputs={
                'selection': Members(Ref('register', 'group'), Ref('panel', 'representation'))}),
        ))


def publisher(counts):
    source = Publisher(counts, legal=True)
    source.resources[SME_DATA] = (complete_sme(), 'application/json')
    source.resources[LEGAL_INDEX] = (LEGAL_PAGE.replace(b'01.11.2026', b'01.12.2026'), 'text/html')
    return source


def check_result(result):
    assert result.outcome == 'succeeded', result.coverage()
    table = result.goal('micro').output('dataset')
    assert table.issue == SME_DAY
    assert {row['member'] for row in table.rows} == {'M04'}
    assert set(table.additions['aligned_date']) == {BOUNDARY}
    register = result.goal('register').output('dataset')
    assert {row['member'] for row in register.rows} == {'M02', 'M04', 'M05', 'M06'}
    assert register.issue == SME_DAY and not register.additions
    assert 'Q1' in register.coverage.controls
    assert not result.original_refs and not result.readable_refs
    rendered = result.goal('panel').output('representation')
    with ZipFile(BytesIO(b''.join(result.goal('package').output('offer').chunks()))) as archive:
        assert len(archive.namelist()) == 3
        assert archive.read('panel.csv') == rendered.data
        assert sum(name.endswith('.descriptor.json') for name in archive.namelist()) == 1
    return rendered.data


def test_cold_five_goals_one_pass_and_only_requested_writes(tmp_path):
    counts = Counters()
    with DataSpace.open(tmp_path, network='registered', providers={'http': publisher(counts)}) as space:
        bound = space.preflight(request())
        assert not any(counts.calls.values())
        with space.run(bound) as result:
            check_result(result)
            assert result.manifest['witness'] == bound.witness
            assert counts.calls['asset'] == 2
            assert counts.calls['index'] == 2
            events = Counter(event['action'] for event in result.actions())
            for action, expected in {
                'operation.series.acquire': 2, 'operation.series.extract_any': 2,
                'operation.records.retain': 1, 'operation.observations.align': 2,
                'operation.product.render': 1, 'operation.delivery.zip': 1,
            }.items():
                assert events[action] == expected
            assert len(result.records_refs) == len(result.product_refs) == 1
            assert result.manifest['work']['admitted']['save_product'] == 1
            assert result.manifest['work']['scratch_bytes'] > 0


def test_warm_replay_without_originals_or_http(tmp_path):
    with DataSpace.open(tmp_path, network='registered', providers={'http': publisher(Counters())}) as space:
        with space.run(request(retain_legal=True)) as cold:
            data = check_result(cold)
    with DataSpace.open(tmp_path, mode='offline', network='offline') as space:
        with space.run(request(warm=True)) as warm:
            assert check_result(warm) == data
            stages = Counter(warm.manifest['work']['admitted'])
            assert stages['records'] == 2
            assert stages['original'] == stages['extract'] == stages['fetch'] == 0
            assert sum(a['action'] == 'operation.records.open' for a in warm.actions()) == 2


def test_rejected_asset_blocks_only_dependent_deliveries(tmp_path):
    source = publisher(Counters())
    source.resources[LEGAL_URL] = (b'not a workbook', 'application/zip')
    with DataSpace.open(tmp_path, network='registered', providers={'http': source}) as space:
        with space.run(request()) as result:
            assert result.outcome == 'partial'
            assert result.goal('legal').outcome in ('failed', 'blocked')
            assert result.goal('panel').outcome == result.goal('package').outcome == 'blocked'
            assert result.goal('register').accepted('group')
            assert result.goal('micro').accepted('dataset')
            assert not result.product_refs
            assert not any(a['action'] == 'operation.delivery.zip' for a in result.actions())


def test_separate_and_joined_execution_have_identical_facts_and_less_work(tmp_path, record_property):
    """Report observed calls and traced Python allocations on the same cold inputs."""
    import tracemalloc

    def measured(name, goals):
        counts = Counters()
        plan = Request(goals, network='registered', read_from=('external',),
                       forbid=('originals', 'readables', 'records', 'wiki'))
        facts = {}
        owns_trace = not tracemalloc.is_tracing()
        if owns_trace:
            tracemalloc.start()
        try:
            with DataSpace.open(tmp_path / name, network='registered',
                                providers={'http': publisher(counts)}) as space:
                with space.run(plan) as result:
                    assert result.outcome == 'succeeded', result.coverage()
                    for goal in goals:
                        table = result.goal(goal.key).output('dataset')
                        facts[goal.key] = (table.series, table.issue, table.edition,
                                           table.rows, table.additions, table.coverage)
                    work = result.manifest['work']
                    assert work['retained_bytes'] == work['scratch_bytes'] == 0
                    assert not result.selection
                    counts.calls['extract'] = sum(
                        entry['action'] == 'operation.series.extract_any' for entry in result.actions())
                    assert counts.calls['extract'] == work['admitted']['extract']
                    record_property(name + '_peak_actions', work['peak_actions'])
                assert not space.store.list()
        finally:
            if owns_trace:
                _, peak = tracemalloc.get_traced_memory()
                tracemalloc.stop()
                record_property(name + '_peak_python_bytes', peak)
        for key in ('index', 'asset', 'extract'):
            record_property(name + '_' + key, counts.calls[key])
        return facts, counts.calls

    goals = (*request().goals[:2],
             Goal('register', target=SME, issue=SME_DAY, profile='R3', result='records'))
    separate, total = {}, Counter()
    for goal in goals:
        values, counts = measured(goal.key, (goal,))
        separate.update(values)
        total.update(counts)
    joined, counts = measured('combined', goals)
    assert joined == separate
    for key in ('index', 'asset', 'extract'):
        assert (total[key], counts[key]) == (3, 2)
