"""Offline normalized source-state growth probe with one fixed scientific body.

Run ``python scripts/probe_source_state.py``. The temporary SQLite owners are
removed after measuring. Every run verifies exact result/link counts, compact
journal facts, bounded records and the complete rollback of a rejected group.
"""
from __future__ import annotations

import json
from pathlib import Path
import platform
import sqlite3
import tempfile
import time

from stratbox.core.runtime.source_projection import advance_source_state
from stratbox.core.storage.evidence.store import StateEvidenceStore
from stratbox.core.storage.source_state import SQLiteSourceState
from stratbox.core.storage.source_state.ports import encode
from stratbox.shared.data.assessment import Assessment
from stratbox.shared.data.codecs.identity import fingerprint
from stratbox.shared.data.datasets.models import SourceDataset
from stratbox.shared.data.source_context import SourceCoordinate, SourceUse
from stratbox.shared.data.state_evidence import AcceptedUseRef
from stratbox.shared.identity import ByteIdentity


def probe(*, observation_count=15000, source_counts=(1, 10, 50, 100, 1000, 4000), root=None):
    rows = tuple({'period': '2026-11-30', 'metric': 'fixture.balance', 'subject': str(number), 'value': number}
        for number in range(observation_count))
    members = tuple('observation-' + str(number) for number in range(observation_count))
    assessment = Assessment('complete', expected=members, observed=members)
    measurements = []
    with tempfile.TemporaryDirectory(prefix='stratbox-source-state-', dir=root) as directory:
        temporary = Path(directory)
        for count in source_counts:
            started = time.perf_counter()
            uses = tuple(SourceUse(SourceCoordinate(f'fixture.source.{number}', issue_id='2026-11-30',
                asset_id='main', material_identity=ByteIdentity.of(str(number).encode())),
                'source', 'verified', f'proof-{number}') for number in range(count))
            dataset = SourceDataset('fixture', rows, {'unit': 'RUB'}, '2026-11-30', assessment=assessment, source_uses=uses)
            with StateEvidenceStore.open(temporary / str(count) / 'journal', max_record_bytes=4096,
                    max_object_bytes=32 * 1024**2) as store, SQLiteSourceState(
                    temporary / str(count) / 'state.sqlite', max_record_bytes=4096) as state:
                journal = store.journal
                payload_ref = store.acceptance.prepare_value(dataset, lease_id='probe-value')
                assert payload_ref is not None
                fact = store.acceptance.commit_acceptance(commit_id='one-output', run_id='qualification', command_id='command.fixture', records=({
                    'accepted_value_id': 'one-result', 'value_identity': fingerprint(dataset),
                    'producer_action_id': 'command.fixture', 'producer_authority': 'validation',
                    'output_name': 'dataset', 'data_stage': 'observations',
                    'processing_basis': ('inputs', 'rules', 'build'), 'source_uses': uses,
                    'assessment': assessment, 'certificate_ids': tuple(f'proof-{number}' for number in range(count)),
                    'value_payload_ref': payload_ref, 'payload_status': 'retained'},))
                store.acceptance.release_prepared('probe-value')
                advance_source_state(state, journal, store.evidence,
                    store.capacity.reconcile_projection_capacity)
                summary = state.result(AcceptedUseRef(journal.stream_id, 'one-result', fingerprint(dataset)), max_bytes=4096)
                restored = store.evidence.value(summary.accepted_use_ref, max_bytes=32 * 1024**2)
                assert fingerprint(restored) == summary.value_identity
                usage = state.storage_usage()
                assert usage['logical_rows']['result_index'] == 1
                assert usage['logical_rows']['source_links'] == count
                assert summary.source_link_count == count and summary.assessment_complete
                assert summary.value_payload_ref == payload_ref and summary.assessment_ref is not None
                assert state.validate_integrity()
                bounded = state.read((f'fixture.source.{count - 1}',), stream_id=journal.stream_id, limit=2, max_bytes=8192)
                assert bounded.complete and len(bounded.results) == len(bounded.matching_links) == 1
                with SQLiteSourceState(temporary / str(count) / 'refused.sqlite', max_records=count + 2,
                        max_record_bytes=4096) as refused:
                    from stratbox.core.storage.source_state.errors import SourceStateCapacityExceeded
                    before = journal.checkpoint().consumers.copy()
                    try:
                        advance_source_state(refused, journal, store.evidence,
                            store.capacity.reconcile_projection_capacity, consumer_id='capacity-refusal')
                    except SourceStateCapacityExceeded as error:
                        assert error.dimension == 'records'
                    else:
                        raise AssertionError('The intentionally undersized projection was accepted')
                    assert refused.storage_usage()['hot_records'] == 0 and refused.checkpoint(journal.stream_id) is None
                    assert journal.checkpoint().consumers['capacity-refusal'] == 0
                    assert all(journal.checkpoint().consumers[name] == cursor for name, cursor in before.items())
                measurements.append({'observations': observation_count, 'source_uses': count,
                    'results': usage['logical_rows']['result_index'], 'links': usage['logical_rows']['source_links'],
                    'journal_fact_bytes': len(encode(fact).encode()), 'result_summary_bytes': len(encode(summary).encode()),
                    'canonical_value_bytes': len(encode(dataset).encode()), 'payload_root_bytes': payload_ref.size, 'proof_record_bytes': summary.assessment_ref.size,
                    'logical_rows': usage['hot_records'], 'logical_bytes': usage['hot_bytes'],
                    'database_bytes': usage['physical_bytes']['database'], 'wal_bytes': usage['physical_bytes']['wal'],
                    'seconds': round(time.perf_counter() - started, 4), 'atomic_refusal': True})
    return {'python': platform.python_version(), 'sqlite': sqlite3.sqlite_version,
        'scientific_rows': observation_count, 'row_cap_bytes': 4096, 'measurements': measurements}


if __name__ == '__main__':
    print(json.dumps(probe(), indent=2, sort_keys=True))
