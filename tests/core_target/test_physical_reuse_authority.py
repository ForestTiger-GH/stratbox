"""A decoded byte cache cannot replace a consumer's material access authority."""
from dataclasses import replace
from pathlib import PurePosixPath
from threading import Event
from time import monotonic, sleep

import pytest

from stratbox.core.formats import decoding
from stratbox.core.materials.references import provider_scope
from stratbox.core.storage.filestore import LocalFileStore
from stratbox.core.storage.staged_values import StagedValueStore
from stratbox.sdk import StrategyBox
from stratbox.shared.data.materials.carriers import ImmutableMaterialRef, Material


PAYLOAD = b'{"value":1}'


def wait_for_consumer(handle):
    deadline = monotonic() + 3
    while monotonic() < deadline:
        if handle.done() or any(state in {'running', 'waiting_shared', 'awaiting_acceptance', 'failed'}
                for state in handle.snapshot()['tasks'].values()):
            return
        sleep(.002)
    pytest.fail('The controlled material consumer did not become runnable')


def assert_refused(result, code):
    assert result.outcome == 'failed', result.diagnostics
    assert not result.outputs
    assert code in result.diagnostic_codes
    assert 'diagnostic.contract_violation' not in result.diagnostic_codes


@pytest.mark.parametrize('concurrent', (False, True), ids=('completed', 'inflight'))
def test_unconfirmed_retained_claim_cannot_use_buffered_decode_work(tmp_path, monkeypatch, concurrent):
    store = LocalFileStore(tmp_path)
    original = Material(PAYLOAD)
    claimed = ImmutableMaterialRef('never-retained', original.identity,
        effect_id='unconfirmed', accepted_value_id='unaccepted',
        provider_scope=provider_scope(store, 'never-retained'))
    entered, release = Event(), Event()
    read = decoding.bounded_material_bytes

    def controlled_read(value, context, *, max_bytes):
        body = read(value, context, max_bytes=max_bytes)
        if concurrent and isinstance(value, Material):
            entered.set()
            while not release.wait(.002):
                context.checkpoint()
        return body

    monkeypatch.setattr(decoding, 'bounded_material_bytes', controlled_read)
    with StrategyBox(providers={'filestore': store}) as box:
        first = box.submit('command.json.decode', inputs={'material': original})
        if concurrent:
            try:
                assert entered.wait(3)
                second = box.submit('command.json.decode', inputs={'material': claimed})
                wait_for_consumer(second)
            finally:
                release.set()
        else:
            with first.result(3) as decoded:
                assert decoded.outcome == 'succeeded', decoded.diagnostics
                assert decoded.output('physical').value == {'value': 1}
            second = box.submit('command.json.decode', inputs={'material': claimed})
        with second.result(3) as rejected:
            assert_refused(rejected, 'storage.confirmed_retention_required')
            assert not any(fact.kind in {'work.joined', 'work.reused'}
                for fact in box.session.journal.read(run_id=rejected.run_id))
        if concurrent:
            with first.result(3) as decoded:
                assert decoded.outcome == 'succeeded', decoded.diagnostics
                assert decoded.output('physical').value == {'value': 1}
        with box.invoke('command.json.decode', inputs={'material': original}) as following:
            assert following.outcome == 'succeeded', following.diagnostics
            assert following.output('physical').value == {'value': 1}


@pytest.mark.parametrize(('field', 'value', 'code'), (
    ('location', 'never-retained', 'storage.provider_scope_conflict'),
    ('provider_id', 'different-provider', 'storage.confirmed_retention_required'),
    ('provider_scope', 'different-scope', 'storage.provider_scope_conflict'),
    ('guarantee', 'named_delivery', 'storage.immutable_provider_required'),
    ('effect_id', 'unconfirmed', 'storage.confirmed_retention_required'),
    ('accepted_value_id', 'unaccepted', 'storage.confirmed_retention_required'),
))
def test_retained_decode_cache_preserves_each_exact_access_requirement(tmp_path, field, value, code):
    store = LocalFileStore(tmp_path)
    with StrategyBox(providers={'filestore': store}) as box:
        with box.invoke('command.artifact.commit', inputs={'material': Material(PAYLOAD),
                'destination': 'objects'}) as committed:
            assert committed.outcome == 'succeeded', committed.diagnostics
            reference = committed.output('reference')
        with box.invoke('command.json.decode', inputs={'material': reference}) as decoded:
            assert decoded.outcome == 'succeeded', decoded.diagnostics
            assert decoded.output('physical').value == {'value': 1}
        if field == 'location':
            value = str(PurePosixPath(reference.location).with_name(value))
        with box.invoke('command.json.decode', inputs={'material': replace(reference, **{field: value})}) as rejected:
            assert_refused(rejected, code)
            assert not any(fact.kind == 'work.reused'
                for fact in box.session.journal.read(run_id=rejected.run_id))


def test_same_confirmed_carrier_keeps_source_neutral_decode_sharing(tmp_path, monkeypatch):
    store = LocalFileStore(tmp_path)
    read, calls = decoding.bounded_material_bytes, []

    def counted_read(value, context, *, max_bytes):
        body = read(value, context, max_bytes=max_bytes)
        calls.append(value)
        return body

    monkeypatch.setattr(decoding, 'bounded_material_bytes', counted_read)
    with StrategyBox(providers={'filestore': store}) as box:
        with box.invoke('command.artifact.commit', inputs={'material': Material(PAYLOAD),
                'destination': 'objects'}) as committed:
            assert committed.outcome == 'succeeded', committed.diagnostics
            reference = committed.output('reference')
        for source in ('A', 'B'):
            attributed = replace(reference, metadata={**reference.metadata, 'source_id': source})
            with box.invoke('command.json.decode', inputs={'material': attributed}) as decoded:
                assert decoded.outcome == 'succeeded', decoded.diagnostics
                assert decoded.output('physical').value == {'value': 1}
                assert decoded.output('physical').material.source_id == source
                if source == 'B':
                    assert any(fact.kind == 'work.reused'
                        for fact in box.session.journal.read(run_id=decoded.run_id))
        assert len(calls) == 1


@pytest.mark.parametrize('foreign', (False, True), ids=('expired', 'foreign-session'))
def test_staged_access_refusal_precedes_an_equal_buffered_cache_hit(foreign):
    other = StagedValueStore() if foreign else None
    with StrategyBox() as box:
        store = other if foreign else box.session.staging
        try:
            with store.builder('fixture-stage') as writer:
                writer.write(PAYLOAD)
                reference = writer.seal()
            if not foreign:
                store.release('fixture-stage')
            with box.invoke('command.json.decode', inputs={'material': Material(PAYLOAD)}) as cached:
                assert cached.outcome == 'succeeded', cached.diagnostics
            with pytest.raises(ValueError, match='stage.foreign_session' if foreign else 'stage.expired_reference'):
                box.invoke('command.json.decode', inputs={'material': reference})
        finally:
            store.release('fixture-stage')
            if other is not None:
                other.close()
        assert store.status()['objects'] == 0
