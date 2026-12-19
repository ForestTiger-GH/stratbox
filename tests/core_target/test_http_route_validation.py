"""One physical publisher representation, one admitted path and one bounded fallback."""
from dataclasses import replace
from datetime import datetime, timezone
from hashlib import sha256
from urllib.parse import urlsplit

import pytest

from stratbox.core.network import HttpRequest, HttpResponse, HttpStreamResponse, HttpsEndpoint, HttpsRoute
from stratbox.core.network import RoutedTransport, describe_http_route
from stratbox.core.runtime.http_access import HttpOffer
from stratbox.sdk import LocalProfile
from stratbox.sdk.analytical._retained import retained_materials
from stratbox.shared.data.materials.acquisition import BoundFetchEvidence, RequestSpec
from stratbox.shared.data.processing import SourceStateKey
from stratbox.shared.identity import ByteIdentity

REQUEST = RequestSpec('https://publisher.example/annual.csv?year=2026',
    source_id='fixture.table', metadata={'issue_id': '2026', 'asset_id': 'main', 'role': 'asset'})
KEY = SourceStateKey('fixture.table', '2026', 'main')
ROUTE = HttpsRoute('annual', ('publisher.example',), 'https://relay.example/public/', conditional_get=True)
WIRE = 'https://relay.example/public/annual.csv?year=2026'
BODY = b'region,people\nA,123\n'
MODIFIED = 'Wed, 21 Oct 2015 07:28:00 GMT'


class Wire:
    def __init__(self, *responses):
        self.responses = list(responses)
        self.calls = []

    def _read(self, request, sink=None):
        self.calls.append(request)
        status, body, headers = self.responses.pop(0)
        if sink is not None:
            sink.write(body)
        response = HttpResponse(status, b'' if sink is not None else body, headers,
            datetime.now(timezone.utc), 'https://' + urlsplit(request.url).hostname, 'tls_host',
            sha256(request.url.encode()).hexdigest(), len(body))
        return response if sink is None else HttpStreamResponse(response, ByteIdentity.of(body))

    def exchange(self, request, *, cancelled=None):
        return self._read(request)

    def exchange_into(self, request, sink, *, cancelled):
        assert not cancelled()
        return self._read(request, sink)


class Route(RoutedTransport):
    def __init__(self, backend, route=ROUTE):
        super().__init__(backend, (route,), direct_hosts=frozenset())
        self.events = []

    def observe_validation(self, event):
        self.events.append(event)


def _profile(root, adapter):
    return LocalProfile(root / 'profile', artifact_root=root / 'bodies', providers={'http': adapter})


def _seed(root, headers, route=ROUTE):
    backend = Wire((200, BODY, headers))
    with _profile(root, Route(backend, route)) as profile:
        with profile.box.invoke('command.material.receive', inputs={
                'request': REQUEST, 'destination': 'raw'}) as result:
            result.require()
            assert isinstance(result.output('evidence'), BoundFetchEvidence)
            assert result.output('evidence').route_policy_identity == route.policy_identity
            assert len(backend.calls) == 1
            return result.output('reference'), result.output('evidence')


def _repeat(root, adapter, *, request=REQUEST, placement='buffered', failure=None):
    with _profile(root, adapter) as profile:
        entry = retained_materials(profile.box, [KEY])[KEY]
        inputs = {'request': request}
        if entry.baseline:
            inputs['retained'] = entry.baseline
        with profile.box.invoke('command.material.fetch', inputs=inputs,
                                parameters={'placement': placement}) as result:
            if failure:
                assert result.outcome == 'failed' and failure in result.diagnostic_codes, result.diagnostics
                assert not result.outputs
                return
            result.require()
            return result.output('material'), result.output('evidence')


@pytest.mark.parametrize('placement', ('staged', 'buffered'))
@pytest.mark.parametrize('headers, expected', (
    ({'ETag': '"v1"', 'Last-Modified': MODIFIED}, {'if-none-match': '"v1"'}),
    ({'ETag': 'W/"v1"'}, {'if-none-match': 'W/"v1"'}),
    ({'Last-Modified': MODIFIED}, {'if-modified-since': MODIFIED}),
))
def test_restart_revalidates_on_the_same_known_route(tmp_path, placement, headers, expected):
    original, previous = _seed(tmp_path, {**headers, 'Vary': 'Accept-Encoding, User-Agent'})
    wire = Wire((304, b'', {}))
    route = Route(wire)
    request = replace(REQUEST, headers={'If-None-Match': '*', 'iF-MODIFIED-sINCE': 'bogus'})
    current, evidence = _repeat(tmp_path, route, request=request, placement=placement)
    sent, = wire.calls
    assert sent.url == WIRE and sent.max_redirects == 0
    assert dict(sent.headers) == expected
    assert current.effect_id == original.effect_id and current.identity == ByteIdentity.of(BODY)
    assert evidence.status_code == 304 and evidence.observed_at > previous.observed_at
    assert evidence.route_kind == 'routed' and evidence.route_id == ROUTE.route_id
    assert evidence.actual_target_identity == sha256(WIRE.encode()).hexdigest()
    assert evidence.logical_target_identity == sha256(REQUEST.url.encode()).hexdigest()
    assert evidence.observed_origin_assurance == 'provider_reported'
    assert evidence.transport_assurance == 'tls_host'
    assert route.events == ['accepted_304']


@pytest.mark.parametrize('change', (
    'gateway', 'policy', 'capability', 'scope', 'asset', 'role', 'format', 'fresh', 'unknown',
))
def test_changed_basis_reads_full_body_without_a_validator(tmp_path, change):
    _seed(tmp_path, {'ETag': '"v1"'})
    request = REQUEST
    route = ROUTE
    if change == 'gateway':
        route = replace(route, gateway_base='https://alternate.example/public/')
    elif change == 'policy':
        route = replace(route, source_hosts=route.source_hosts + ('another.example',))
    elif change == 'capability':
        route = replace(route, conditional_get=False)
    elif change == 'fresh':
        request = replace(request, freshness='fresh')
    elif change != 'unknown':
        key = {'scope': 'access_scope', 'asset': 'asset_id'}.get(change, change)
        request = replace(request, metadata={**request.metadata, key: 'other'})
    wire = Wire((200, BODY, {'ETag': '"v1"'}))
    transport = wire if change == 'unknown' else Route(wire, route)
    _, evidence = _repeat(tmp_path, transport, request=request)
    sent, = wire.calls
    assert not sent.headers and evidence.status_code == 200
    if change == 'gateway':
        assert sent.url.startswith('https://alternate.example/')


@pytest.mark.parametrize('headers', (
    {'ETag': 'missing-quotes'}, {'ETag': '*'}, {'ETag': '"a", "b"'},
    {'ETag': '"v1"', 'Vary': 'X-Unspecified'}, {'Last-Modified': 'yesterday'},
))
def test_unqualified_response_metadata_does_not_authorize_a_condition(tmp_path, headers):
    _seed(tmp_path, headers)
    wire = Wire((200, BODY, {}))
    _repeat(tmp_path, Route(wire))
    sent, = wire.calls
    assert not sent.headers


@pytest.mark.parametrize('reply', ({'ETag': '"changed"'}, {'Vary': 'Accept-Language'}))
def test_incompatible_304_has_one_unconditional_attempt_on_the_same_path(tmp_path, reply):
    _seed(tmp_path, {'ETag': '"v1"'})
    wire = Wire((304, b'', reply), (200, BODY + b'B,456\n', {'ETag': '"v2"'}))
    route = Route(wire)
    _, evidence = _repeat(tmp_path, route)
    first, second = wire.calls
    assert first.url == second.url == WIRE
    assert first.headers == {'if-none-match': '"v1"'} and not second.headers
    assert evidence.status_code == 200 and evidence.material_identity != ByteIdentity.of(BODY)
    assert route.events == ['rejected_304', 'unconditional_retry', 'changed_200']


@pytest.mark.parametrize('placement', ('staged', 'buffered'))
def test_304_payload_is_a_protocol_failure_without_downloading_again(tmp_path, placement):
    _seed(tmp_path, {'ETag': '"v1"'})
    wire = Wire((304, b'unexpected', {}))
    route = Route(wire)
    _repeat(tmp_path, route, placement=placement, failure='http.304_body_forbidden')
    assert len(wire.calls) == 1 and route.events == ['rejected_304']


@pytest.mark.parametrize('field', ('target_sha256', 'route_id', 'logical_target_sha256'))
def test_incorrect_route_proof_stops_the_plan_without_direct_retry(tmp_path, field):
    class Inconsistent(Route):
        def exchange(self, request, **kwargs):
            return replace(super().exchange(request, **kwargs),
                           **{field: 'other' if field == 'route_id' else '0' * 64})
    _seed(tmp_path, {'ETag': '"v1"'})
    wire = Wire((304, b'', {}))
    route = Inconsistent(wire)
    _repeat(tmp_path, route, failure='http.destination_forbidden')
    assert route.events == ['rejected_304'] and len(wire.calls) == 1


def test_explicit_route_policy_is_required_and_only_permitted_fields_pass():
    endpoint = HttpsEndpoint('publisher.example', '/annual.csv', allow_query=True)
    req = HttpRequest('GET', REQUEST.url, (endpoint,))
    wire = Wire()
    strict = Route(wire)
    assert describe_http_route(strict, req).conditional_get
    assert not describe_http_route(Wire(), req).conditional_get
    assert not wire.calls
    default = replace(ROUTE, conditional_get=False)
    assert default.policy_identity != ROUTE.policy_identity
    with pytest.raises(ValueError):
        default.wire_request(replace(req, headers={'If-None-Match': '"v1"'}))
    for headers in ({'If-None-Match': '*'}, {'if-none-match': '"a", "b"'},
                    {'If-None-Match': '"v1"', 'If-Modified-Since': MODIFIED},
                    {'if-modified-since': 'yesterday'}, {'Authorization': 'private'}):
        with pytest.raises(ValueError):
            ROUTE.wire_request(replace(req, headers=headers))
    with pytest.raises(ValueError):
        describe_http_route(strict, HttpRequest('GET', 'https://other.example/file',
                                                (HttpsEndpoint('other.example', '/file'),)))


def test_http_offers_are_intersections_without_touching_dynamic_attributes():
    class BufferedOnly:
        def exchange(self, request, **kwargs):
            raise AssertionError('No exchange is part of capability discovery')

    class Wrapper(BufferedOnly):
        def exchange_into(self, request, sink, *, cancelled):
            raise AssertionError('The wrapped provider cannot stream')

    wrapped = Wrapper()
    wrapped.http_offer = HttpOffer.snapshot(BufferedOnly())
    assert HttpOffer.snapshot(wrapped).operations == {'fetch_buffered'}
    assert HttpOffer.snapshot(Route(BufferedOnly())).operations == {'fetch_buffered'}
    assert HttpOffer.snapshot(object()).operations == frozenset()
