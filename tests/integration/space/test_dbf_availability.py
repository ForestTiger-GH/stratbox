"""The publisher can deny individual dates without invalidating other DBF editions."""
from dataclasses import replace
import json
from zipfile import ZipFile

import pytest

from stratbox.core.network.contracts import HttpFailure
from stratbox.sdk import DataSpace
from tests.integration.notebook_tasks.http_fixture import ResourceHTTP
from tests.integration.notebook_tasks.test_dbf_exports import INDEX, archive_bytes
from tests.integration.standard_routes.test_selective_form_exports_example import dbf_bytes


APRIL = 'https://www.cbr.ru/vfs/credit/forms/101-20260401.zip'
MAY = 'https://www.cbr.ru/vfs/credit/forms/101-20260501.zip'
BOTH = dict(form_codes=('101',), dates_override=('2026-04-01', '2026-05-01'))


class _Publisher(ResourceHTTP):
    def __init__(self, *, suspended=False):
        self.suspended = suspended
        listing = ''.join(f'<a href="{url}">Form</a>' for url in (APRIL, MAY)).encode()
        super().__init__({INDEX: (listing, 'text/html'),
                          APRIL: (archive_bytes({'data.dbf': dbf_bytes(b'0001.20')}), 'application/zip'),
                          MAY: (b'Forbidden', 'text/html')})

    def _response(self, request, body, media, *, wire_size=None):
        response = super()._response(request, body, media, wire_size=wire_size)
        return replace(response, status_code=403) if request.url == MAY else response

    def exchange_into(self, request, sink, *, cancelled=None):
        if request.url == MAY and self.suspended:
            return HttpFailure('origin_suspended', 'admission')
        return super().exchange_into(request, sink, cancelled=cancelled)


def _report(result):
    path, = result.reports()
    return json.loads(path.read_bytes())


def test_strict_conversion_keeps_verified_csv_after_forbidden_response(tmp_path):
    http = _Publisher()
    with DataSpace.open(tmp_path, providers={'http': http}) as space:
        # Open discovery, as used in the default notebook.
        result = space.run('dbf_csv')
        assert result.outcome == 'partial'
        assert len(result.technical_refs) == 2 and len(result.downloads()) == 1
        report = _report(result)
        assert report['strict'] and report['allow_partial'] and not report['inventory_closed']
        assert report['publication_status'] == 'eligible' and report['publication_diagnostic'] is None
        assert report['source_failures'] == {'http.forbidden': 1}
        assert report['processed_publications'] == report['failed_publications'] == 1
        assert report['invalid_publications'] == 0
        assert report['forms']['2026-05-01'][0]['failures'][0]['code'] == 'http.forbidden'
        with space.export_zip(result) as transfer, ZipFile(transfer.path) as archive:
            assert len(archive.namelist()) == 3
            assert json.loads(archive.read('dbf_collection_report.json')) == report
        http.requests.clear()
        replay = space.run('dbf_csv', form_codes=('101',), dates_override=('2026-04-01',))
        assert replay.outcome == 'succeeded' and replay.technical_refs == result.technical_refs
        assert not http.requests


def test_suspended_origin_records_the_skipped_date_without_an_http_attempt(tmp_path):
    http = _Publisher(suspended=True)
    with DataSpace.open(tmp_path, providers={'http': http}) as space:
        result = space.run('dbf_csv', **BOTH)
        assert result.outcome == 'partial' and MAY not in http.requests
        report = _report(result)
        assert report['source_failures'] == {'http.origin_suspended': 1}
        assert report['not_attempted_publications'] == 1 and not report['failed_publications']
        assert not report['forms']['2026-05-01'][0]['acquisition_attempts']
        assert result.manifest['coverage']['groups']['publications']['not_attempted'] == 1


def test_require_complete_coverage_blocks_missing_date_even_without_strict_conversion(tmp_path):
    with DataSpace.open(tmp_path, providers={'http': _Publisher()}) as space:
        result = space.run('dbf_csv', strict=False, allow_partial=False, **BOTH)
        assert result.outcome == 'failed' and not result.downloads()
        assert _report(result)['publication_diagnostic'] == 'dbf.incomplete_coverage'
        assert 'http.forbidden' in result.manifest['failure']['message']


def test_no_success_is_a_failure_even_when_allowing_partial_coverage(tmp_path):
    with DataSpace.open(tmp_path, providers={'http': _Publisher()}) as space:
        result = space.run('dbf_csv', form_codes=('101',), dates_override=('2026-05-01',))
        assert result.outcome == 'failed' and not result.technical_refs
        assert _report(result)['publication_diagnostic'] == 'dbf.no_eligible_exports'
        assert 'http.forbidden' in result.manifest['failure']['message']


def test_invalid_dbf_blocks_strict_delivery_despite_another_valid_publication(tmp_path):
    with DataSpace.open(tmp_path, mode='offline') as space:
        folder = space.incoming('cbr.reporting_forms.f101')
        (folder / '101-20260401.zip').write_bytes(archive_bytes({'good.dbf': dbf_bytes(b'1')}))
        (folder / '101-20260501.zip').write_bytes(archive_bytes({'bad.dbf': b'broken'}))
        result = space.run('dbf_csv', strict=True, allow_partial=True, **BOTH)
        assert result.outcome == 'failed' and not result.downloads()
        report = _report(result)
        assert report['publication_diagnostic'] == 'dbf.strict_physical_export_failed'
        assert report['invalid_publications'] == report['processed_publications'] == 1
        assert report['source_failures'] == {}
        with pytest.raises(ValueError, match='no confirmed export'):
            with space.export_zip(result):
                pytest.fail('A blocked selection must not produce an archive.')


def test_full_coverage_requires_a_closed_selection_even_when_every_known_file_is_valid(tmp_path):
    with DataSpace.open(tmp_path, mode='offline') as space:
        folder = space.incoming('cbr.reporting_forms.f101')
        (folder / '101-20260401.zip').write_bytes(archive_bytes({'data.dbf': dbf_bytes(b'0001.20')}))
        open_run = space.run('dbf_csv', allow_partial=False)
        assert open_run.outcome == 'failed' and not open_run.downloads()
        assert _report(open_run)['publication_diagnostic'] == 'dbf.incomplete_coverage'
        exact = space.run('dbf_csv', form_codes=('101',), dates_override=('2026-04-01',), allow_partial=False)
        assert exact.outcome == 'succeeded' and len(exact.downloads()) == 1
