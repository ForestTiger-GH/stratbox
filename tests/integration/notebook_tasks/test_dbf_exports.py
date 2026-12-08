"""A complete DBF batch preserves physical semantics through ordinary SDK calls."""
import csv
from datetime import datetime, timezone
from hashlib import sha256
from io import BytesIO, StringIO
import json
from zipfile import ZipFile

import pytest

from examples.tasks.dbf_exports import export_dbf_batch
from stratbox.core.effects.state import FileEffectState
from stratbox.core.network.contracts import HttpResponse, HttpStreamResponse
from stratbox.core.storage.evidence.store import StateEvidenceStore
from stratbox.core.storage.filestore import LocalFileStore
from stratbox.sdk import StrategyBox
from stratbox.shared.data.dbf import DBFEncodingOverride, DBFPreservationPolicy
from stratbox.shared.identity import ByteIdentity
from tests.integration.standard_routes.test_selective_form_exports_example import dbf_bytes


INDEX = 'https://www.cbr.ru/banking_sector/otchetnost-kreditnykh-organizaciy/'
FEED = 'cbr.reporting_forms.publications'


def archive_bytes(members):
    sink = BytesIO()
    with ZipFile(sink, 'w') as archive:
        for name, value in members.items():
            archive.writestr(name, value)
    return sink.getvalue()


class HTTP:
    def __init__(self, resources):
        self.resources, self.requests = resources, []

    def exchange(self, request):
        self.requests.append(request.url)
        assert request.url == INDEX
        index = ''.join(f'<a href="{url}">Observed physical form archive</a>'
            for url in self.resources).encode()
        return HttpResponse(200, index, {'Content-Type': 'text/html'}, datetime.now(timezone.utc),
            'https://www.cbr.ru/', target_sha256=sha256(request.url.encode()).hexdigest(), wire_size=len(index))

    def exchange_into(self, request, sink, *, cancelled):
        self.requests.append(request.url)
        assert not cancelled()
        body = self.resources[request.url]
        sink.write(body)
        response = HttpResponse(200, b'', {'Content-Type': 'application/zip'}, datetime.now(timezone.utc),
            'https://www.cbr.ru/', target_sha256=sha256(request.url.encode()).hexdigest(), wire_size=len(body))
        return HttpStreamResponse(response, ByteIdentity.of(body))


def run_batch(tmp_path, resources, **kwargs):
    http, store = HTTP(resources), LocalFileStore(tmp_path / 'materials')
    with StateEvidenceStore.open(tmp_path / 'journal') as journal:
        with StrategyBox(store=journal, providers={'http': http, 'filestore': store,
                'effect_state': FileEffectState(tmp_path / 'effects')}) as box:
            report = export_dbf_batch(box, formats=('zip', 'rar'), output='exports/task.zip', **kwargs)
            assert box.session.staging.status()['objects'] == 0
            for exported in report['exports']:
                assert all(box.session.lookup_effect(identity).status == 'confirmed'
                    for identity in exported['receipt_ids'])
    return report, http.requests, tmp_path / 'materials' / 'exports' / 'task.zip'


def test_window_discovers_actual_dates_exports_every_dbf_and_preserves_lexemes(tmp_path):
    first = 'https://www.cbr.ru/vfs/credit/forms/999-20260401.zip'
    second = 'https://www.cbr.ru/vfs/credit/forms/999-20260601.zip'
    outside = 'https://www.cbr.ru/vfs/credit/forms/999-20270101.zip'
    members = {'tables/BANKS.DBF': dbf_bytes(b'0001.20'), 'tables/DETAIL.DBF': dbf_bytes(b''),
        'readme.txt': b'Physical non-DBF member outside the caller selection.'}
    policy = DBFPreservationPolicy(encoding='cp866', encoding_basis='caller', include_deleted=True,
        overrides=(DBFEncodingOverride(FEED, '2026-04-01', 'tables/BANKS.DBF', 'cp1251',
            'Explicit controlled member override.', asset_id='form-0409999'),))
    report, requests, delivered = run_batch(tmp_path,
        {first: archive_bytes(members), second: archive_bytes({'VALUES.DBF': dbf_bytes(b'-0004.00')}),
            outside: archive_bytes({'OUTSIDE.DBF': dbf_bytes(b'1.00')})},
        forms=('999', '0409999'), date_from='2026-04-01', date_to='2026-06-30',
        policy=policy, missing_policy='reject', failure_policy='reject')
    assert requests == [INDEX, first, second]
    assert report['selected_issue_dates'] == ['2026-04-01', '2026-06-01']
    assert report['requested_forms'] == ['form-0409999']
    assert report['status'] == 'complete' and report['source_completeness'] == 'observed_only'
    assert len(report['exports']) == 3
    assert ByteIdentity.of(delivered.read_bytes()).sha256 == report['archive_sha256']
    with ZipFile(delivered) as archive:
        manifest = json.loads(archive.read('task-manifest.json'))
        assert manifest['publisher_calendar_claimed'] is False
        assert manifest['selection_scope'] == 'observed_publisher_issues_in_window'
        for issue in report['selected_issue_dates']:
            coordinate = json.loads(archive.read(f'form-0409999/{issue}/manifest.json'))
            assert coordinate['status'] == 'succeeded'
        for name, raw in list(members.items())[:2]:
            prefix = f'form-0409999/2026-04-01/{name}'
            evidence = json.loads(archive.read(prefix + '.preservation.json'))
            rows = list(csv.reader(StringIO(archive.read(prefix + '.csv').decode('utf-8'))))
            assert rows[0] == ['CODE', 'VALUE']
            assert rows[1] == ['001', '0001.20' if name.endswith('BANKS.DBF') else '']
            assert rows[2] == ['002', '0002.30']
            assert evidence['deleted_record_ordinals'] == [2]
            assert evidence['preservation']['record_order'] == 'physical'
            assert evidence['preservation']['deleted_records'] == 'included'
            assert evidence['source'] == {'sha256': sha256(raw).hexdigest(), 'size': len(raw)}
            assert evidence['encoding']['effective'] == ('cp1251' if name.endswith('BANKS.DBF') else 'cp866')


def test_eligible_policy_records_missing_coordinate_and_continues_after_corrupt_dbf(tmp_path):
    url = 'https://www.cbr.ru/vfs/credit/forms/999-20260401.zip'
    body = archive_bytes({'first.DBF': dbf_bytes(b'1.20'), 'bad.DBF': b'Invalid DBF bytes',
        'last.DBF': dbf_bytes(b'3.40')})
    report, requests, delivered = run_batch(tmp_path, {url: body}, forms=('999',),
        issues=('2026-04-01', '2026-05-01'), policy=DBFPreservationPolicy(),
        missing_policy='eligible', failure_policy='record')
    assert requests == [INDEX, url]
    assert report['status'] == 'partial' and report['delivery_status'] == 'confirmed'
    assert len(report['exports']) == 2
    assert [value['status'] for value in report['outcomes']] == ['partial', 'not_observed']
    assert report['outcomes'][0]['failures'][0]['member'] == 'bad.DBF'
    with ZipFile(delivered) as archive:
        missing = json.loads(archive.read('form-0409999/2026-05-01/manifest.json'))
        assert missing['status'] == 'not_observed' and missing['exports'] == []
        assert len(json.loads(archive.read('form-0409999/2026-04-01/manifest.json'))['exports']) == 2


def test_strict_missing_membership_stops_before_acquisition(tmp_path):
    url = 'https://www.cbr.ru/vfs/credit/forms/999-20260401.zip'
    with pytest.raises(RuntimeError, match='every requested form/date archive'):
        run_batch(tmp_path, {url: archive_bytes({'A.DBF': dbf_bytes(b'1.20')})}, forms=('999',),
            issues=('2026-04-01', '2026-05-01'), policy=DBFPreservationPolicy(),
            missing_policy='reject', failure_policy='reject')
    assert not (tmp_path / 'materials' / 'exports' / 'task.zip').exists()


def test_window_keeps_each_unknown_forms_actual_cadence_without_cross_form_obligations(tmp_path):
    # These forms have no analytical model. Physical preservation still uses
    # their actual independent publisher coordinates rather than F101/F102 rules.
    urls = ('https://www.cbr.ru/vfs/credit/forms/999-20260401.zip',
        'https://www.cbr.ru/vfs/credit/forms/999-20260601.zip',
        'https://www.cbr.ru/vfs/credit/forms/998-20260401.zip')
    report, requests, delivered = run_batch(tmp_path,
        {url: archive_bytes({'VALUES.DBF': dbf_bytes(b'1.20')}) for url in urls},
        forms=('999', '998'), date_from='2026-04-01', date_to='2026-06-30',
        policy=DBFPreservationPolicy(), missing_policy='reject', failure_policy='reject')
    assert requests == [INDEX, *urls]
    assert report['status'] == 'complete' and report['unobserved_forms'] == []
    assert {(value['asset_id'], value['issue_id']) for value in report['outcomes']} == {
        ('form-0409999', '2026-04-01'), ('form-0409999', '2026-06-01'),
        ('form-0409998', '2026-04-01')}
    assert len(report['exports']) == 3
    with ZipFile(delivered) as archive:
        assert 'form-0409998/2026-06-01/manifest.json' not in archive.namelist()
