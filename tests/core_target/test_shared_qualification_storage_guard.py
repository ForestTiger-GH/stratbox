"""Shared proof storage is explicitly guarded before a new encoding is used."""
from hashlib import sha256
import json

import pytest

from stratbox.core.storage.evidence.store import StateEvidenceStore
from stratbox.core.storage.schema import STORAGE_EPOCH, validate_directory_schema
from stratbox.shared.data.codecs.identity import fingerprint
from stratbox.shared.data.state_evidence import AcceptedUseRef
from stratbox.shared.data.source_context import SourceCoordinate, SourceUse


def files(directory):
    return {path.relative_to(directory).as_posix(): sha256(path.read_bytes()).hexdigest()
        for path in directory.rglob('*') if path.is_file()}


def test_shared_proof_guard_roundtrips_exactly_through_checkpoint_and_cold_owner(tmp_path):
    directory = tmp_path / 'journal'
    expected = {'basis': ('actual', 'basis'), 'scope': 'one'}
    with StateEvidenceStore.open(directory) as journal:
        assert 'features' not in json.loads((directory / 'schema.json').read_text())
        common = journal.acceptance.prepare_value({'basis': expected['basis']}, lease_id='fixture')
        root = journal.acceptance.prepare_value({'scope': 'one'}, shared_ref=common, lease_id='fixture')
        marker = json.loads((directory / 'schema.json').read_text())
        assert marker['features'] == ['disjoint-mapping/1']
        # The previous reader's exact marker contract rejects the feature key.
        assert marker != {'schema': 'stratbox.storage/1', 'epoch': STORAGE_EPOCH, 'owner': 'journal'}
        value_identity = fingerprint(expected)
        journal.acceptance.commit_acceptance(commit_id='fixture', run_id='fixture', records=({
            'accepted_value_id': 'proof', 'value_identity': value_identity,
            'producer_action_id': 'command.fixture', 'value_payload_ref': root},))
        journal.acceptance.release_prepared('fixture')
        reference = AcceptedUseRef(journal.journal.stream_id, 'proof', value_identity)
        assert journal.evidence.value(reference) == expected
        journal.collect_objects()
        checkpoint = tmp_path / 'checkpoint'
        journal.export_checkpoint(checkpoint)
        assert json.loads((checkpoint / 'schema.json').read_text()) == marker
    with StateEvidenceStore.open(directory) as cold, StateEvidenceStore.open(checkpoint) as recovered:
        assert cold.evidence.value(reference) == recovered.evidence.value(reference) == expected
        assert cold.validate_integrity()['verified_payloads'] == 3
        assert recovered.validate_integrity()['verified_payloads'] == 3


@pytest.mark.parametrize('features', (['unknown/1'], ['disjoint-mapping/1', 'disjoint-mapping/1'], [], None))
def test_unsupported_or_malformed_feature_marker_refuses_before_mutation(tmp_path, features):
    directory = tmp_path / 'journal'
    with StateEvidenceStore.open(directory):
        pass
    marker = json.loads((directory / 'schema.json').read_text())
    marker['features'] = features
    (directory / 'schema.json').write_text(json.dumps(marker))
    before = files(directory)
    with pytest.raises(ValueError, match='storage.schema_incompatible'):
        StateEvidenceStore.open(directory)
    assert files(directory) == before


def test_exact_occurrence_projection_reads_only_consumed_proofs(tmp_path):
    with StateEvidenceStore.open(tmp_path / 'journal') as journal:
        journal.acceptance.commit_acceptance(commit_id='fixture', run_id='fixture', records=({
            'accepted_value_id': 'value', 'value_identity': 'scientific-value',
            'producer_action_id': 'command.fixture', 'source_uses': tuple(
                SourceUse(SourceCoordinate('source.' + str(i))) for i in range(1000))},))
        reference = AcceptedUseRef(journal.journal.stream_id, 'value', 'scientific-value')
        narrow = journal.evidence.accepted_record(reference, max_bytes=65536, proof_fields=('input_bindings',))
        assert narrow['accepted_use_ref'] == reference
        assert 'source_uses' not in narrow and 'qualification_claims' not in narrow
        with pytest.raises(ValueError, match='evidence.object_limit'):
            journal.evidence.accepted_record(reference, max_bytes=65536)
