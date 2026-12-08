"""Canonical acceptance resolves only the candidate actually submitted."""
from datetime import datetime, timezone

import pytest

from stratbox.core.storage.evidence.store import StateEvidenceStore
from stratbox.core.storage.evidence.acceptance import commit_acceptance
from stratbox.shared.data.journal import JournalFact
from stratbox.shared.errors import StratboxValueError
from stratbox.shared.errors.failures import ExecutionFailure


class Store:
    def __init__(self, *, written=None, resolved=None, write_error=None, read_error=None):
        self.written = written
        self.resolved = resolved
        self.write_error = write_error
        self.read_error = read_error
        self.calls = []

    def commit_acceptance(self, **candidate):
        self.calls.append(('commit', candidate))
        if self.write_error is not None:
            raise self.write_error
        return self.written

    def resolve_commit(self, commit_id, **expected):
        self.calls.append(('resolve', {'commit_id': commit_id, **expected}))
        if self.read_error is not None:
            raise self.read_error
        return self.resolved


@pytest.fixture
def candidate():
    return dict(commit_id='candidate', run_id='run', scope_id='operation', command_id='command.fixture',
        kind='output.reported', physical_work_id='work', attempt_id='work:1', reservation_id='lease',
        data={'outcome': 'partial', 'catalog_identity': 'catalog', 'diagnostic_refs': ('diagnostic',)},
        records=({'output_name': 'second', 'reported': True}, {'output_name': 'first', 'reported': True}))


def _fact():
    return JournalFact(sequence=7, kind='output.reported', run_id='run', scope_id='operation',
        command_id='command.fixture', output_name=None, physical_work_id='work', attempt_id='work:1',
        data={'commit_id': 'candidate', 'member_count': 2},
        occurred_at=datetime(2026, 12, 7, tzinfo=timezone.utc), stream_id='stream')


def _assert_exact_resolution(store, candidate):
    expected = {key: value for key, value in candidate.items() if key != 'reservation_id'}
    assert store.calls == [('commit', candidate), ('resolve', expected)]
    written = store.calls[0][1]
    verified = store.calls[1][1]
    assert written['records'] is verified['records'] is candidate['records']
    assert written['data'] is verified['data'] is candidate['data']


def test_commit_returns_exact_stored_fact_without_resolution(candidate):
    fact = _fact()
    store = Store(written=fact)
    assert commit_acceptance(store, **candidate) is fact
    assert store.calls == [('commit', candidate)]


def test_lost_commit_response_resolves_same_candidate_once(candidate):
    fact = _fact()
    store = Store(resolved=fact, write_error=OSError('response lost'))
    assert commit_acceptance(store, **candidate) is fact
    _assert_exact_resolution(store, candidate)


def test_confirmed_absence_reraises_original_write_error(candidate):
    refused = OSError('write refused')
    store = Store(write_error=refused)
    with pytest.raises(OSError) as failure:
        commit_acceptance(store, **candidate)
    assert failure.value is refused
    _assert_exact_resolution(store, candidate)


@pytest.mark.parametrize('code', ('evidence.commit_conflict', 'acceptance.commit_conflict'))
def test_typed_write_conflict_is_final_without_resolution(candidate, code):
    conflict = StratboxValueError(code)
    store = Store(write_error=conflict)
    with pytest.raises(ExecutionFailure, match='acceptance.commit_conflict') as failure:
        commit_acceptance(store, **candidate)
    assert failure.value.__cause__ is conflict
    assert store.calls == [('commit', candidate)]


@pytest.mark.parametrize('code', ('evidence.commit_conflict', 'acceptance.commit_conflict'))
def test_resolution_conflict_preserves_both_causes(candidate, code):
    conflict = StratboxValueError(code)
    refused = OSError('write response lost')
    store = Store(write_error=refused, read_error=conflict)
    with pytest.raises(ExecutionFailure, match='acceptance.commit_conflict') as failure:
        commit_acceptance(store, **candidate)
    assert failure.value.__cause__ is conflict
    assert conflict.__context__ is refused
    _assert_exact_resolution(store, candidate)


def test_unavailable_resolution_reports_unknown_with_both_causes(candidate):
    refused = OSError('write response lost')
    unavailable = OSError('integrity of the readable cut cannot be confirmed')
    store = Store(write_error=refused, read_error=unavailable)
    with pytest.raises(ExecutionFailure, match='acceptance.commit_unknown') as failure:
        commit_acceptance(store, **candidate)
    assert failure.value.outcome == 'unknown'
    assert failure.value.__cause__ is unavailable
    assert unavailable.__context__ is refused
    _assert_exact_resolution(store, candidate)


def test_base_exception_propagates_without_resolution(candidate):
    interrupted = BaseException('interrupted execution')
    store = Store(write_error=interrupted)
    with pytest.raises(BaseException) as failure:
        commit_acceptance(store, **candidate)
    assert failure.value is interrupted
    assert store.calls == [('commit', candidate)]


@pytest.mark.parametrize('field', ('records', 'scope_id', 'data'))
def test_same_id_requires_same_member_order_and_context(candidate, field):
    candidate = {key: value for key, value in candidate.items() if key != 'reservation_id'}
    conflicting = {
        'records': tuple(reversed(candidate['records'])),
        'scope_id': 'different.scope',
        'data': {**candidate['data'], 'catalog_identity': 'different.catalog'},
    }
    with StateEvidenceStore.memory() as journal:
        fact = commit_acceptance(journal.acceptance, **candidate)
        assert commit_acceptance(journal.acceptance, **candidate) == fact
        with pytest.raises(ExecutionFailure, match='acceptance.commit_conflict'):
            commit_acceptance(journal.acceptance, **{**candidate, field: conflicting[field]})
        assert journal.journal.read_page().facts == (fact,)
        assert tuple(record['output_name'] for record in journal.evidence.acceptance_records(fact)) == ('second', 'first')
        assert journal.usage()['acceptance_groups'] == 1
