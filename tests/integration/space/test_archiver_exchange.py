"""Cross-check managed source collection, visible revisions and downloadable archives."""
from hashlib import sha256
import json
from zipfile import ZipFile

import pytest

from stratbox.sdk import DataSpace
from tests.integration.notebook_tasks.test_analytical_archives import _PublicationHTTP
from tests.integration.notebook_tasks.test_originals import workbook_bytes
from tests.integration.space.test_history_reuse import _MEDIA, _url


SOURCES = ('cbr.exchange_rates.exchange_rate', 'cbr.funding.dep_corp')


def _publisher(denied=False):
    http = _PublicationHTTP()
    for target in SOURCES:
        http.resources[_url(target)] = workbook_bytes(target), _MEDIA
    if denied:
        url = _url(SOURCES[-1])
        http.resources[url] = b'Forbidden', 'text/html'
        http.statuses[url] = 403
    return http


@pytest.mark.parametrize('denied', (True, False))
def test_exact_zip_binds_run_report_to_available_member_names_and_bytes(tmp_path, denied):
    http = _publisher(denied)
    with DataSpace.open(tmp_path, providers={'http': http}) as space:
        result = space.run('cbr_originals', source_ids=SOURCES)
        assert result.outcome == ('partial' if denied else 'succeeded')
        saved, = result.reports()
        with space.export_zip(result) as bundle, ZipFile(bundle.path) as archive:
            assert archive.read('collection_report.json') == saved.read_bytes()
            report = json.loads(saved.read_bytes())
            assert report['complete'] is (not denied)
            assert report['expected'] == 2 and report['processed'] == len(result.downloads())
            delivered = [row for row in report['sources'] if row['status'] == 'processed']
            assert set(archive.namelist()) == {'collection_report.json', *(r['member_name'] for r in delivered)}
            for row in delivered:
                assert sha256(archive.read(row['member_name'])).hexdigest() == row['sha256']
            if denied:
                assert report['sources'][-1]['reason'] == 'http.forbidden'
                assert report['sources'][-1]['member_name'] is None
        saved.write_bytes(b'changed')
        with pytest.raises(ValueError):
            with space.export_zip(result):
                pytest.fail('A modified report cannot certify the collection.')


def test_failed_archiver_run_permits_only_explicit_salvage(tmp_path):
    with DataSpace.open(tmp_path, providers={'http': _publisher(denied=True)}) as space:
        failed = space.run('cbr_originals', source_ids=SOURCES, allow_partial=False)
        assert failed.outcome == 'failed' and not failed.downloads()
        assert failed.manifest['metrics']['failed'] == failed.manifest['metrics']['collected'] == 1
        assert failed.reports() and failed.original_refs
        with pytest.raises(ValueError, match='no confirmed export'):
            with space.export_zip(failed):
                pytest.fail('A failed collection cannot be exported as a run.')
        with space.export_zip(failed.original_refs) as bundle, ZipFile(bundle.path) as archive:
            assert archive.namelist() == ['exchange_rate.xlsx']


@pytest.mark.parametrize('options, action', (({'reuse': 'validate'}, 'revalidate'), ({'mode': 'refresh'}, 'fetch')))
def test_archiver_preview_and_report_distinguish_admission_from_publisher_check(tmp_path, options, action):
    target = SOURCES[0]
    http = _publisher()
    with DataSpace.open(tmp_path, providers={'http': http}, **options) as space:
        manual = space.incoming(target) / 'exchange_rate.xlsx'
        original = workbook_bytes('manual')
        manual.write_bytes(original)
        review = space.preflight('cbr_originals', source_ids=(target,))
        assert [row.action for row in review.items] == ['admit', action]
        assert 'replace' in review.items[-1].reason
        assert not http.requests and manual.read_bytes() == original and not space.inventory(target)
        result = space.run('cbr_originals', source_ids=(target,))
        assert result.outcome == 'succeeded' and http.requests == [_url(target)]
        assert result.manifest['metrics']['admitted_before_check'] == 1
        row = json.loads(result.reports()[0].read_bytes())['sources'][0]
        assert row['manual']['sha256'] == sha256(original).hexdigest()
        assert row['manual']['view_replaced'] and row['freshness'] == 'checked'
        assert len(space.inventory(target)) == 2 and manual.read_bytes() == http.resources[_url(target)][0]


def test_broken_manual_view_does_not_prevent_refresh_or_replace_unregistered_bytes(tmp_path):
    http = _publisher()
    with DataSpace.open(tmp_path, providers={'http': http}, mode='refresh') as space:
        path = space.incoming(SOURCES[0]) / 'exchange_rate.xlsx'
        path.write_bytes(b'broken')
        review = space.preflight('cbr_originals', source_ids=SOURCES)
        assert review.counts == {'invalid': 1, 'fetch': 2}
        run = space.run('cbr_originals', source_ids=SOURCES)
        assert set(http.requests) == set(map(_url, SOURCES))
        assert run.outcome == 'partial' and len(run.downloads()) == 1
        assert path.read_bytes() == b'broken' and not space.inventory(SOURCES[0])
        row = json.loads(run.reports()[0].read_bytes())['sources'][0]
        assert row['stage'] == 'publication' and row['http_status'] == 200
        assert row['manual']['status'] == 'rejected' and 'intake.' in row['manual']['reason']
