"""Exact dependency pages bound candidate work, including excluded future rows."""
import pytest

from stratbox.core.storage.evidence.store import StateEvidenceStore
from stratbox.core.storage.evidence.objects import encode
from stratbox.shared.data.state_evidence import AcceptedUseRef


def commit(journal, prefix, count=1, *, dependencies=()):
    references = tuple(AcceptedUseRef(journal.journal.stream_id, prefix + str(index), 'value:' + prefix + str(index))
        for index in range(count))
    journal.acceptance.commit_acceptance(commit_id=prefix, run_id='run', records=tuple({
        'accepted_value_id': reference.accepted_value_id, 'value_identity': reference.value_identity,
        'output_name': 'value', 'producer_action_id': 'fixture.edges', 'producer_authority': 'none',
        'dependency_uses': dependencies,
    } for reference in references))
    return references


def forbid_proof_reads(journal, monkeypatch):
    def forbidden(*args, **kwargs):
        raise AssertionError('Dependency pages must not hydrate accepted payloads or proofs')
    monkeypatch.setattr(journal._backend, '_record_body', forbidden)
    monkeypatch.setattr(journal._backend.objects, 'get', forbidden)


def bounded_query(journal, *args, **kwargs):
    steps, statements = 0, []
    def progress():
        nonlocal steps
        steps += 1
        return int(steps > 2000)
    journal._backend._db.set_progress_handler(progress, 1)
    journal._backend._db.set_trace_callback(statements.append)
    try:
        result = journal.evidence.dependencies(*args, **kwargs)
    finally:
        journal._backend._db.set_progress_handler(None, 0)
        journal._backend._db.set_trace_callback(None)
    query = next(statement for statement in statements if statement.startswith('SELECT e.rowid'))
    explanation = tuple(row[3] for row in journal._backend._db.execute('EXPLAIN QUERY PLAN ' + query))
    assert all('TEMP B-TREE' not in detail for detail in explanation), explanation
    assert any('edges_reverse_page' in detail or 'edges_forward_page' in detail for detail in explanation)
    return result


@pytest.mark.parametrize('reverse', (False, True))
def test_dependency_page_uses_ordered_index_and_never_hydrates_high_fanout_proof(reverse, monkeypatch):
    with StateEvidenceStore.memory(max_accepted_uses=3000) as journal:
        if reverse:
            reference, = commit(journal, 'parent')
            expected = commit(journal, 'child', 2048, dependencies=(reference,))
        else:
            expected = commit(journal, 'parent', 2048)
            reference, = commit(journal, 'child', dependencies=expected)
        forbid_proof_reads(journal, monkeypatch)
        first = bounded_query(journal, reference, reverse=reverse, limit=1, scan_limit=1)
        assert first.scanned == len(first.edges) == 1 and first.cursor
        second = bounded_query(journal, reference, reverse=reverse, limit=1, scan_limit=1, cursor=first.cursor)
        assert second.scanned == len(second.edges) == 1 and second.cursor
        selected = tuple(edge.dependent if reverse else edge.dependency for edge in (*first.edges, *second.edges))
        assert selected == expected[:2]


def test_old_dependency_cursor_charges_newer_excluded_rows_to_its_scan_budget(monkeypatch):
    with StateEvidenceStore.memory(max_accepted_uses=3000) as journal:
        reference, = commit(journal, 'parent')
        original = commit(journal, 'old', 3, dependencies=(reference,))
        first = journal.evidence.dependencies(reference, reverse=True, limit=1, scan_limit=2)
        newer = commit(journal, 'new', 2048, dependencies=(reference,))
        forbid_proof_reads(journal, monkeypatch)
        second = bounded_query(journal, reference, reverse=True, limit=10, scan_limit=2, cursor=first.cursor)
        assert second.horizon == first.horizon
        assert second.scanned == len(second.edges) == 2 and second.cursor
        assert tuple(edge.dependent for edge in (*first.edges, *second.edges)) == original
        excluded = bounded_query(journal, reference, reverse=True, limit=10, scan_limit=2, cursor=second.cursor)
        assert excluded.horizon == first.horizon
        assert excluded.edges == () and excluded.scanned == 2 and excluded.cursor
        following = bounded_query(journal, reference, reverse=True, limit=10, scan_limit=2, cursor=excluded.cursor)
        assert following.edges == () and following.scanned == 2
        assert following.cursor and following.cursor != excluded.cursor
        final = journal.evidence.dependencies(reference, reverse=True, limit=10, scan_limit=2048, cursor=following.cursor)
        assert final.edges == () and final.scanned == len(newer) - 4 and final.cursor is None


def test_dependency_byte_limit_keeps_the_unreturned_edge_for_continuation():
    with StateEvidenceStore.memory() as journal:
        parents = commit(journal, 'parent', 3)
        reference, = commit(journal, 'child', dependencies=parents)
        edge = journal.evidence.dependencies(reference, limit=1).edges[0]
        first = journal.evidence.dependencies(reference, limit=3, max_bytes=len(encode(edge)))
        assert first.scanned == len(first.edges) == 1 and first.cursor
        with pytest.raises(ValueError, match='evidence.page_limit'):
            journal.evidence.dependencies(reference, cursor=first.cursor, max_bytes=1)
        rest = journal.evidence.dependencies(reference, cursor=first.cursor)
        assert tuple(item.dependency for item in (*first.edges, *rest.edges)) == parents
        assert rest.scanned == 2 and rest.cursor is None
