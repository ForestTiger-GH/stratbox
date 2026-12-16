"""A decoded byte cache cannot replace a consumer's material access authority."""
from contextlib import contextmanager
from dataclasses import replace
from pathlib import PurePosixPath
import sys
from threading import Event
from time import monotonic, sleep

import pytest

from stratbox.actions.model import AccessRequirement
from stratbox.core.execution.work.basis import invocation_shape
from stratbox.core.formats import json as decoding
from stratbox.core.materials.references import provider_scope
from stratbox.core.storage.filestore import LocalFileStore
from stratbox.core.storage.staged_values import StagedValueStore
from stratbox.sdk import StrategyBox
from stratbox.shared.data.materials.attribution import IdentifiedMaterial, SourceClaim
from stratbox.shared.data.materials.carriers import ImmutableMaterialRef, Material


PAYLOAD = b'{"value":1}'


def probe_json_reads(monkeypatch, *, before=None, after=None):
    """Observe the decoder's actual stream without replacing access or verification."""
    open_material = decoding.open_material

    @contextmanager
    def observed(value, context):
        if before is not None:
            before(value, context)
        with open_material(value, context) as stream:
            yield stream
        if after is not None:
            after(value, context)

    monkeypatch.setattr(decoding, 'open_material', observed)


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


def test_filestore_operation_and_requiredness_are_part_of_invocation_shape():
    with StrategyBox() as box:
        plan = box.prepare('command.json.decode', inputs={'material': Material(PAYLOAD)})
        command = plan.tasks[0].command
        values = box.session._coordinator._values
        shape = invocation_shape(command, values)
        for operation, required in (('enumerate', True), ('read', False)):
            changed = replace(command, access_requirements=(AccessRequirement('filestore', 'scope'),
                AccessRequirement('filestore', operation, required=required)))
            assert invocation_shape(changed, values) != shape
        reordered = replace(command, access_requirements=tuple(reversed(command.access_requirements)))
        assert invocation_shape(reordered, values) == shape


@pytest.mark.parametrize('concurrent', (False, True), ids=('completed', 'inflight'))
def test_missing_lazy_read_capability_does_not_join_buffered_work(tmp_path, monkeypatch, concurrent):
    class InventoryStore:
        def listdir(self, location):
            pytest.fail('A decoder must never call inventory operations')

    original = Material(PAYLOAD)
    with StrategyBox(providers={'filestore': LocalFileStore(tmp_path)}) as writer:
        with writer.invoke('command.artifact.commit', inputs={'material': original,
                'destination': 'objects'}) as committed:
            assert committed.outcome == 'succeeded', committed.diagnostics
            reference = committed.output('reference')

    entered, release = Event(), Event()

    def pause_before_read(value, context):
        if concurrent and type(value) is Material:
            entered.set()
            assert release.wait(5)

    probe_json_reads(monkeypatch, before=pause_before_read)
    with StrategyBox(providers={'filestore': InventoryStore()}) as box:
        first = box.submit('command.json.decode', inputs={'material': original})
        try:
            if concurrent:
                assert entered.wait(3)
            else:
                with first.result(3) as decoded:
                    assert decoded.outcome == 'succeeded', decoded.diagnostics
                    assert not decoded.binding.providers
            second = box.submit('command.json.decode', inputs={'material': reference})
            with second.result(3) as rejected:
                assert_refused(rejected, 'provider.capability_missing')
                assert not any(fact.kind in {'binding.resolved', 'work.joined', 'work.reused'}
                    for fact in box.session.journal.read(run_id=rejected.run_id))
        finally:
            release.set()
        if concurrent:
            with first.result(3) as decoded:
                assert decoded.outcome == 'succeeded', decoded.diagnostics
                assert not decoded.binding.providers


@pytest.mark.parametrize('concurrent', (False, True), ids=('completed', 'inflight'))
def test_unconfirmed_retained_claim_cannot_use_buffered_decode_work(tmp_path, monkeypatch, concurrent):
    store = LocalFileStore(tmp_path)
    original = Material(PAYLOAD)
    claimed = ImmutableMaterialRef('never-retained', original.identity,
        effect_id='unconfirmed', accepted_value_id='unaccepted',
        provider_scope=provider_scope(store, 'never-retained'))
    entered, release = Event(), Event()

    def pause_after_read(value, context):
        if concurrent and isinstance(value, Material):
            entered.set()
            while not release.wait(.002):
                context.checkpoint()

    probe_json_reads(monkeypatch, after=pause_after_read)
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
    calls = []
    probe_json_reads(monkeypatch, after=lambda value, context: calls.append(value))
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
        assert isinstance(calls[0], ImmutableMaterialRef)
        assert calls[0].accepted_value_id == reference.accepted_value_id


@pytest.mark.parametrize('concurrent', (False, True), ids=('completed', 'inflight'))
def test_source_conflict_cannot_use_an_equal_buffered_decode(monkeypatch, concurrent):
    source = Material(PAYLOAD, source_id='fixture.right')
    conflicting = IdentifiedMaterial(source, SourceClaim('fixture.wrong'))
    entered, release = Event(), Event()

    def pause_after_read(value, context):
        if concurrent and isinstance(value, Material):
            entered.set()
            assert release.wait(5)

    probe_json_reads(monkeypatch, after=pause_after_read)
    with StrategyBox() as box:
        first = box.submit('command.json.decode', inputs={'material': source})
        try:
            if concurrent:
                assert entered.wait(3)
            else:
                with first.result(3) as valid:
                    assert valid.outcome == 'succeeded', valid.diagnostics
            second = box.submit('command.json.decode', inputs={'material': conflicting})
            wait_for_consumer(second)
        finally:
            release.set()
        with second.result(3) as rejected:
            assert_refused(rejected, 'source.context_conflict')
            assert not any(fact.kind in {'work.joined', 'work.reused'}
                for fact in box.session.journal.read(run_id=rejected.run_id))
        if concurrent:
            with first.result(3) as valid:
                assert valid.outcome == 'succeeded', valid.diagnostics


def test_equal_json_carrier_bytes_keep_the_effective_charset_in_the_work_basis():
    fallback = Material(b'{"value":"\xc3\xa9"}')
    latin1 = replace(fallback, charset='latin-1')
    with StrategyBox() as box:
        for carrier, value, event in (
                (fallback, 'é', 'work.started'), (latin1, 'Ã©', 'work.started'),
                (fallback, 'é', 'work.reused')):
            with box.invoke('command.json.decode', inputs={'material': carrier}) as decoded:
                assert decoded.outcome == 'succeeded', decoded.diagnostics
                assert decoded.output('physical').value == {'value': value}
                assert any(fact.kind == event for fact in box.session.journal.read(run_id=decoded.run_id))


def test_buffered_json_reuses_after_unrelated_provider_opens_and_isolates_activations(tmp_path):
    filestore = LocalFileStore(tmp_path)
    material = Material(PAYLOAD)

    def invoke(box, expected_work):
        with box.invoke('command.json.decode', inputs={'material': material}) as decoded:
            assert decoded.outcome == 'succeeded', decoded.diagnostics
            assert decoded.output('physical').value == {'value': 1}
            assert not decoded.binding.providers
            assert decoded.binding.deferred_providers == ('filestore',)
            facts = box.session.journal.read(run_id=decoded.run_id)
            assert any(fact.kind == expected_work for fact in facts)
            run = box.session._coordinator._runs[decoded.run_id]
            task = run.tasks[run.root_ids[0]]
            assert task.work_key
            return decoded.binding.runtime_activation_id, task.work_key, decoded.accepted_use('physical')

    with StrategyBox(providers={'filestore': filestore}, provider_discovery=False) as first:
        initial = invoke(first, 'work.started')
        first.session.resolve_provider('secrets')
        repeated = invoke(first, 'work.reused')
        assert initial[:2] == repeated[:2]
        assert initial[2] != repeated[2]
        assert first.session.resolve_provider('filestore') is filestore
        assert invoke(first, 'work.reused')[:2] == initial[:2]
        with StrategyBox(providers={'filestore': filestore}, provider_discovery=False) as second:
            separate = invoke(second, 'work.started')
            assert initial[0] != separate[0]
            assert initial[1] != separate[1]


@pytest.mark.skipif(not hasattr(sys, 'set_int_max_str_digits'), reason='Interpreter has no integer conversion limit')
def test_changed_interpreter_integer_limit_cannot_use_an_old_json_completion():
    original = sys.get_int_max_str_digits()
    try:
        sys.set_int_max_str_digits(0)
        with StrategyBox() as box:
            for expected_work in ('work.started', 'work.reused'):
                with box.invoke('command.json.decode', inputs={'material': Material(PAYLOAD)}) as decoded:
                    assert decoded.outcome == 'succeeded', decoded.diagnostics
                    assert any(fact.kind == expected_work
                        for fact in box.session.journal.read(run_id=decoded.run_id))
            sys.set_int_max_str_digits(sys.int_info.str_digits_check_threshold)
            with box.invoke('command.json.decode', inputs={'material': Material(PAYLOAD)}) as decoded:
                assert decoded.outcome == 'succeeded', decoded.diagnostics
                facts = box.session.journal.read(run_id=decoded.run_id)
                assert any(fact.kind == 'work.started' for fact in facts)
                assert not any(fact.kind in {'work.joined', 'work.reused'} for fact in facts)
    finally:
        sys.set_int_max_str_digits(original)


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
