"""Physical Tabularium archives through the installed analytical task route."""
import csv
from dataclasses import replace
from io import StringIO
import json
from threading import Barrier
from zipfile import ZIP_STORED, ZipFile

from stratbox.core.network.contracts import HttpStreamResponse
from stratbox.sdk import LocalProfile
from stratbox.sdk.analytical._context import TaskContext
from stratbox.sdk.analytical.dbf_exports import run
from stratbox.shared.identity import ByteIdentity
from tests.integration.notebook_tasks.http_fixture import ResourceHTTP
from tests.integration.notebook_tasks.test_dbf_exports import INDEX, archive_bytes
from tests.integration.standard_routes.test_selective_form_exports_example import dbf_bytes


def _url(filename):
    return 'https://www.cbr.ru/vfs/credit/forms/' + filename


def _index(*urls):
    return ''.join(f'<a href="{url}">Form</a>' for url in urls).encode(), 'text/html'


def _context(tmp_path, profile, name, mode):
    return TaskContext(profile, tmp_path / 'work', tmp_path / name, mode)


class _ConcurrentHTTP(ResourceHTTP):
    def __init__(self, resources):
        super().__init__(resources)
        self.arrivals = Barrier(2, timeout=20)

    def exchange_into(self, request, sink, *, cancelled=None):
        self.arrivals.wait()
        return super().exchange_into(request, sink, cancelled=cancelled)


def test_selects_all_digital_forms_then_rebuilds_offline_without_network(tmp_path):
    first = _url('101-20260401.zip')
    second = _url('999-20260601.zip')
    raw = dbf_bytes(b'0001.20')
    first_zip = archive_bytes({'Tables/ORIGINAL.DBF': raw, 'Tables/NOTE.txt': b'not selected'})
    second_zip = archive_bytes({'VALUES.DBF': dbf_bytes(b'')})
    http = _ConcurrentHTTP({INDEX: _index(first, second), first: (first_zip, 'application/zip'),
                        second: (second_zip, 'application/zip')})
    options = dict(dates_override=('2026-04-01', '2026-06-01'), keep_source_archives=True,
                   zip_compression='stored', encoding_overrides={('101', '2026-04-01', 'Tables/ORIGINAL.DBF'): 'cp1251'})
    with LocalProfile(tmp_path / 'profile', artifact_root=tmp_path, providers={'http': http}) as profile:
        live = _context(tmp_path, profile, 'live', 'update')
        summary = run(live, **options)
        assert profile.box.session.staging.status()['objects'] == 0
    assert http.requests[0] == INDEX and set(http.requests[1:]) == {first, second}
    assert summary['complete'] and summary['selected_publications'] == 2 and summary['selected_dbf_members'] == 2
    prefix = 'regulatory-reporting/2026/2026-04-01/form-0409101/'
    csv_name = prefix + 'tables/original.csv'
    with ZipFile(live.output_dir / next(iter(live.artifacts))) as archive:
        assert archive.getinfo(csv_name).compress_type == ZIP_STORED
        assert archive.read(prefix + '_original/101-20260401.zip') == first_zip
        assert list(csv.reader(StringIO(archive.read(csv_name).decode()))) == [
            ['CODE', 'VALUE'], ['001', '0001.20'], ['002', '0002.30']]
        evidence = json.loads(archive.read(csv_name + '.preservation.json'))
        assert evidence['encoding']['effective'] == 'cp1251'
        assert evidence['deleted_record_ordinals'] == [2]
        assert ByteIdentity.of(raw).sha256 == evidence['source']['sha256']
        manifest = json.loads(archive.read(prefix + '_manifest.json'))
        assert manifest['excluded_archive_members'] == ['Tables/NOTE.txt']
        assert manifest['source']['sha256'] == ByteIdentity.of(first_zip).sha256
        assert json.loads(archive.read('regulatory-reporting/2026/2026-04-01/_manifest.json'))['forms'] == [manifest]
    with LocalProfile(tmp_path / 'profile', artifact_root=tmp_path, providers={'http': http}) as profile:
        rebuilt = _context(tmp_path, profile, 'rebuilt', 'offline')
        assert run(rebuilt, **options)['complete']
    assert len(http.requests) == 3
    with ZipFile(rebuilt.output_dir / next(iter(rebuilt.artifacts))) as archive:
        assert archive.read(csv_name) == b'CODE,VALUE\n001,0001.20\n002,0002.30\n'
        assert json.loads(archive.read(csv_name + '.preservation.json'))['encoding']['effective'] == 'cp1251'
    with LocalProfile(tmp_path / 'profile', artifact_root=tmp_path, providers={'http': http}) as profile:
        refreshed = _context(tmp_path, profile, 'refreshed', 'update')
        adjusted = {**options, 'encoding_overrides': {}}
        repeated = run(refreshed, **adjusted)
    assert repeated['reused_dbf_members'] == 1
    with ZipFile(refreshed.output_dir / next(iter(refreshed.artifacts))) as archive:
        assert json.loads(archive.read(csv_name + '.preservation.json'))['encoding']['effective'] == 'cp866'


class _WithMissingProbe(ResourceHTTP):
    def exchange_into(self, request, sink, *, cancelled=None):
        if request.url in self.resources:
            return super().exchange_into(request, sink, cancelled=cancelled)
        self.requests.append(request.url)
        response = replace(self._response(request, b'', 'text/html'), status_code=404)
        return HttpStreamResponse(response, ByteIdentity.of(b''))


def test_partial_dbf_archive_preserves_success_and_reports_typed_probe_404(tmp_path):
    first = _url('101-20260401.zip')
    body = archive_bytes({'OK.DBF': dbf_bytes(b'0.00'), 'BROKEN.DBF': b'Not a DBF.'})
    http = _WithMissingProbe({INDEX: _index(first), first: (body, 'application/zip')})
    with LocalProfile(tmp_path / 'profile', artifact_root=tmp_path, providers={'http': http}) as profile:
        context = _context(tmp_path, profile, 'result', 'update')
        result = run(context, dates_override=('2026-04-01', '2026-05-01'), form_codes=('101',),
            format_preference=('zip',), probe_missing_selected_forms=True, strict=False, include_year_dir=False)
        assert profile.box.session.staging.status()['objects'] == 0
    assert not result['complete'] and result['failed_publications'] == result['missing_publications'] == 1
    archive_name, = context.artifacts
    assert archive_name.endswith('_partial.zip')
    with ZipFile(context.output_dir / archive_name) as archive:
        success = 'regulatory-reporting/2026-04-01/form-0409101/'
        missing = 'regulatory-reporting/2026-05-01/form-0409101/'
        assert archive.read(success + 'ok.csv') == b'CODE,VALUE\n001,0.00\n002,0002.30\n'
        assert json.loads(archive.read(success + '_manifest.json'))['status'] == 'partial'
        assert json.loads(archive.read(missing + '_manifest.json'))['status'] == 'missing'
