from datetime import datetime, timezone
from hashlib import sha256

from stratbox.core.network.contracts import HttpResponse, HttpStreamResponse
from stratbox.sdk import LocalProfile
from stratbox.sdk.analytical._retained import retained_materials
from stratbox.shared.data.materials.acquisition import RequestSpec
from stratbox.shared.data.processing import SourceStateKey
from stratbox.shared.identity import ByteIdentity


class FixtureHTTP:
    def describe_route(self, request):
        from stratbox.core.network import HttpRouteBinding
        return HttpRouteBinding.direct(request)

    def __init__(self, status, body=b'', *, etag='"issue-v1"'):
        self.status, self.body, self.requests = status, body, []
        self.etag = etag

    def exchange_into(self, request, sink, *, cancelled):
        assert not cancelled()
        self.requests.append(request)
        sink.write(self.body)
        response = HttpResponse(self.status, b'', {'ETag': self.etag, 'Content-Type': 'text/csv'},
            datetime.now(timezone.utc), 'https://fixture.example/',
            target_sha256=sha256(request.url.encode()).hexdigest(), wire_size=len(self.body))
        return HttpStreamResponse(response, ByteIdentity.of(self.body))


def _receive(box, issue_id, *, baseline=None):
    request = RequestSpec(f'https://fixture.example/{issue_id}.csv', source_id='fixture.series',
        metadata={'issue_id': issue_id, 'asset_id': 'main'})
    inputs = {'request': request, 'destination': 'originals'}
    if baseline is not None:
        inputs['retained'] = baseline
    with box.invoke('command.material.receive', inputs=inputs) as result:
        assert result.outcome == 'succeeded', result.diagnostics
        return result.output('reference'), result.output('evidence')


def test_retained_original_reopens_after_restart_and_uses_exact_validators(tmp_path):
    contents = b'key,value\na,1\n'
    options = dict(directory=tmp_path / 'profile', artifact_root=tmp_path / 'materials')
    key = SourceStateKey('fixture.series', '2026-11', 'main')
    other_keys = (SourceStateKey('fixture.series', '2026-12', 'main'),
                  SourceStateKey('fixture.series', '2026-11', 'other'),
                  SourceStateKey('fixture.series', None, 'main'))
    with LocalProfile(**options, providers={'http': FixtureHTTP(200, contents)}) as profile:
        original, _ = _receive(profile.box, key.issue_id)

    for _ in range(2):
        http = FixtureHTTP(304)
        with LocalProfile(**options, providers={'http': http}) as profile:
            retained = retained_materials(profile.box, (key, *other_keys))
            assert tuple(retained) == (key,)
            entry = retained[key]
            assert entry.reference.identity == original.identity
            assert entry.reference.metadata['filename'] == '2026-11.csv'
            assert profile.box.evidence.summary(entry.accepted_use).data_stage == 'raw'
            assert entry.baseline.validators == {'etag': '"issue-v1"'}
            matched, evidence = _receive(profile.box, key.issue_id, baseline=entry.baseline)
            assert matched.effect_id == original.effect_id
            assert evidence.status_code == 304
            assert http.requests[0].headers['if-none-match'] == '"issue-v1"'

    http = FixtureHTTP(200, contents, etag='"issue-v2"')
    with LocalProfile(**options, providers={'http': http}) as profile:
        entry = retained_materials(profile.box, (key,))[key]
        same, evidence = _receive(profile.box, key.issue_id, baseline=entry.baseline)
        assert http.requests[0].headers['if-none-match'] == '"issue-v1"'
        assert same.identity == original.identity
        assert evidence.status_code == 200 and retained_materials(profile.box, (key,))[key].baseline.validators == {
            'etag': '"issue-v2"'}

    with LocalProfile(**options, providers={'http': FixtureHTTP(200, b'key,value\na,2\n')}) as profile:
        revised, _ = _receive(profile.box, key.issue_id)
        assert revised.identity != original.identity
        assert retained_materials(profile.box, (key,))[key].reference.identity == revised.identity

    (options['artifact_root'] / revised.location).write_bytes(b'wrong')
    with LocalProfile(**options) as profile:
        assert (options['artifact_root'] / original.location).read_bytes() == contents
        failures = {}
        assert retained_materials(profile.box, (key,), failures=failures) == {}
        assert failures[key] == 'retained_identity_mismatch'

    (options['artifact_root'] / revised.location).unlink()
    with LocalProfile(**options) as profile:
        failures = {}
        assert retained_materials(profile.box, (key,), failures=failures) == {}
        assert failures[key] == 'retained_file_missing'
