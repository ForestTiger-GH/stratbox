"""The installed archive workflows retain exact files and expose missing coverage."""
from __future__ import annotations

import json
from threading import Condition, Event
from zipfile import ZIP_STORED, ZipFile

from stratbox.core.execution.contracts import ExecutionSettings
from stratbox.domains.frank_rg.common.naming import canonical_filename
from stratbox.domains.frank_rg.methods.publications.recognition import recognize
from stratbox.sdk import LocalProfile
from stratbox.sdk.analytical import frank_directory, originals
from stratbox.sdk.analytical._context import TaskContext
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
        result = frank_directory.run(conflict, input_dir=source, cleanup_mode='rename_remove_old')
        assert result['phase'] == 'blocked'
        assert conflict.coverage[rule.source_id]['status'] == 'failed'
        assert (source / canonical).read_bytes() == b'conflicting revision'
        (source / canonical).write_bytes(b'latest')

        cards = 'Frank RG. Cards volumes. 2026-11-01 (Q).xlsx'
        card_rule, card_period, card_fmt, _ = recognize(cards)
        renamed_cards = canonical_filename(card_period, card_rule, card_fmt)
        (source / cards).write_bytes(b'cards report')
        review = _context(profile, tmp_path, 'review')
        result = frank_directory.run(review, input_dir=source, cleanup_mode='rename_remove_old')
        digest = result['confirmation']
        assert result['phase'] == 'awaiting_confirmation'
        (source / older).write_bytes(b'changed after review')
        changed = _context(profile, tmp_path, 'changed')
        result = frank_directory.run(changed, input_dir=source, cleanup_mode='rename_remove_old', confirmation=digest)
        assert result['phase'] == 'awaiting_confirmation'
        assert (source / older).exists()

        confirmed = _context(profile, tmp_path, 'confirmed')
        frank_directory.run(confirmed, input_dir=source, cleanup_mode='rename_remove_old',
                            confirmation=result['confirmation'])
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
            manifest = json.loads(zipped.read('collection_report.json'))
            assert manifest['expected'] == 2 and manifest['processed'] == 1 and manifest['failed'] == 1

        offline = _context(profile, tmp_path, 'offline', mode='offline')
        assert originals.run(offline, source_ids=(observed,))['coverage'] == 'complete'
        assert len(http.requests) == 2
        with ZipFile(next(offline.output_dir.glob('*.zip'))) as zipped:
            assert zipped.read('obs_tabl20с.xlsx') == original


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
