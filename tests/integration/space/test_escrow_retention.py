"""One survey parser with independent source, records and final workbook delivery."""
from contextlib import closing
from hashlib import sha256
from io import BytesIO

from openpyxl import load_workbook
import pytest

from stratbox.sdk import DataSpace
from stratbox.sdk.analytical.history.naming import SOURCE
from tests.integration.notebook_tasks.http_fixture import ResourceHTTP
from tests.integration.notebook_tasks.test_escrow import _ten_measure_publication
from tests.integration.space.test_history_reuse import _BASE, _JULY, _MEDIA, _url


def _workbook(space, result):
    assert result.outcome == 'succeeded', result.manifest.get('failure')
    book, = result.product_refs
    assert book.role == 'wiki' and book.member.endswith('.xlsx')
    with closing(load_workbook(BytesIO(space.read(book)), data_only=True)) as excel:
        assert len(excel.sheetnames) == 10
        assert {'КДКД', 'ЗМР', 'КСЭ', 'ССПКДПФО'} <= set(excel.sheetnames)


@pytest.mark.parametrize('originals,records', [(False, False), (False, True), (True, False), (True, True)])
def test_managed_escrow_choices_are_independent(tmp_path, originals, records):
    payload = _ten_measure_publication()
    with DataSpace.open(tmp_path, mode='offline') as space:
        delivery = space.incoming(SOURCE) / '01072022.xlsx'
        delivery.write_bytes(payload)
        # Another delivery outside the requested window can still be in progress.
        delivery.with_name('01082022.xlsx').write_bytes(b'incomplete')
        assert not space.preflight('escrow_history', issues=(_JULY,), save_originals=originals,
                                   save_records=records).gaps
        result = space.run('escrow_history', issues=(_JULY,), save_originals=originals,
                           save_records=records, allow_partial=False)
        _workbook(space, result)
        assert bool(result.original_refs) == originals
        assert bool(result.records_refs) == records
        prefix = space.routes.resolve(SOURCE).prefix
        assert bool(space.store.list('originals', prefix)) == originals
        assert bool(space.store.list('records', prefix)) == records
        if records:
            table, = result.records_refs
            assert table.metadata['source_sha256'] == sha256(payload).hexdigest()
            assert bool(table.parent_path) == originals


def test_buffered_download_to_records_then_local_wiki_after_restart(tmp_path):
    payload = _ten_measure_publication()
    index, july = _url(SOURCE), _BASE + '01072022.xlsx'
    page = f'<a href="{july}">July</a>'.encode()
    http = ResourceHTTP({index: (page, 'text/html'), july: (payload, _MEDIA)})
    with DataSpace.open(tmp_path, providers={'http': http}) as space:
        first = space.run('escrow_history', issues=(_JULY,), save_originals=False)
        _workbook(space, first)
        assert http.requests == [index, july]
        assert not first.original_refs
        table, = first.records_refs
        assert table.parent_path is None
        assert table.metadata['source_sha256'] == sha256(payload).hexdigest()
    with DataSpace.open(tmp_path, providers={'http': http}, reuse='validate') as space:
        review = space.preflight('escrow_history', issues=(_JULY,), records_only=True, discover=True)
        assert not review.gaps and {item.role for item in review.items} == {'records'}
        again = space.run('escrow_history', issues=(_JULY,), records_only=True, allow_partial=False)
        _workbook(space, again)
        assert again.records_refs == (table,) and not again.original_refs
        source, = again.manifest['metrics']['sources']
        assert source['entrance'] == 'managed_records' and source['reused']
        missing = space.run('escrow_history', issues=('2022-08-01',), records_only=True,
                            allow_partial=False)
        assert missing.outcome == 'failed' and not missing.product_refs
        assert http.requests == [index, july]


def test_original_then_records_then_offline_workbook(tmp_path):
    with DataSpace.open(tmp_path, mode='offline') as space:
        delivery = space.incoming(SOURCE) / '01072022.xlsx'
        delivery.write_bytes(_ten_measure_publication())
        acquired = space.run('operation.series.acquire', target=SOURCE, issue=_JULY)
        assert len(acquired.original_refs) == 1
        assert not acquired.records_refs and not acquired.product_refs
        refresh = space.run('scenario.series.refresh', target=SOURCE, issue=_JULY)
        table, = refresh.records_refs
        assert table.parent_path == acquired.original_refs[0].key
    with DataSpace.open(tmp_path, mode='offline') as space:
        final = space.run('escrow_history', issues=(_JULY,), records_only=True)
        _workbook(space, final)
        assert final.records_refs == (table,) and not final.original_refs
        assert final.manifest['metrics']['sources'][0]['entrance'] == 'managed_records'


def test_records_only_refuses_original_fallback(tmp_path):
    with DataSpace.open(tmp_path, mode='offline') as space:
        (space.incoming(SOURCE) / '01072022.xlsx').write_bytes(_ten_measure_publication())
        space.run('operation.series.acquire', target=SOURCE, issue=_JULY)
        result = space.run('escrow_history', issues=(_JULY,), records_only=True, allow_partial=False)
        assert result.outcome == 'failed'
        assert not result.original_refs and not result.records_refs and not result.product_refs


@pytest.mark.parametrize('task,options', [
    ('scenario.series.refresh', {'retain_original': False}),
    ('build', {'output': 'records', 'forbid': ('originals',)}),
])
def test_survey_table_only_from_manual_delivery(tmp_path, task, options):
    with DataSpace.open(tmp_path, mode='offline') as space:
        payload = _ten_measure_publication()
        (space.incoming(SOURCE) / '01072022.xlsx').write_bytes(payload)
        plan = space.prepare(task, target=SOURCE, issue=_JULY, **options)
        assert not space.preflight(plan).gaps
        result = space.run(plan)
        assert result.outcome == 'succeeded', result.manifest
        assert not result.original_refs and not result.product_refs
        table, = result.records_refs
        assert table.parent_path is None
        assert table.metadata['source_sha256'] == sha256(payload).hexdigest()
        assert not space.store.list('originals', space.routes.resolve(SOURCE).prefix)
        product = space.run('escrow_history', issues=(_JULY,), records_only=True, allow_partial=False)
        _workbook(space, product)
        assert product.records_refs == (table,)
