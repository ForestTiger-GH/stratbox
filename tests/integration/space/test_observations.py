"""Public managed routes use only the last owner-proved attachment observation."""
from dataclasses import replace
from hashlib import sha256

import pytest

from stratbox.core.network import HttpRouteBinding, HttpStreamResponse
from stratbox.core.runtime.capabilities import CapabilityRequirement, ProviderBinding
from stratbox.core.storage.space import observations
from stratbox.sdk import DataSpace
from stratbox.shared.identity import ByteIdentity
from tests.integration.notebook_tasks.http_fixture import ResourceHTTP
from tests.integration.space.test_flat_originals import TARGET, workbook_bytes
from tests.integration.space.test_series import (
    BANK, DAY, FORM, FORMS_INDEX, HTML, OFFICES_PAGE, archive_bytes, dbf_bytes,
)

URL = 'https://www.cbr.ru/vfs/statistics/BankSector/Mortgage/02_02_Mortgage.xlsx'
FORM_URL = 'https://www.cbr.ru/vfs/credit/forms/101-20260401.zip'


class Conditional(ResourceHTTP):
    """Reply 304 only to the exact current strong validator."""

    def __init__(self, resources):
        super().__init__(resources)
        self.headers = []
        self.version = '"a"'
        self.streams = []

    def describe_route(self, request):
        return HttpRouteBinding.direct(request)

    def exchange(self, request, *, cancelled=None):
        self.headers.append({key.lower(): value for key, value in request.headers.items()})
        response = super().exchange(request, cancelled=cancelled)
        match = self.headers[-1].get('if-none-match') == self.version
        return replace(response, status_code=304 if match else 200, body=b'' if match else response.body,
                       headers={**response.headers, 'ETag': self.version}, wire_size=0 if match else response.wire_size)

    def exchange_into(self, request, sink, *, cancelled=None):
        self.streams.append(request.url)
        response = self.exchange(request, cancelled=cancelled)
        sink.write(response.body)
        return HttpStreamResponse(replace(response, body=b''), ByteIdentity.of(response.body))


class Buffered(Conditional):
    exchange_into = None


def _scoped(http, scope='public'):
    return ProviderBinding('test-origin', CapabilityRequirement('http'), 'ready', http, scope_id=scope)


def _current(space, target=TARGET, **options):
    result = space.acquire(target, **options)
    row, = result.manifest['source_observations']
    ref = result.original_ref
    assert row['observation'] == observations.lookup(space.store, ref)[0]
    assert space.open_result(result.manifest['task']['name'], result.run_id).original_ref == ref
    return ref, row


@pytest.mark.parametrize('adapter', [Conditional, Buffered])
def test_validate_after_restart_tracks_current_proof_and_rejects_stale_validators(tmp_path, adapter):
    body = workbook_bytes('one')
    http = adapter({URL: (body, 'application/octet-stream')})
    options = dict(providers={'http': _scoped(http)}, reuse='validate')
    with DataSpace.open(tmp_path, **options) as space:
        assert space.audit_observations() == {'originals': 0, 'installed': False, 'indexed': 0}
        first, row = _current(space)
        assert row['body_check'] == 'read' and row['http_status'] == 200
        assert space.read(first) == body
        pointer = observations.lookup(space.store, first)[1]
        assert pointer['http_status'] == 200 and pointer['sha256'] == sha256(body).hexdigest()
    with DataSpace.open(tmp_path, **options) as space:
        assert space.preflight('operation.series.acquire', target=TARGET).counts == {'revalidate': 1}
        assert http.requests == [URL]
        second, checked = _current(space)
        proof = observations.lookup(space.store, second)[1]
        assert second.key == first.key and checked['body_check'] == 'validated'
        assert proof['http_status'] == 304 and proof['effect'] == pointer['effect']
        assert proof['evidence'] != pointer['evidence']
        assert checked['observation_pin'] == row['observation']
        assert checked['observed_at'] == proof['observed_at']
        assert http.headers[-1]['if-none-match'] == '"a"'
        http.version = '"b"'
        same, reread = _current(space)
        assert same.key == first.key and reread['body_check'] == 'unchanged'
        assert reread['http_status'] == 200
        http.version = '"c"'
        http.resources[URL] = workbook_bytes('two'), 'application/octet-stream'
        changed, update = _current(space)
        assert http.headers[-1]['if-none-match'] == '"b"'
        assert update['body_check'] == 'changed' and changed.revision != first.revision
        assert space.read(first) == body
    with DataSpace.open(tmp_path, mode='refresh', **options) as space:
        fresh, row = _current(space)
        assert 'if-none-match' not in http.headers[-1] and row['http_status'] == 200
    with DataSpace.open(tmp_path, mode='offline', **options) as space:
        local = space.acquire(TARGET)
        assert local.original_ref == fresh and local.manifest['source_observations'][0]['body_check'] == 'not_checked'
    assert http.requests == [URL] * 5
    assert http.streams == ([URL] * 5 if adapter is Conditional else [])


def test_lost_pointer_rebuilt_from_journal_and_index_never_gets_attachment_validator(tmp_path):
    body = archive_bytes({'B1.dbf': dbf_bytes(b'0001.20')})
    http = Conditional({FORMS_INDEX: (f'<a href="{FORM_URL}">101</a>'.encode(), 'text/html'),
                        FORM_URL: (body, 'application/zip')})
    with DataSpace.open(tmp_path, providers={'http': _scoped(http)}, reuse='validate') as space:
        first, row = _current(space, FORM, issue=DAY)
        with space.store._db:
            space.store._db.execute('DROP TABLE source_observations')
        assert space.audit_observations()['installed'] is False
        assert space.audit_observations(apply=True)['repaired'] == 1
        assert observations.lookup(space.store, first)[0] == row['observation']
        second, checked = _current(space, FORM, issue=DAY)
        assert first.key == second.key and space.read(second) == body
        assert checked['http_status'] == 304 and checked['listing_check'] == 'observed'
        assert http.requests == [FORMS_INDEX, FORM_URL] * 2
        assert all('if-none-match' not in h for h in http.headers[:-1])
        assert http.headers[-1]['if-none-match'] == '"a"'


def test_direct_records_have_no_hidden_retained_html(tmp_path):
    http = Conditional({OFFICES_PAGE: (HTML.read_bytes(), 'text/html')})
    with DataSpace.open(tmp_path, providers={'http': _scoped(http)}, reuse='validate') as space:
        for _ in range(2):
            result = space.acquire(BANK)
            assert result.table('offices') and not result.original_refs
            assert result.manifest['source_observations'][0]['http_status'] == 200
        assert not space.inventory(BANK) and not space.audit_observations()['installed']
        assert not (tmp_path / '.stratbox/jobs/cbr_originals').exists()
    assert http.requests == [OFFICES_PAGE] * 2 and not http.streams


def test_unscoped_or_different_provider_cannot_reuse_owner_validator(tmp_path):
    http = Buffered({URL: (workbook_bytes('one'), 'application/octet-stream')})
    for provider in (http, http, _scoped(http), _scoped(http, 'different')):
        with DataSpace.open(tmp_path, providers={'http': provider}, reuse='validate') as space:
            result = space.acquire(TARGET)
            assert result.manifest['source_observations'][0]['http_status'] == 200
            assert 'if-none-match' not in http.headers[-1]
    assert http.requests == [URL] * 4
