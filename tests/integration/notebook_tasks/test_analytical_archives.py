"""The installed archive workflows retain exact files and expose missing coverage."""
from __future__ import annotations

from dataclasses import replace
from hashlib import sha256
from io import BytesIO
import json
from threading import Condition, Event
from types import SimpleNamespace
from zipfile import ZIP_STORED, ZipFile

import pytest
import xlwt

from stratbox.core.execution.contracts import ExecutionSettings
from stratbox.domains.russia.frank_rg.common.naming import canonical_filename
from stratbox.domains.russia.frank_rg.methods.publications.recognition import recognize
from stratbox.sdk import LocalProfile
from stratbox.sdk.analytical import AnalyticalWorkspace, frank_directory, originals
from stratbox.sdk.analytical.execution.context import TaskContext
from stratbox.shared.data.selection import SelectionError
from tests.integration.notebook_tasks.http_fixture import ResourceHTTP
from tests.integration.notebook_tasks.test_originals import workbook_bytes


def _context(profile, root, name, mode='update'):
    output = root / 'outputs' / name
    output.mkdir(parents=True)
    return TaskContext(profile, root, output, mode)


def test_frank_archive_copy_review_and_cleanup(tmp_path):
    source = tmp_path / 'input'
    source.mkdir()
    supplier = 'FRG. Экспресс-мониторинг рынка. Выдачи. 2026-06-01.xlsx'
    older = 'FRG. Экспресс-мониторинг рынка. Выдачи. 2026-05-01.xlsx'
    rule, period, fmt, _ = recognize(supplier)
    canonical = canonical_filename(period, rule, fmt)
    (source / supplier).write_bytes(b'latest')
    (source / older).write_bytes(b'older')
    (source / 'unrelated.txt').write_bytes(b'unknown')
    with LocalProfile(tmp_path / 'profile', artifact_root=tmp_path) as profile:
        plain = _context(profile, tmp_path, 'plain')
        frank_directory.run(plain, input_dir=source)
        assert not (source / canonical).exists()
        with ZipFile(next(plain.output_dir.glob('*.zip'))) as zipped:
            assert zipped.read(canonical) == b'latest'
            assert zipped.getinfo(canonical).compress_type == ZIP_STORED

        copy = _context(profile, tmp_path, 'copy')
        frank_directory.run(copy, input_dir=source, cleanup_mode='copy_latest')
        assert (source / supplier).read_bytes() == (source / canonical).read_bytes() == b'latest'
        assert (source / older).exists()

        (source / canonical).write_bytes(b'conflicting revision')
        conflict = _context(profile, tmp_path, 'conflict')
        result = frank_directory.run(conflict, input_dir=source, cleanup_mode='rename_remove_old',
                                     expected_families=[rule.source_id])
        assert result['phase'] == 'blocked'
        assert conflict.coverage[rule.source_id]['status'] == 'failed'
        assert (source / canonical).read_bytes() == b'conflicting revision'
        (source / canonical).write_bytes(b'latest')

        cards = 'Frank RG. Cards volumes. 2026-11-01 (Q).xlsx'
        card_rule, card_period, card_fmt, _ = recognize(cards)
        expected = [rule.source_id, card_rule.source_id]
        renamed_cards = canonical_filename(card_period, card_rule, card_fmt)
        (source / cards).write_bytes(b'cards report')
        review = _context(profile, tmp_path, 'review')
        result = frank_directory.run(review, input_dir=source, cleanup_mode='rename_remove_old', expected_families=expected)
        digest = result['confirmation']
        assert result['phase'] == 'awaiting_confirmation'
        (source / older).write_bytes(b'changed after review')
        changed = _context(profile, tmp_path, 'changed')
        result = frank_directory.run(changed, input_dir=source, cleanup_mode='rename_remove_old',
                                     expected_families=expected, confirmation=digest)
        assert result['phase'] == 'awaiting_confirmation'
        assert (source / older).exists()

        confirmed = _context(profile, tmp_path, 'confirmed')
        frank_directory.run(confirmed, input_dir=source, cleanup_mode='rename_remove_old',
                            expected_families=expected, confirmation=result['confirmation'])
        assert not (source / older).exists() and not (source / supplier).exists()
        assert (source / canonical).read_bytes() == b'latest'
        assert (source / 'unrelated.txt').read_bytes() == b'unknown'
        assert not (source / cards).exists() and (source / renamed_cards).read_bytes() == b'cards report'
        report = json.loads((confirmed.output_dir / 'FRG_maintenance_report.json').read_text('utf-8'))
        assert report['outcome'] == 'succeeded'
        assert any(p.read_bytes() == b'changed after review' for p in
                   (tmp_path / 'retained' / 'frank-originals').iterdir() if p.is_file())


def test_collector_accepts_encoded_publisher_path_and_marks_partial_and_offline(tmp_path):
    observed, missing = 'cbr.banking_sector_structure.obs_table_20s', 'cbr.funding.dep_corp'
    media = 'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet'
    original = workbook_bytes('An unknown scientific layout is a valid original workbook.')
    http = ResourceHTTP({})
    with LocalProfile(tmp_path / 'profile', artifact_root=tmp_path, providers={'http': http}) as profile:
        source_url = profile.box.sources.source(observed).publication.locator
        missing_url = profile.box.sources.source(missing).publication.locator
        http.resources[source_url] = original, media
        http.resources[missing_url] = TimeoutError('Controlled source failure')
        online = _context(profile, tmp_path, 'online')
        outcome = originals.run(online, source_ids=(observed, missing))
        assert outcome['coverage'] == 'partial'
        assert sorted(http.requests) == sorted((source_url, missing_url))
        with ZipFile(next(online.output_dir.glob('*.zip'))) as zipped:
            assert zipped.namelist() == ['obs_tabl20с.xlsx', 'collection_report.json']
            assert zipped.read('obs_tabl20с.xlsx') == original
            report_bytes = zipped.read('collection_report.json')
            assert (online.output_dir / 'collection_report.json').read_bytes() == report_bytes
            manifest = json.loads(report_bytes)
            assert manifest['expected'] == 2 and manifest['processed'] == 1 and manifest['failed'] == 1
            assert manifest['sources'][0]['url'] == source_url
            assert manifest['sources'][0]['sha256'] == sha256(original).hexdigest()

        offline = _context(profile, tmp_path, 'offline', mode='offline')
        assert originals.run(offline, source_ids=(observed,))['coverage'] == 'complete'
        assert len(http.requests) == 2
        with ZipFile(next(offline.output_dir.glob('*.zip'))) as zipped:
            assert zipped.read('obs_tabl20с.xlsx') == original
            assert json.loads(zipped.read('collection_report.json'))['sources'][0]['entrance'] == 'retained'


class _PublicationHTTP(ResourceHTTP):
    def describe_route(self, request):
        from stratbox.core.network import HttpRouteBinding
        return HttpRouteBinding.direct(request)

    def __init__(self):
        super().__init__({})
        self.statuses, self.request_headers = {}, []

    def exchange_into(self, request, sink, *, cancelled=None):
        self.request_headers.append((request.url, dict(request.headers)))
        return super().exchange_into(request, sink, cancelled=cancelled)

    def _response(self, request, body, media, *, wire_size=None):
        response = super()._response(request, body, media, wire_size=wire_size)
        return replace(response, status_code=self.statuses.get(request.url, 200),
                       headers={**response.headers, 'ETag': '"workbook-v1"'})


def test_collector_qualifies_envelopes_and_reopens_a_304_original(tmp_path):
    ids = ('cbr.corporate_lending.corp_debt_a', 'cbr.funding.dep_corp', 'cbr.funding.dep_ind',
           'cbr.funding.dep_entrepreneur', 'cbr.funding.funds_all')
    with LocalProfile(tmp_path / 'catalog', artifact_root=tmp_path / 'catalog-materials') as profile:
        urls = tuple(profile.box.sources.source(key).publication.locator for key in ids)
    spreadsheet = xlwt.Workbook()
    spreadsheet.add_sheet('Source').write(0, 0, 'Legacy physical envelope')
    output = BytesIO()
    spreadsheet.save(output)
    body = output.getvalue()
    http = _PublicationHTTP()
    http.resources = dict(zip(urls, ((body, 'application/vnd.ms-excel'),
        (b'Forbidden', 'text/plain'), (b'Not found', 'text/plain'),
        (b'<html>Access denied</html>', 'text/html'), (b'PKBroken', 'application/octet-stream'))))
    http.statuses.update({urls[1]: 403, urls[2]: 404})
    workspace = AnalyticalWorkspace(tmp_path / 'state', output_root=tmp_path / 'results',
                                    providers={'http': http})
    partial = workspace.run('cbr_originals', source_ids=ids)
    assert partial.outcome == 'partial'
    assert len(partial.files()) == 1 and len(partial.files(role='report')) == 1
    with ZipFile(partial.files()[0]) as archive:
        report_bytes = archive.read('collection_report.json')
        assert partial.files(role='report')[0].read_bytes() == report_bytes
        valid, forbidden, missing, html, corrupted = json.loads(report_bytes)['sources']
        assert valid['expected_name'].endswith('.xlsx')
        assert valid['member_name'].endswith('.xls')
        assert valid['bytes'] == len(body) and valid['sha256'] == sha256(body).hexdigest()
        assert archive.namelist() == [valid['member_name'], 'collection_report.json']
        assert archive.read(valid['member_name']) == body
    assert (forbidden['status'], forbidden['reason'], forbidden['http_status'], forbidden['http_stage']) == (
        'failed', 'http.forbidden', 403, 'response')
    assert (missing['status'], missing['reason'], missing['http_status']) == ('missing', 'http.not_found', 404)
    assert (html['format'], html['reason']) == ('html', 'unexpected_workbook_envelope')
    assert (corrupted['status'], corrupted['stage']) == ('failed', 'inspection')

    http.resources[urls[0]] = b'', 'application/vnd.ms-excel'
    http.statuses[urls[0]] = 304
    strict = workspace.run('cbr_originals', source_ids=ids[:2], allow_partial=False)
    assert strict.outcome == 'failed' and not strict.files()
    report = json.loads(strict.files(role='report')[0].read_text())
    retained = report['sources'][0]
    assert retained['entrance'] == 'conditional_reuse' and retained['http_status'] == 304
    assert retained['effect_id'] == valid['effect_id'] and retained['sha256'] == valid['sha256']
    assert [headers.get('if-none-match') for url, headers in http.request_headers if url == urls[0]] == [
        None, '"workbook-v1"']


def test_collector_rejects_bad_explicit_ids_before_network_and_qualifies_duplicate_names(tmp_path):
    selected = 'cbr.corporate_lending.corp_debt_a'
    http = ResourceHTTP({})
    with LocalProfile(tmp_path / 'profile', artifact_root=tmp_path, providers={'http': http}) as profile:
        context = _context(profile, tmp_path, 'invalid')
        with pytest.raises(ValueError, match='only once'):
            originals.run(context, source_ids=(selected, selected))
        with pytest.raises(SelectionError, match='selection.unknown_source'):
            originals.run(context, source_ids=('cbr.unknown',))
        with pytest.raises(ValueError, match='outside the rolling'):
            originals.run(context, source_ids=('cbr.reporting_forms.publications',))
    assert not http.requests
    locations = {
        'first': 'https://www.cbr.ru/%D1%82/Duplicate.xlsx',
        'second': 'https://www.cbr.ru/т/duplicate.XLSX',
    }
    catalog = SimpleNamespace(sources=SimpleNamespace(source=lambda key:
        SimpleNamespace(publication=SimpleNamespace(locator=locations[key], formats=('xlsx',)))))
    planned = originals._planned_sources(catalog, SimpleNamespace(source_ids=tuple(locations)))
    assert planned == {'first': (locations['first'], 'Duplicate.xlsx'),
                       'second': (locations['second'], 'second-duplicate.XLSX')}


class _HeldOriginalHTTP(ResourceHTTP):
    def __init__(self):
        super().__init__({})
        self.indices = {}
        self.condition = Condition()
        self.started, self.finished = set(), set()
        self.refilled = Event()
        self.active = self.peak = 0
        self.refilled_before_first_completed = False

    def exchange_into(self, request, sink, *, cancelled=None):
        index = self.indices[request.url]
        with self.condition:
            self.started.add(index)
            self.active += 1
            self.peak = max(self.peak, self.active)
            self.condition.notify_all()
        try:
            if index < 20:
                with self.condition:
                    assert self.condition.wait_for(lambda: len(self.started) >= 20, timeout=30)
            else:
                with self.condition:
                    self.refilled_before_first_completed |= 0 not in self.finished
                self.refilled.set()
            if index == 0:
                assert self.refilled.wait(30), 'A completed later original must refill the download window.'
            return super().exchange_into(request, sink, cancelled=cancelled)
        finally:
            with self.condition:
                self.finished.add(index)
                self.active -= 1


def test_collector_keeps_twenty_actual_receives_active_and_refills_past_a_slow_first_original(tmp_path):
    http = _HeldOriginalHTTP()
    media = 'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet'
    body = workbook_bytes('An unknown scientific layout is a valid original workbook.')
    settings = ExecutionSettings().with_parallelism(20)
    with LocalProfile(tmp_path / 'profile', artifact_root=tmp_path,
            providers={'http': http}, settings=settings) as profile:
        source_ids = originals._selection(profile.box, None).source_ids[:25]
        assert len(source_ids) == 25
        urls = tuple(profile.box.sources.source(source).publication.locator for source in source_ids)
        assert len(set(urls)) == 25
        http.indices = {url: index for index, url in enumerate(urls)}
        http.resources = {url: (body, media) for url in urls}
        context = _context(profile, tmp_path, 'twenty')
        assert originals.run(context, source_ids=source_ids)['coverage'] == 'complete'
        assert http.peak == 20 and http.refilled_before_first_completed
        assert http.started == http.finished == set(range(25))
        assert set(http.requests) == set(urls)
        assert profile.box.session.statistics()['open_runs'] == 0
        assert profile.box.session.staging.status()['objects'] == 0
    with ZipFile(next(context.output_dir.glob('*.zip'))) as zipped:
        report = json.loads(zipped.read('collection_report.json'))
        assert report['selected_sources'] == list(source_ids)
        assert [row['source_id'] for row in report['sources']] == list(source_ids)
        assert report['expected'] == report['processed'] == 25
