"""Physical Tabularium archives through the installed analytical task route."""
import csv
from dataclasses import replace
from io import StringIO
import json
from threading import Barrier
from zipfile import ZIP_STORED, ZipFile

import pytest

from stratbox.core.execution.contracts import ExecutionSettings
from stratbox.core.network.contracts import HttpStreamResponse
from stratbox.sdk import LocalProfile
from stratbox.sdk.analytical import AnalyticalWorkspace
from stratbox.sdk.analytical.forms import exports as dbf_exports
from stratbox.sdk.analytical.execution.context import TaskContext
from stratbox.sdk.analytical.forms.exports import run
from stratbox.shared.identity import ByteIdentity
from stratbox.shared.errors.failures import ExecutionFailure
from tests.integration.notebook_tasks.http_fixture import ResourceHTTP
from tests.integration.notebook_tasks.test_dbf_exports import INDEX, archive_bytes
from tests.integration.standard_routes.test_selective_form_exports_example import dbf_bytes


def _url(filename):
    return 'https://www.cbr.ru/vfs/credit/forms/' + filename


def _index(*urls):
    return ''.join(f'<a href="{url}">Form</a>' for url in urls).encode(), 'text/html'


def _context(tmp_path, profile, name, mode):
    return TaskContext(profile, tmp_path / 'work', tmp_path / name, mode)


def _archive_path(context):
    name, = (name for name, artifact in context.artifacts.items() if artifact['role'] == 'result')
    return context.output_dir / name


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
    with ZipFile(_archive_path(live)) as archive:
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
        replay = run(rebuilt, **options)
        assert replay['complete'] and replay['reused_member_inventories'] == 2
        assert replay['reused_dbf_members'] == 2
    assert len(http.requests) == 3
    with ZipFile(_archive_path(rebuilt)) as archive:
        assert archive.read(csv_name) == b'CODE,VALUE\n001,0001.20\n002,0002.30\n'
        assert json.loads(archive.read(csv_name + '.preservation.json'))['encoding']['effective'] == 'cp1251'
    with LocalProfile(tmp_path / 'profile', artifact_root=tmp_path, providers={'http': http}) as profile:
        refreshed = _context(tmp_path, profile, 'refreshed', 'update')
        adjusted = {**options, 'encoding_overrides': {}}
        repeated = run(refreshed, **adjusted)
    assert repeated['reused_dbf_members'] == 1
    assert repeated['reused_member_inventories'] == 2
    with ZipFile(_archive_path(refreshed)) as archive:
        assert json.loads(archive.read(csv_name + '.preservation.json'))['encoding']['effective'] == 'cp866'
    with LocalProfile(tmp_path / 'profile', artifact_root=tmp_path, providers={'http': http}) as profile:
        repeated_policy = _context(tmp_path, profile, 'repeated_policy', 'offline')
        assert run(repeated_policy, **adjusted)['reused_dbf_members'] == 2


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
    archive_path = _archive_path(context)
    assert archive_path.name.endswith('_partial.zip')
    with ZipFile(archive_path) as archive:
        success = 'regulatory-reporting/2026-04-01/form-0409101/'
        missing = 'regulatory-reporting/2026-05-01/form-0409101/'
        assert archive.read(success + 'ok.csv') == b'CODE,VALUE\n001,0.00\n002,0002.30\n'
        assert json.loads(archive.read(success + '_manifest.json'))['status'] == 'partial'
        assert json.loads(archive.read(missing + '_manifest.json'))['status'] == 'missing'


def test_every_selected_original_is_received_before_the_first_dbf_is_unpacked(tmp_path, monkeypatch):
    urls = tuple(_url(f'101-2026{month:02}01.zip') for month in range(4, 8))
    body = archive_bytes({'VALUES.DBF': dbf_bytes(b'1.00')})
    http = ResourceHTTP({INDEX: _index(*urls), **{url: (body, 'application/zip') for url in urls}})
    unpack = dbf_exports._unpack_all
    extracted = []

    def verify_complete_acquisition(context, forms, window, max_bytes, max_members):
        assert set(http.requests) == {INDEX, *urls}
        extracted.extend(form.asset.issue_id for form in forms)
        return unpack(context, forms, window, max_bytes, max_members)

    monkeypatch.setattr(dbf_exports, '_unpack_all', verify_complete_acquisition)
    with LocalProfile(tmp_path / 'profile', artifact_root=tmp_path, providers={'http': http}) as profile:
        context = _context(tmp_path, profile, 'result', 'update')
        summary = run(context, dates_override=tuple(f'2026-{month:02}-01' for month in range(4, 8)),
                      form_codes=('101',), format_preference=('zip',), max_parallel=2)
        assert summary['complete'] and summary['processed_publications'] == 4
        assert profile.box.session.statistics()['open_runs'] == 0
        assert profile.box.session.staging.status()['objects'] == 0
    assert extracted == [f'2026-{month:02}-01' for month in range(4, 8)]


def test_local_archive_retention_and_conversion_work_with_one_open_result(tmp_path):
    originals = tmp_path / 'originals'
    originals.mkdir()
    body = archive_bytes({'VALUES.DBF': dbf_bytes(b'1.00')})
    for month in (4, 5):
        (originals / f'101-2026{month:02}01.zip').write_bytes(body)
    settings = ExecutionSettings(max_open_runs=1, max_pending_runs=1)
    with LocalProfile(tmp_path / 'profile', artifact_root=tmp_path, settings=settings) as profile:
        context = _context(tmp_path, profile, 'result', 'offline')
        summary = run(context, dates_override=('2026-04-01', '2026-05-01'), originals_dir=originals,
                      form_codes=('101',), format_preference=('zip',), max_parallel=20)
        assert summary['complete'] and summary['processed_publications'] == 2
        assert profile.box.session.statistics()['open_runs'] == 0
        assert profile.box.session.staging.status()['objects'] == 0


def test_member_retention_failure_preserves_success_and_counts_full_selected_inventory(tmp_path, monkeypatch):
    from stratbox.core.publication import artifacts

    url = _url('101-20260401.zip')
    body = archive_bytes({'GOOD.DBF': dbf_bytes(b'1.00'), 'REJECTED.DBF': dbf_bytes(b'2.00')})
    http = ResourceHTTP({INDEX: _index(url), url: (body, 'application/zip')})
    commit = artifacts.artifact_commit

    def reject_one_member(inputs, settings, parameters, context):
        if inputs['material'].metadata.get('member') == 'REJECTED.DBF':
            raise ExecutionFailure('storage.rejected')
        return commit(inputs, settings, parameters, context)

    monkeypatch.setattr(artifacts, 'artifact_commit', reject_one_member)
    options = dict(dates_override=('2026-04-01',), form_codes=('101',),
                   format_preference=('zip',), strict=False)
    with LocalProfile(tmp_path / 'profile', artifact_root=tmp_path, providers={'http': http}) as profile:
        context = _context(tmp_path, profile, 'result', 'update')
        summary = run(context, **options)
        assert not summary['complete'] and summary['selected_dbf_members'] == 2
        with ZipFile(_archive_path(context)) as archive:
            prefix = 'regulatory-reporting/2026/2026-04-01/form-0409101/'
            assert archive.read(prefix + 'good.csv') == b'CODE,VALUE\n001,1.00\n002,0002.30\n'
            manifest = json.loads(archive.read(prefix + '_manifest.json'))
            assert manifest['status'] == 'partial'
            assert manifest['failures'][0]['source_dbf'] == 'REJECTED.DBF'
        limited = _context(tmp_path, profile, 'limited', 'update')
        with pytest.raises(ValueError, match='member count exceeds'):
            run(limited, **options, max_dbf_members=1)
        assert profile.box.session.statistics()['open_runs'] == 0
        assert profile.box.session.staging.status()['objects'] == 0


def test_supplied_index_uses_fallback_after_probe_404_and_does_not_fetch_a_listing(tmp_path):
    issue = '2026-04-01'
    rar, dbf = _url('101-20260401.rar'), _url('101-20260401.dbf')
    index = tmp_path / 'index.html'
    index.write_bytes(_index(_url('999-20260401.zip'))[0])
    http = _WithMissingProbe({dbf: (dbf_bytes(b'0001.20'), 'application/octet-stream')})
    workspace = AnalyticalWorkspace(tmp_path / 'work', output_root=tmp_path / 'output', providers={'http': http})
    result = workspace.run('dbf_csv', index=index, dates_override=(issue,), form_codes=('101',),
                           probe_missing_selected_forms=True, format_preference=('rar', 'dbf'))
    assert result.outcome == 'succeeded', result.manifest
    assert http.requests == [rar, dbf]
    archive, = result.files()
    prefix = 'regulatory-reporting/2026/2026-04-01/form-0409101/'
    with ZipFile(archive) as bundle:
        assert bundle.read(prefix + '101-20260401.csv') == b'CODE,VALUE\n001,0001.20\n002,0002.30\n'
        report = json.loads(bundle.read(prefix + '_manifest.json'))
    assert report['source']['url'] == dbf
    assert report['acquisition_attempts'][0]['code'] == 'http.not_found'
    assert result.manifest['outcome']['coverage'] == 'complete'


def test_strict_physical_failure_delivers_only_report(tmp_path):
    originals = tmp_path / 'originals'
    originals.mkdir()
    (originals / '101-20260401.zip').write_bytes(archive_bytes({
        'VALID.DBF': dbf_bytes(b'0'), 'BAD.DBF': b'Not a DBF.'}))
    ws = AnalyticalWorkspace(tmp_path / 'work', output_root=tmp_path / 'output', mode='offline')
    result = ws.run('dbf_csv', originals_dir=originals, dates_override=('2026-04-01',), form_codes=('101',))
    assert result.outcome == 'failed' and result.files() == ()
    path, = result.files(role='report')
    report = json.loads(path.read_bytes())
    assert report['publication_status'] == 'blocked'
    assert report['forms']['2026-04-01'][0]['status'] == 'partial'
