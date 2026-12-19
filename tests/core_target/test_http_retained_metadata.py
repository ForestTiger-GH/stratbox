"""Qualified HTTP 304 reuse restores current request semantics over retained bytes."""
from dataclasses import replace
from datetime import datetime, timezone
from hashlib import sha256
from io import BytesIO
from urllib.parse import urlsplit
from zipfile import ZipFile

import pytest

from stratbox.core.effects.state import FileEffectState
from stratbox.core.network.contracts import HttpResponse, HttpStreamResponse
from stratbox.core.storage.evidence.store import StateEvidenceStore
from stratbox.core.storage.source_state.projection import _compact_reference
from stratbox.core.storage.filestore import LocalFileStore
from stratbox.sdk import StrategyBox
from stratbox.shared.data.assessment import Assessment
from stratbox.shared.data.materials.acquisition import RequestSpec, RetainedRepresentation
from stratbox.shared.data.processing import processing_input_identity
from stratbox.shared.data.source_context import SourceCoordinate, SourceUse
from stratbox.shared.identity import ByteIdentity


class StreamingHTTP:
    def describe_route(self, request):
        from stratbox.core.network import HttpRouteBinding
        return HttpRouteBinding.direct(request)

    def __init__(self):
        self.responses, self.requests = [], []

    def exchange_into(self, request, sink, *, cancelled):
        self.requests.append(request)
        status, body, headers = self.responses.pop(0)
        assert not cancelled()
        sink.write(body)
        response = HttpResponse(status, b'', headers, datetime.now(timezone.utc),
            'https://' + urlsplit(request.url).hostname + '/',
            target_sha256=sha256(request.url.encode()).hexdigest(), wire_size=len(body))
        return HttpStreamResponse(response, ByteIdentity.of(body))

    def exchange(self, *args, **options):
        raise AssertionError('The retained-byte route must use streaming HTTP.')


@pytest.fixture
def acquisition(tmp_path):
    http = StreamingHTTP()
    store = LocalFileStore(tmp_path / 'materials')
    with StateEvidenceStore.open(tmp_path / 'journal') as journal:
        with StrategyBox(store=journal, providers={'http': http, 'filestore': store,
                'effect_state': FileEffectState(tmp_path / 'effects')}) as box:
            yield box, http


def first_receive(box, http, request):
    body = b'key,value\na,1\n'
    http.responses.append((200, body, {'ETag': '"same-edition"', 'Content-Type': 'text/csv'}))
    with box.invoke('command.material.receive', inputs={
            'request': request, 'destination': 'originals'}) as received:
        assert received.outcome == 'succeeded', received.diagnostics
        return (received.output('reference'), received.output('evidence'),
            received.accepted_use('evidence'), body)


def conditional_fetch(box, http, request, reference, evidence, evidence_use):
    retained = RetainedRepresentation(reference, evidence.representation_identity,
        {'etag': evidence.headers['etag']}, evidence.observed_at, (),
        evidence.request_identity, evidence=evidence, evidence_use=evidence_use)
    http.responses.append((304, b'', {'ETag': '"same-edition"'}))
    with box.invoke('command.material.fetch', inputs={'request': request, 'retained': retained},
            parameters={'placement': 'staged'}) as fetched:
        assert fetched.outcome == 'succeeded', fetched.diagnostics
        assert fetched.output('request').headers['If-None-Match'] == '"same-edition"'
        return fetched.output('material'), fetched.output('evidence')


def physical_seal(reference):
    return tuple(getattr(reference, name) for name in ('location', 'identity', 'provider_id',
        'guarantee', 'accepted_value_id', 'effect_id', 'provider_scope'))


def test_qualified_304_restores_compacted_request_metadata_without_changing_physical_seals(acquisition):
    box, http = acquisition
    request = RequestSpec('https://fixture.example/table.csv', source_id='fixture.table',
        observation_id='first-poll', metadata={'issue_id': '2026-11', 'asset_id': 'main',
            'label': 'current logical request', 'role': 'asset',
            'media_type': 'application/request-shadow', 'charset': 'request-shadow',
            'source_id': 'metadata.source-shadow'})
    original, evidence, evidence_use, _ = first_receive(box, http, request)
    compact = _compact_reference(original)
    assert 'filename' not in compact.metadata and 'label' not in compact.metadata
    current_use = SourceUse(SourceCoordinate(request.source_id, issue_id='2026-11',
        asset_id='main', material_identity=original.identity), 'material', 'declared',
        'current-logical-use')
    current_assessment = Assessment('partial')
    compact = replace(compact, source_uses=(current_use,), assessment=current_assessment,
        metadata={**compact.metadata, 'stale_logical_key': 'previous request'})
    before = box.session.lookup_effect(original.effect_id)
    current, fresh = conditional_fetch(box, http,
        replace(request, observation_id='second-poll'), compact, evidence, evidence_use)
    assert physical_seal(current) == physical_seal(original)
    assert box.session.lookup_effect(original.effect_id) == before
    assert current.source_uses == (current_use,) and current.assessment == current_assessment
    assert current.lineage == compact.lineage
    assert current.metadata['filename'] == 'table.csv'
    assert current.metadata['issue_id'] == '2026-11'
    assert current.metadata['asset_id'] == 'main'
    assert current.metadata['label'] == 'current logical request'
    assert 'stale_logical_key' not in current.metadata
    assert current.source_id == request.source_id
    assert current.metadata['source_id'] == request.source_id
    assert current.media_type == original.media_type == 'text/csv'
    assert current.metadata['media_type'] == original.media_type
    assert current.charset == original.charset is None
    assert current.metadata['charset'] is None
    assert fresh.status_code == 304 and fresh.validation_kind == 'retained_validation'
    assert fresh.material_identity == original.identity and fresh.retained_effect_id == original.effect_id
    assert fresh.observation_id == 'second-poll' and fresh != evidence
    expected = replace(original, source_uses=(current_use,), assessment=current_assessment)
    assert processing_input_identity(current) == processing_input_identity(expected)
    assert len(http.requests) == 2 and http.requests[-1].headers['if-none-match'] == '"same-edition"'
    assert box.session.staging.status()['objects'] == 0


def test_retained_fetch_reports_missing_read_before_http(tmp_path):
    http = StreamingHTTP()
    store = LocalFileStore(tmp_path / 'materials')
    effects = tmp_path / 'effects'
    request = RequestSpec('https://fixture.example/table.csv', source_id='fixture.table')
    with StateEvidenceStore.open(tmp_path / 'journal') as journal:
        with StrategyBox(store=journal, providers={'http': http, 'filestore': store,
                'effect_state': FileEffectState(effects)}) as writer:
            reference, evidence, evidence_use, _ = first_receive(writer, http, request)
        retained = RetainedRepresentation(reference, evidence.representation_identity,
            {'etag': evidence.headers['etag']}, evidence.observed_at, request_identity=evidence.request_identity,
            evidence=evidence, evidence_use=evidence_use)
        with StrategyBox(store=journal, providers={'http': http, 'filestore': object(),
                'effect_state': FileEffectState(effects)}) as reader:
            with reader.invoke('command.material.fetch', inputs={'request': request, 'retained': retained},
                    parameters={'placement': 'staged'}) as result:
                assert result.outcome == 'failed' and not result.outputs
                assert 'provider.capability_missing' in result.diagnostic_codes
                assert any(item.context.get('subject') == 'filestore.read' for item in result.diagnostics)
                assert len(http.requests) == 1


def test_304_retries_without_validators_if_retained_bytes_change_in_flight(acquisition, tmp_path, monkeypatch):
    box, http = acquisition
    request = RequestSpec('https://fixture.example/table.csv', source_id='fixture.table')
    reference, evidence, evidence_use, _ = first_receive(box, http, request)
    retained = RetainedRepresentation(reference, evidence.representation_identity,
        {'etag': evidence.headers['etag']}, evidence.observed_at, request_identity=evidence.request_identity,
        evidence=evidence, evidence_use=evidence_use)
    transport = StreamingHTTP.exchange_into

    def observe(transport_provider, request, sink, *, cancelled):
        if 'if-none-match' in request.headers:
            (tmp_path / 'materials' / reference.location).write_bytes(b'changed retained contents')
        return transport(transport_provider, request, sink, cancelled=cancelled)

    monkeypatch.setattr(StreamingHTTP, 'exchange_into', observe)
    fresh_body = b'key,value\na,2\n'
    http.responses.extend(((304, b'', {'ETag': '"same-edition"'}),
        (200, fresh_body, {'ETag': '"new-edition"', 'Content-Type': 'text/csv'})))
    with box.invoke('command.material.fetch', inputs={'request': request, 'retained': retained},
            parameters={'placement': 'staged'}) as result:
        result.require()
        assert result.output('material').identity == ByteIdentity.of(fresh_body)
        assert result.output('evidence').status_code == 200
    assert len(http.requests) == 3
    assert http.requests[-2].headers['if-none-match'] == '"same-edition"'
    assert 'if-none-match' not in http.requests[-1].headers


def archive(box, material):
    arguments = {'inputs': {'members': (material,)}, 'parameters': {'placement': 'buffered'}}
    basis = box.processing_basis('command.archive.pack', **arguments)
    with box.invoke('command.archive.pack', **arguments) as packed:
        assert packed.outcome == 'succeeded', packed.diagnostics
        with ZipFile(BytesIO(packed.output('material').data)) as zipped:
            names = tuple(zipped.namelist())
            contents = tuple(zipped.read(name) for name in names)
        return basis, names, contents, packed.output('material').identity


def test_current_304_filename_changes_unnamed_zip_members_and_processing_basis(acquisition):
    box, http = acquisition
    request = RequestSpec('https://fixture.example/table.csv', source_id='fixture.table',
        metadata={'filename': 'first-publication.csv', 'issue_id': '2026-11'})
    original, evidence, evidence_use, body = first_receive(box, http, request)
    first_basis, first_names, first_contents, first_bytes = archive(box, original)
    changed = replace(request, metadata={**request.metadata, 'filename': 'renamed-publication.csv'})
    current, _ = conditional_fetch(box, http, changed, _compact_reference(original), evidence, evidence_use)
    second_basis, second_names, second_contents, second_bytes = archive(box, current)
    assert physical_seal(current) == physical_seal(original)
    assert first_names == ('first-publication.csv',)
    assert second_names == ('renamed-publication.csv',)
    assert first_contents == second_contents == (body,)
    assert first_basis != second_basis and first_bytes != second_bytes


@pytest.mark.parametrize('change', ('source', 'issue', 'assessment', 'source_use'))
def test_retained_equal_bytes_keep_distinct_logical_work_contexts(acquisition, change):
    box, http = acquisition
    request = RequestSpec('https://fixture.example/table.csv', source_id='fixture.table',
        metadata={'issue_id': '2026-11', 'asset_id': 'main'})
    original, evidence, evidence_use, _ = first_receive(box, http, request)
    compact = _compact_reference(original)
    changed_request = request
    if change == 'source':
        changed_request = replace(request, source_id='fixture.other-table')
    elif change == 'issue':
        changed_request = replace(request, metadata={**request.metadata, 'issue_id': '2026-12'})
    elif change == 'assessment':
        compact = replace(compact, assessment=Assessment('partial'))
    else:
        compact = replace(compact, source_uses=(SourceUse(SourceCoordinate(request.source_id,
            issue_id='2026-11', material_identity=original.identity), 'material', 'declared'),))
    if change in ('source', 'issue'):
        # Another resource at the same address needs a fresh body, even if
        # the response ultimately has the same physical identity.
        retained = RetainedRepresentation(compact, evidence.representation_identity,
            {'etag': evidence.headers['etag']}, evidence.observed_at, request_identity=evidence.request_identity,
            evidence=evidence, evidence_use=evidence_use)
        http.responses.append((200, b'key,value\na,1\n', {'ETag': '"same-edition"', 'Content-Type': 'text/csv'}))
        with box.invoke('command.material.receive', inputs={
                'request': changed_request, 'destination': 'originals', 'retained': retained}) as received:
            received.require()
            current, fresh = received.output('reference'), received.output('evidence')
        assert 'if-none-match' not in http.requests[-1].headers
        assert fresh.status_code == 200 and fresh.resource_identity != evidence.resource_identity
    else:
        current, fresh = conditional_fetch(box, http, changed_request, compact, evidence, evidence_use)
        assert fresh.status_code == 304
    assert physical_seal(current) == physical_seal(original)
    assert fresh.material_identity == original.identity
    assert processing_input_identity(current) != processing_input_identity(original)
    if change == 'source':
        assert current.source_id == changed_request.source_id
    elif change == 'issue':
        assert current.metadata['issue_id'] == '2026-12'
    else:
        assert current.assessment == compact.assessment and current.source_uses == compact.source_uses
