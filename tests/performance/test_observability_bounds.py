"""Journal retention and pages remain bounded as execution history grows."""
import pytest
from stratbox.core.storage.evidence.store import StateEvidenceStore


def test_memory_journal_backpressure_preserves_retained_truth():
    journal=StateEvidenceStore.memory(capacity=3)
    for index in range(3):journal.journal.append(kind='diagnostic',run_id=str(index))
    with pytest.raises(RuntimeError,match='capacity_exhausted'):
        journal.journal.append(kind='diagnostic',run_id='overflow')
    assert [fact.sequence for fact in journal.journal.read(limit=3)]==[1,2,3]


def test_indexed_pages_have_exact_cursor_without_allocating_history(tmp_path):
    journal=StateEvidenceStore.open(tmp_path)
    for index in range(51):journal.journal.append(kind='diagnostic',run_id=str(index))
    assert journal._backend._db.execute('SELECT COUNT(*) FROM facts').fetchone()[0]==51
    assert [fact.sequence for fact in journal.journal.read(after=37,limit=3)]==[38,39,40]
    assert [fact.sequence for fact in journal.journal.read(after=49,limit=3)]==[50,51]


def test_missing_row_is_not_silently_treated_as_complete_history(tmp_path):
    journal=StateEvidenceStore.open(tmp_path)
    for index in range(5):journal.journal.append(kind='diagnostic',run_id=str(index))
    journal._backend._db.execute('DELETE FROM facts WHERE sequence=3')
    with pytest.raises(ValueError,match='coverage_gap'):
        journal.journal.read(limit=100)


def test_invalid_or_unbounded_page_request_is_rejected(tmp_path):
    journal=StateEvidenceStore.open(tmp_path)
    for limit in (0,-1,10001):
        with pytest.raises(ValueError,match='invalid_page'):journal.journal.read(limit=limit)


def test_filtered_history_has_a_real_scan_budget(tmp_path):
    journal=StateEvidenceStore.open(tmp_path)
    for index in range(7):journal.journal.append(kind='diagnostic',run_id='present')
    with pytest.raises(ValueError,match='scan_limit'):
        journal.journal.read(run_id='absent',limit=1,scan_limit=3)


def test_huge_corrupt_sequence_is_rejected_before_history_expansion(tmp_path):
    import sqlite3
    with StateEvidenceStore.open(tmp_path) as journal:
        journal.journal.append(kind='diagnostic',run_id='one')
    with sqlite3.connect(tmp_path/'ledger.sqlite') as database:
        database.execute('UPDATE facts SET sequence=?',(2**53-1,))
    with pytest.raises(ValueError,match='coverage_gap'):
        StateEvidenceStore.open(tmp_path)
