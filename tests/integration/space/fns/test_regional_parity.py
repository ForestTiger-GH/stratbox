"""One aligned date and two independent issues, with no intermediate record writes."""
from contextlib import closing
import csv
from datetime import date
from io import BytesIO, StringIO
from zipfile import ZipFile

from stratbox.actions.products.regional_mart.periods.evidence import Matrix, Source
from stratbox.actions.products.regional_mart.periods.inputs.real_economy import extract
from stratbox.domains.russia.fns.methods.records import project, read_wide
from stratbox.sdk import DataSpace, Goal, Members, Ref, Request, StrategyBox
from stratbox.sdk.space.acquisition.sources import invoke

from .fixtures import LEGAL, SME, SME_DAY, WIDE_LEGAL, WIDE_SME


BOUNDARY = '2026-12-01'
END = date(2026, 11, 30)
SAMPLE = (
    (LEGAL, BOUNDARY, 'R2', 'Y2', WIDE_LEGAL, 'fns.1yur.all.bankruptcy_proceedings', 243),
    (SME, SME_DAY, 'R4', 'M04', WIDE_SME, 'fns.sme.cnt_ul_micro', 13169),
)


def test_same_two_facts_in_direct_operations_managed_delivery_and_period_matrix(tmp_path):
    inputs, aligned, sources = [], [], []
    with StrategyBox() as box:
        for series, issue, profile, member, payload, _, expected in SAMPLE:
            source = read_wide(series, issue, payload, profile)
            inputs.append(source)
            selected = project(source, (member,), profile=profile)
            result = invoke(box, 'operation.observations.align', {'dataset': selected}, series, use='regional')
            table = result['dataset']
            assert table.rows[0]['period'] == issue
            assert table.additions['aligned_date'] == (BOUNDARY,)
            assert table.additions['quantity'] == (expected,)
            assert table.additions['comparable'] == (True,)
            aligned.append(table)
            path = tmp_path / (series + '.csv')
            path.write_bytes(payload)
            sources.append(Source(series, 'regional-archive.v1', 'records', path.name, issue,
                                  path, date.fromisoformat(issue)))
        direct = invoke(box, 'operation.product.render', {'dataset': tuple(aligned)}, 'regional_mart')
        assert direct['assessment'].complete
        row, = csv.DictReader(StringIO(direct['representation'].data.decode()))
        assert row['aligned_date'] == BOUNDARY
        assert {SME_DAY, '243', '13169'} <= set(row.values())

    goals = tuple(Goal(key, target=series, result='aligned', aligned_date=BOUNDARY,
                       profile=profile, select=(member,), inputs={'dataset': dataset})
                  for key, (series, _, profile, member, *_), dataset
                  in zip(('legal', 'micro'), SAMPLE, inputs, strict=True))
    request = Request((*goals,
        Goal('panel', target='regional_mart', result='wiki', profile='aligned',
             inputs={'columns': (Ref('legal', 'dataset'), Ref('micro', 'dataset'))}),
        Goal('bundle', action='operation.delivery.zip',
             inputs={'selection': Members(Ref('panel', 'representation'))})),
        network='offline', forbid=('originals', 'records', 'wiki'))
    with DataSpace.open(tmp_path / 'space', mode='offline') as space, space.run(request) as result:
        assert result.outcome == 'succeeded', result.coverage()
        rendered = result.goal('panel').output('representation')
        assert rendered == direct['representation']
        with ZipFile(BytesIO(b''.join(result.goal('bundle').output('offer').chunks()))) as bundle:
            assert bundle.read('panel.csv') == rendered.data
        assert not space.store.list()

    with closing(Matrix(tmp_path, 'ru-core', END, 'fixture', lambda: None)) as matrix:
        matrix.ingest(sources, extract)
        for (_, issue, _, _, _, metric, expected), table in zip(SAMPLE, aligned, strict=True):
            assert matrix.facts(metric, row['territory']) == {END: expected}
            stored = matrix.db.execute('SELECT coordinate,asof FROM cells WHERE metric=? AND territory=?',
                                       (metric, row['territory'])).fetchone()
            assert stored == (table.rows[0]['evidence_ref'], issue)


def test_period_host_reopens_typed_group_without_an_original(tmp_path):
    from stratbox.sdk.analytical.regional.inputs import sources
    from stratbox.sdk.space.execution.analytical import _registers

    table = read_wide(SME, SME_DAY, WIDE_SME, 'R4')
    root = tmp_path / 'space'
    with DataSpace.open(root, mode='offline') as space:
        saved = space.retain_records(profile='R4', selection=table.coverage.scope, dataset=table)
        ref, = saved['references']
    with DataSpace.open(root, mode='offline') as space:
        refs, inputs = sources(space, (SME,), date.fromisoformat(BOUNDARY), None)
        assert tuple(item.key for item in refs) == (ref.key,)
        assert inputs[0].schema == 'statistical_csv'
        with _registers(space, refs, None) as operations:
            with closing(Matrix(tmp_path, 'ru-core', END, 'fixture', lambda: None,
                                registers=operations)) as matrix:
                matrix.ingest(inputs, extract)
                observed = matrix.db.execute('SELECT number,asof FROM cells WHERE metric=?',
                                             ('fns.sme.cnt_ul_micro',)).fetchall()
                assert observed == [('13169', SME_DAY)]
        assert not space.inventory(SME, role='originals')
