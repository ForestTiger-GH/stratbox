"""Contiguous evidence survives bounded retention, interruption and slow readers."""
from dataclasses import replace
from pathlib import Path
import json

import pytest

from stratbox.shared.data.journal import JournalPage
from stratbox.core.storage.evidence.store import StateEvidenceStore
from stratbox.shared.data.codecs.identity import fingerprint


def append(journal, count, *, start=0):
    return tuple(journal.journal.append(kind='test.fact', run_id='A' if index % 2 else 'B',
        data={'value': index, 'statuses': {index: 'succeeded'}}) for index in range(start, start + count))


@pytest.mark.parametrize('capacity', [True, False, 0, -1, 1.5])
def test_memory_capacity_is_a_positive_integer(capacity):
    with pytest.raises(ValueError, match='journal.invalid_capacity'):
        StateEvidenceStore.memory(capacity)


def test_memory_backpressure_requires_every_registered_consumer_and_keeps_sequence():
    journal = StateEvidenceStore.memory(capacity=3)
    journal.journal.register_consumer('fast'); journal.journal.register_consumer('slow')
    append(journal, 3)
    with pytest.raises(RuntimeError, match='capacity_exhausted'):
        append(journal, 1)
    page = journal.journal.read_page()
    journal.journal.acknowledge('fast', page)
    with pytest.raises(ValueError, match='consumer_lagging'):
        journal.journal.prune(3)
    with pytest.raises(ValueError, match='consumer_lagging'):
        journal.journal.unregister_consumer('slow')
    journal.journal.acknowledge('slow', page)
    journal.journal.prune(3)
    assert journal.journal.append(kind='continued', run_id='A').sequence == 4
    assert journal.journal.checkpoint().tail == 4
    with pytest.raises(ValueError, match='cursor_expired'):
        journal.journal.read_page(after=0)
    assert [fact.sequence for fact in journal.journal.read(after=3)] == [4]


def test_prefix_is_never_removed_without_a_consumer_checkpoint():
    journal = StateEvidenceStore.memory()
    append(journal, 1)
    with pytest.raises(ValueError, match='consumer_checkpoint_required'):
        journal.journal.prune(1)
    assert journal.journal.read()[0].sequence == 1


def test_filtered_pages_certify_scanned_positions_even_without_selected_events():
    journal = StateEvidenceStore.memory()
    append(journal, 6)
    page = journal.journal.read_page(run_id='A', limit=1, scan_limit=1)
    assert page.scanned_through == 1 and page.facts == () and page.has_more
    next_page = journal.journal.read_page(after=1, run_id='A', limit=1, scan_limit=4)
    assert next_page.scanned_through == 2 and [fact.sequence for fact in next_page.facts] == [2]
    assert next_page.filters == {'run_id': 'A'}
    with pytest.raises(ValueError, match='page_coverage_gap'):
        replace(page, filters={})
    with pytest.raises(ValueError, match='page_filter_conflict'):
        replace(next_page, filters={'run_id': 'B'})
    with pytest.raises(ValueError, match='page_filter_invalid'):
        replace(next_page, filters={'unknown': 'A'})


def test_consumer_rejects_gaps_other_streams_and_changed_fact_content():
    journal = StateEvidenceStore.memory()
    journal.journal.register_consumer('reader')
    append(journal, 3)
    with pytest.raises(ValueError, match='consumer_coverage_gap'):
        journal.journal.acknowledge('reader', journal.journal.read_page(after=1))
    other = StateEvidenceStore.memory(); append(other, 1)
    with pytest.raises(ValueError, match='stream_identity_conflict'):
        journal.journal.acknowledge('reader', other.journal.read_page())
    page = journal.journal.read_page(limit=2)
    forged = replace(page, facts=(replace(page.facts[0], data={'forged': True}), page.facts[1]))
    with pytest.raises(ValueError, match='consumer_page_conflict'):
        journal.journal.acknowledge('reader', forged)
    assert journal.journal.checkpoint().consumers['reader'] == 0
    assert journal.journal.acknowledge('reader', page) == 2
    assert journal.journal.acknowledge('reader', page) == 2


def test_journal_detaches_and_deeply_freezes_nested_metadata_and_integer_keys(tmp_path):
    original = {'nested': {'rows': [1, {'number': 2}]}, 'statuses': {0: 'succeeded'}}
    for journal in (StateEvidenceStore.memory(), StateEvidenceStore.open(tmp_path)):
        fact = journal.journal.append(kind='map.completed', run_id='run', data=original)
        before = fingerprint(fact)
        original['nested']['rows'][1]['number'] = 100
        with pytest.raises(TypeError):
            journal.evidence.resolve_fact(fact).data['nested']['rows'][1]['number'] = 200
        with pytest.raises(TypeError):
            journal.evidence.resolve_fact(journal.journal.read()[0]).data['statuses'][0] = 'failed'
        assert fingerprint(journal.journal.read()[0]) == before
        original['nested']['rows'][1]['number'] = 2
        if journal.directory is not None:
            journal.close()
            reader = StateEvidenceStore.open(tmp_path)
            assert fingerprint(reader.journal.read()[0]) == before
            reader.close()


def test_cold_archive_is_readable_to_lagging_consumers_after_restart(tmp_path):
    with StateEvidenceStore.open(tmp_path) as journal:
        journal.journal.register_consumer('fast'); journal.journal.register_consumer('slow')
        append(journal, 5)
        journal.journal.acknowledge('fast', journal.journal.read_page())
        checkpoint = journal.journal.archive(4, max_records=2)
        assert checkpoint.archived_through == 2
        assert journal.journal.archive(4).archived_through == 4
        assert [fact.sequence for fact in journal.journal.read()] == [1, 2, 3, 4, 5]
        with pytest.raises(ValueError, match='consumer_lagging'):
            journal.journal.prune(4)
    with StateEvidenceStore.open(tmp_path) as reopened:
        assert reopened.journal.checkpoint().consumers == {'fast': 5, 'slow': 0}
        reopened.journal.acknowledge('slow', reopened.journal.read_page())
        assert reopened.journal.prune(4).retained_after == 4
        assert reopened.journal.append(kind='continued', run_id='A').sequence == 6
    with StateEvidenceStore.open(tmp_path) as reopened:
        assert [fact.sequence for fact in reopened.journal.read(after=4)] == [5, 6]
        with pytest.raises(ValueError, match='cursor_expired'):
            reopened.journal.read_page()


def test_cold_coverage_gap_is_not_reported_as_an_empty_page(tmp_path):
    import sqlite3
    with StateEvidenceStore.open(tmp_path) as journal:
        journal.journal.register_consumer('slow')
        append(journal, 2)
        journal.journal.archive(2)
    with sqlite3.connect(tmp_path / 'ledger.sqlite') as database:
        database.execute('DELETE FROM facts WHERE sequence=1')
    with pytest.raises(ValueError, match='coverage_gap'):
        StateEvidenceStore.open(tmp_path)


def test_only_one_writer_owns_the_stream_and_stale_observer_can_refresh(tmp_path):
    writer = StateEvidenceStore.open(tmp_path)
    reader = StateEvidenceStore.open(tmp_path)
    append(writer, 1)
    assert len(reader.journal.read()) == 1
    assert reader.journal.refresh().tail == 1
    assert len(reader.journal.read()) == 1
    with pytest.raises(RuntimeError, match='writer_already_owned'):
        append(reader, 1)
    append(writer, 1, start=1)
    writer.close()
    with pytest.raises(RuntimeError, match='writer_state_stale_reopen_required'):
        append(reader, 1)
    reader.journal.refresh()
    assert reader.journal.append(kind='next', run_id='A').sequence == 3
    reader.close()


def test_archive_rename_before_checkpoint_is_recovered_without_losing_facts(tmp_path, monkeypatch):
    journal = StateEvidenceStore.open(tmp_path)
    append(journal, 4)
    save = journal._backend._save_checkpoint
    monkeypatch.setattr(journal._backend, '_save_checkpoint', lambda: (_ for _ in ()).throw(OSError('interrupted checkpoint')))
    with pytest.raises(OSError, match='interrupted checkpoint'):
        journal.journal.archive(2)
    monkeypatch.setattr(journal._backend, '_save_checkpoint', save)
    journal.close()
    with StateEvidenceStore.open(tmp_path) as reopened:
        assert [fact.sequence for fact in reopened.journal.read()] == [1, 2, 3, 4]
        assert reopened.journal.archive(4).archived_through == 4


def test_pruning_commits_the_floor_and_deletes_only_a_bounded_prefix(tmp_path):
    with StateEvidenceStore.open(tmp_path) as journal:
        journal.journal.register_consumer('reader')
        append(journal, 3)
        journal.journal.acknowledge('reader', journal.journal.read_page())
        assert journal.journal.prune(3, max_records=1).retained_after == 1
        assert [fact.sequence for fact in journal.journal.read(after=1)] == [2, 3]
    with StateEvidenceStore.open(tmp_path) as reopened:
        assert reopened.journal.prune(3).retained_after == 3
        assert reopened.journal.append(kind='next', run_id='A').sequence == 4


def test_failed_floor_transaction_never_authorizes_physical_deletion(tmp_path, monkeypatch):
    from contextlib import contextmanager
    with StateEvidenceStore.open(tmp_path) as journal:
        journal.journal.register_consumer('reader'); append(journal, 1)
        journal.journal.acknowledge('reader', journal.journal.read_page())
        transaction = journal._backend.ledger.transaction
        @contextmanager
        def interrupted():
            with transaction() as database:
                yield database
                raise OSError('checkpoint failed')
        monkeypatch.setattr(journal._backend.ledger, 'transaction', interrupted)
        with pytest.raises(OSError): journal.journal.prune(1)
        assert journal.journal.checkpoint().retained_after == 0
        assert [fact.sequence for fact in journal.journal.read()] == [1]


@pytest.mark.parametrize('kwargs', [{'limit': True}, {'limit': 10001}, {'scan_limit': 0}, {'scan_limit': 100001}, {'after': True}])
def test_pages_reject_invalid_or_unbounded_limits(kwargs):
    with pytest.raises(ValueError):
        StateEvidenceStore.memory().journal.read_page(**kwargs)


def test_memory_byte_quota_is_charged_before_append_and_reclaimed_after_safe_prune():
    journal = StateEvidenceStore.memory(capacity=100, max_record_bytes=1000, max_bytes=700)
    journal.journal.register_consumer('reader')
    first = journal.journal.append(kind='bounded', run_id='run', data={'value': 'x' * 200})
    with pytest.raises(RuntimeError, match='byte_capacity_exhausted'):
        journal.journal.append(kind='bounded', run_id='run', data={'value': 'x' * 200})
    assert journal.journal.checkpoint().tail == 1
    journal.journal.acknowledge('reader', journal.journal.read_page())
    journal.journal.prune(1)
    assert journal._backend._bytes == 0
    assert journal.journal.append(kind='bounded', run_id='run', data={'value': 'x' * 200}).sequence == 2
    journal.journal.acknowledge('reader', journal.journal.read_page(after=1))
    journal.journal.prune(2)
    large = journal.journal.append(kind='large', run_id='run', data={'value': 'x' * 10000})
    assert len(journal.evidence.resolve_fact(large).data['value']) == 10000
    assert journal.journal.checkpoint().tail == 3


@pytest.mark.parametrize('durable', [False, True])
def test_tuple_read_never_hides_an_unfinished_filtered_scan(tmp_path, durable):
    journal = StateEvidenceStore.open(tmp_path) if durable else StateEvidenceStore.memory()
    try:
        append(journal, 6)
        with pytest.raises(ValueError, match='journal.scan_limit'):
            journal.journal.read(run_id='absent', limit=1, scan_limit=3)
        with pytest.raises(ValueError, match='journal.scan_limit'):
            journal.journal.read(run_id='A', limit=2, scan_limit=3)
        page = journal.journal.read_page(run_id='A', limit=2, scan_limit=3)
        assert [fact.sequence for fact in page.facts] == [2]
        assert page.scanned_through == 3 and page.has_more
        assert [fact.sequence for fact in journal.journal.read(run_id='A', limit=1, scan_limit=3)] == [2]
        assert journal.journal.read(after=3, run_id='absent', limit=1, scan_limit=3) == ()
    finally:
        if durable: journal.close()
