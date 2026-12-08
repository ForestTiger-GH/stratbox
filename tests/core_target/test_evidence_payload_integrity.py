"""Canonical verification checks payload meaning, budgets and historical roots."""
import json

import pytest

from stratbox.core.storage.evidence.store import StateEvidenceStore
from stratbox.core.storage.evidence import payloads
from stratbox.shared.data.codecs.canonical import canonical_tree
from stratbox.shared.data.codecs.identity import fingerprint
from stratbox.shared.data.datasets.models import SnapshotRef
from stratbox.shared.data.materials.carriers import ImmutableMaterialRef
from stratbox.shared.data.state_evidence import AuthorityQuery
from stratbox.shared.identity import ByteIdentity


def encoded_size(value):
    return len(json.dumps(canonical_tree(value), sort_keys=True,
        separators=(',', ':'), ensure_ascii=True).encode())


def commit(journal, name, value, *, payload=None, identity=None):
    if payload is None:
        payload = journal.acceptance.prepare_value(value, lease_id=name)
    try:
        fact = journal.acceptance.commit_acceptance(commit_id=name, run_id='run-' + name, scope_id='root',
            command_id='command.fixture.payload', records=({
                'accepted_value_id':'accepted-' + name,
                'value_identity':fingerprint(value) if identity is None else identity,
                'output_name':'value', 'producer_action_id':'command.fixture.payload',
                'producer_authority':'none', 'value_payload_ref':payload, 'payload_status':'retained',
            },))
    finally:
        journal.acceptance.release_prepared(name)
    record, = journal.evidence.acceptance_records(fact)
    return fact, record['accepted_use_ref'], payload


@pytest.mark.parametrize('durable', (False, True))
def test_coherent_false_value_binding_is_rejected_by_reads_verification_and_export(tmp_path, durable):
    with (StateEvidenceStore.open(tmp_path / 'ledger') if durable else StateEvidenceStore.memory()) as journal:
        value = {'measure':42, 'label':'retained'}
        _, valid, payload = commit(journal, 'valid', value)
        _, forged, _ = commit(journal, 'forged', value, payload=payload,
            identity=fingerprint({'different':value}))
        # Both occurrences and every immutable envelope are internally valid;
        # only the second semantic binding disagrees with the shared payload.
        assert journal.evidence.value(valid) == value
        assert tuple(journal._backend.objects.closure(journal._backend._roots()))
        with pytest.raises(ValueError, match='evidence.object_corrupt'):
            journal.evidence.value(forged)
        with pytest.raises(ValueError, match='evidence.object_corrupt'):
            journal.validate_integrity()
        destination = tmp_path / 'invalid-export'
        with pytest.raises(ValueError, match='evidence.object_corrupt'):
            journal.export_checkpoint(destination)
        assert not destination.exists()


def test_coherent_omitted_dependency_manifest_cannot_be_exported(tmp_path):
    with StateEvidenceStore.open(tmp_path / 'ledger') as journal:
        external = ImmutableMaterialRef('object', ByteIdentity.of(b'original'), provider_scope='files')
        value = {'external':external, 'body':'large retained value' * 10000}
        original = payloads.prepare_payload(value, journal._backend.objects, max_value_bytes=journal._backend.max_value_bytes)
        assert original.kind == 'value.manifest'
        descriptor = dict(journal._backend.objects.get(original))
        descriptor['dependencies'] = journal._backend.objects.manifest('value.dependencies', ())
        forged = journal._backend.objects.put('value.manifest', descriptor)
        _, accepted, _ = commit(journal, 'omitted-dependency', value, payload=forged)
        assert tuple(payloads.payload_dependencies(forged, journal._backend.objects)) == ()
        assert tuple(journal._backend.objects.closure(journal._backend._roots()))
        with pytest.raises(ValueError, match='evidence.object_corrupt'):
            journal.evidence.value(accepted)
        with pytest.raises(ValueError, match='evidence.object_corrupt'):
            journal.validate_integrity()
        destination = tmp_path / 'invalid-export'
        with pytest.raises(ValueError, match='evidence.object_corrupt'):
            journal.export_checkpoint(destination)
        assert not destination.exists()


@pytest.mark.parametrize('large', (False, True))
def test_validation_charges_each_unique_payload_once_across_accepted_occurrences(monkeypatch, large):
    value = {'value':'shared' * (20000 if large else 1)}
    size = encoded_size(value)
    with StateEvidenceStore.memory(max_payload_validation_bytes=size) as journal:
        _, first, payload = commit(journal, 'first', value)
        _, second, repeated = commit(journal, 'second', value)
        assert first != second and payload == repeated
        observed, validate = [], payloads.validate_payload
        def tracked(ref, objects, **limits):
            observed.append((ref, limits['max_bytes']))
            return validate(ref, objects, **limits)
        monkeypatch.setattr(payloads, 'validate_payload', tracked)
        result = journal.validate_integrity()
        assert observed == [(payload, size)]
        assert result['verified_payloads'] == 1
        assert result['validated_payload_bytes'] == size


def test_aggregate_decoded_limit_refuses_the_second_unique_payload_before_decode(tmp_path, monkeypatch):
    first_value, second_value = {'value':'a' * 100000}, {'value':'b' * 100000}
    size = encoded_size(first_value)
    assert encoded_size(second_value) == size
    with StateEvidenceStore.memory(max_payload_validation_bytes=2 * size - 1) as journal:
        _, _, first = commit(journal, 'first', first_value)
        commit(journal, 'duplicate', first_value)
        _, _, second = commit(journal, 'second', second_value)
        observed, validate = [], payloads.validate_payload
        def tracked(ref, objects, **limits):
            observed.append(ref)
            return validate(ref, objects, **limits)
        monkeypatch.setattr(payloads, 'validate_payload', tracked)
        with pytest.raises(ValueError, match='evidence.object_limit'):
            journal.validate_integrity()
        assert len(observed) == 1 and observed[0] in {first, second}
        observed.clear()
        destination = tmp_path / 'over-budget-export'
        with pytest.raises(ValueError, match='evidence.object_limit'):
            journal.export_checkpoint(destination)
        assert len(observed) == 1 and not destination.exists()


def test_historical_group_preserves_external_dependencies_until_its_roots_retire(tmp_path):
    directory = tmp_path / 'ledger'
    material = ImmutableMaterialRef('original', ByteIdentity.of(b'body'), provider_scope='files')
    snapshot = SnapshotRef('snapshot', 'datasets', 'semantic-identity', 'dataset-scope')
    value = {'material':material, 'snapshot':snapshot, 'body':'history' * 20000}
    expected = {fingerprint(material), fingerprint(snapshot)}
    with StateEvidenceStore.open(directory) as journal:
        fact, accepted, payload = commit(journal, 'history', value)
        assert {fingerprint(ref) for ref in journal.retained_references()} == expected
        journal.journal.register_consumer('fixture.history')
        journal.journal.acknowledge('fixture.history', journal.journal.read_page())
        journal.retire_accepted((accepted,))
        journal.journal.prune(fact.sequence)
        assert journal.evidence.authority(AuthorityQuery('source_use', 'irrelevant', accepted)).status == 'retired'
        assert {fingerprint(ref) for ref in journal.retained_references()} == expected
        assert journal.validate_integrity()['verified_payloads'] == 1
        checkpoint = tmp_path / 'historical-checkpoint'
        journal.export_checkpoint(checkpoint)
    with StateEvidenceStore.checkpoint_view(checkpoint) as exported:
        assert {fingerprint(ref) for ref in exported.retained_references()} == expected
        assert exported.validate_integrity()['verified_payloads'] == 1
    with StateEvidenceStore.open(directory) as reopened:
        assert {fingerprint(ref) for ref in reopened.retained_references()} == expected
        assert reopened.retire_group('history')
        assert tuple(reopened.retained_references()) == ()
        assert reopened.validate_integrity()['verified_payloads'] == 0
        reclaimed = reopened.collect_objects()
        assert reclaimed['scan_complete'] and reclaimed['objects_deleted'] > 0
        with pytest.raises(ValueError, match='evidence.object_missing'):
            reopened.evidence.read_object(payload)


def test_retirement_cannot_hide_a_false_binding_while_historical_roots_survive(tmp_path):
    directory = tmp_path / 'ledger'
    with StateEvidenceStore.open(directory) as journal:
        value = {'historical':'retained value' * 10000}
        fact, accepted, _ = commit(journal, 'false-history', value,
            identity=fingerprint({'another':value}))
        journal.journal.register_consumer('fixture.history')
        journal.journal.acknowledge('fixture.history', journal.journal.read_page())
        journal.retire_accepted((accepted,))
        journal.journal.prune(fact.sequence)
        with pytest.raises(ValueError, match='evidence.object_corrupt'):
            journal.validate_integrity()
        destination = tmp_path / 'invalid-history-export'
        with pytest.raises(ValueError, match='evidence.object_corrupt'):
            journal.export_checkpoint(destination)
        assert not destination.exists()
    with StateEvidenceStore.open(directory) as reopened:
        with pytest.raises(ValueError, match='evidence.object_corrupt'):
            reopened.validate_integrity()
        assert reopened.retire_group('false-history')
        assert reopened.validate_integrity()['verified_payloads'] == 0
