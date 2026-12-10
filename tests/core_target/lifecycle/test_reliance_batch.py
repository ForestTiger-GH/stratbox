"""Canonical reliance batches and atomic publication at a confirmed cut."""
from concurrent.futures import ThreadPoolExecutor
from dataclasses import replace
from datetime import timezone
from threading import Event

import pytest

from stratbox.core.storage.evidence.store import StateEvidenceStore
from stratbox.shared.data.qualifications import QualificationRequirement, RuleRef, ScopeRef
from stratbox.shared.data.state_evidence import MAX_RELIANCE_OBLIGATIONS
from stratbox.shared.errors import StratboxRuntimeError, StratboxValueError
from tests.core_target.lifecycle.test_canonical_lifecycle import SCOPE, accept, change


@pytest.mark.parametrize('durable', (False, True), ids=('memory', 'file'))
def test_reliance_batch_returns_one_cut_before_concurrent_invalidation(tmp_path, durable, monkeypatch):
    with (StateEvidenceStore.open(tmp_path / 'journal') if durable else StateEvidenceStore.memory()) as journal:
        first = accept(journal, 'first')
        second = accept(journal, 'second')
        evidence = accept(journal, 'revocation', receipt=True, outcome='fail')
        requirement = QualificationRequirement('valid_observations', SCOPE)
        obligations = ((first, requirement, ()), (second, requirement, ()))
        expected_cut = journal.evidence.knowledge_cut()
        entered = Event()
        resume = Event()
        tried_lock = Event()
        requests = []
        cuts = []
        backend = journal._backend
        read = backend.currentness
        get_cut = backend.knowledge_cut

        def delayed_currentness(request):
            requests.append(request)
            if len(requests) == 1:
                entered.set()
                assert resume.wait(5)
            return read(request)

        def read_cut():
            cut = get_cut()
            cuts.append(cut)
            return cut

        def invalidate():
            acquired = backend._lock.acquire(blocking=False)
            if acquired:
                backend._lock.release()
            tried_lock.set()
            assert not acquired
            return change(journal, evidence, kind='qualification_invalidated', new=None)

        monkeypatch.setattr(backend, 'currentness', delayed_currentness)
        monkeypatch.setattr(backend, 'knowledge_cut', read_cut)
        with ThreadPoolExecutor(max_workers=2) as executor:
            batch = executor.submit(journal.evidence.verify_qualification_reliance, obligations)
            try:
                assert entered.wait(5)
                observation = executor.submit(invalidate)
                assert tried_lock.wait(5)
            finally:
                resume.set()
            cut = batch.result(timeout=5)
            invalidated = observation.result(timeout=5)

        assert cut == expected_cut
        assert cuts == [cut]
        assert invalidated.sequence == cut.sequence + 1
        assert [request.accepted_use for request in requests] == [first, second]
        assert all(request.knowledge_cut is cut for request in requests)
        assert requests[0].evaluated_at == requests[1].evaluated_at
        assert requests[0].evaluated_at.tzinfo is timezone.utc
        with pytest.raises(StratboxValueError, match='qualification.authority_required'):
            journal.evidence.verify_qualification_reliance(obligations)
        assert len(requests) == 3
        assert requests[-1].knowledge_cut.sequence == invalidated.sequence


def test_reliance_batch_preserves_exact_requirements_and_debits_shared_budget(monkeypatch):
    with StateEvidenceStore.memory() as journal:
        broader = ScopeRef('series', SCOPE.key, ('a', 'b'))
        narrower = ScopeRef('series', SCOPE.key, ('a',))
        reference = accept(journal, 'qualified', scope=broader)
        required = QualificationRequirement('valid_observations', broader)
        requirements = (
            required,
            replace(required, scope=narrower),
            replace(required, rule=RuleRef('fixture.valid', 'v1')),
            replace(required, allowed_outcomes=('pass', 'conditional')),
            replace(required, allowed_outcomes=('pass', 'conditional'), permitted_assumptions=('one',)),
            replace(required, allowed_outcomes=('pass', 'conditional'), permitted_assumptions=('two',)),
        )
        obligations = tuple((reference, item, item.permitted_assumptions) for item in requirements)
        requests = []
        results = []
        read = journal._backend.currentness

        def capture(request):
            requests.append(request)
            results.append(read(request))
            return results[-1]

        monkeypatch.setattr(journal._backend, 'currentness', capture)
        cut = journal.evidence.verify_qualification_reliance(
            (obligations[0], obligations[0], *obligations[1:], obligations[0]),
            max_scan=1_000_000,
        )
        assert cut == journal.evidence.knowledge_cut()
        assert [request.required_qualifications for request in requests] == [(item,) for item in requirements]
        assert [request.scope for request in requests] == [item.scope for item in requirements]
        assert [request.permitted_assumptions for request in requests] == [
            item.permitted_assumptions for item in requirements
        ]
        assert [request.max_scan for request in requests] == [100_000] * len(requirements)
        assert [request.max_bytes for request in requests[1:]] == [
            request.max_bytes - result.bytes_used for request, result in zip(requests[:-1], results[:-1])
        ]

        first_read = results[0]
        for bounds in ({'max_scan': first_read.scanned + 1}, {'max_bytes': first_read.bytes_used + 1}):
            requests.clear()
            results.clear()
            with pytest.raises(StratboxValueError, match='qualification.authority_required'):
                journal.evidence.verify_qualification_reliance(obligations[:2], **bounds)
            assert len(results) == 2 and results[0].complete and not results[1].complete
        requests.clear()
        with pytest.raises(StratboxValueError, match='qualification.authority_required'):
            journal.evidence.verify_qualification_reliance((obligations[0],) * (MAX_RELIANCE_OBLIGATIONS + 1))
        with pytest.raises(StratboxValueError, match='qualification.authority_required'):
            journal.evidence.verify_qualification_reliance((obligations[0], (reference, required, ('wrong',))))
        assert journal.evidence.verify_qualification_reliance(()) is None
        assert not requests


def test_acceptance_reliance_limit_applies_to_the_raw_group_before_deduplication():
    with StateEvidenceStore.memory() as journal:
        reference = accept(journal, 'qualified')
        requirement = QualificationRequirement('valid_observations', SCOPE)
        obligation = (reference, requirement, ())
        before = journal.evidence.knowledge_cut()
        records = (
            dict(output_name='left', required_input_qualifications=(obligation,) * MAX_RELIANCE_OBLIGATIONS),
            dict(output_name='right', required_input_qualifications=(obligation,)),
        )
        with pytest.raises(StratboxValueError, match='qualification.authority_required'):
            journal.acceptance.commit_acceptance(commit_id='too-many', records=records, run_id='run')
        assert journal.acceptance.resolve_commit('too-many') is None
        assert journal.evidence.knowledge_cut() == before


def test_reliance_batch_preserves_unconfirmed_owner_and_missing_occurrence_errors(monkeypatch):
    with StateEvidenceStore.memory() as journal:
        reference = accept(journal, 'qualified')
        requirement = QualificationRequirement('valid_observations', SCOPE)
        missing = replace(reference, accepted_value_id='missing')
        with pytest.raises(StratboxValueError, match='evidence.accepted_use_missing'):
            journal.evidence.verify_qualification_reliance(((missing, requirement, ()),))
        monkeypatch.setattr(journal._backend, '_reopen_required', True)
        with pytest.raises(StratboxRuntimeError, match='journal.writer_state_stale_reopen_required'):
            journal.evidence.verify_qualification_reliance(((reference, requirement, ()),))


def test_revoked_reliance_refuses_new_atomic_group_but_resolves_exact_replay_after_restart(tmp_path):
    directory = tmp_path / 'journal'
    with StateEvidenceStore.open(directory) as journal:
        reference = accept(journal, 'qualified')
        requirement = QualificationRequirement('valid_observations', SCOPE)
        obligations = ((reference, requirement, ()),)
        records = (
            dict(accepted_value_id='left', value_identity='left', output_name='left',
                 required_input_qualifications=obligations),
            dict(accepted_value_id='right', value_identity='right', output_name='right',
                 required_input_qualifications=obligations),
        )
        fact = journal.acceptance.commit_acceptance(commit_id='original', records=records, run_id='run')
        evidence = accept(journal, 'revocation', receipt=True, outcome='fail')
        change(journal, evidence, kind='qualification_invalidated', new=None)

    with StateEvidenceStore.open(directory) as journal:
        before = journal.usage()
        facts = journal.journal.read_page().facts
        assert journal.acceptance.commit_acceptance(commit_id='original', records=records, run_id='run') == fact
        with pytest.raises(StratboxValueError, match='evidence.commit_conflict'):
            journal.acceptance.commit_acceptance(commit_id='original', records=records, run_id='other')
        blocked = tuple(dict(record, accepted_value_id='new-' + record['accepted_value_id']) for record in records)
        with pytest.raises(StratboxValueError, match='qualification.authority_required'):
            journal.acceptance.commit_acceptance(commit_id='new', records=blocked, run_id='run')
        assert journal.acceptance.resolve_commit('new') is None
        assert tuple(record['output_name'] for record in journal.evidence.acceptance_records(fact)) == ('left', 'right')
        assert journal.journal.read_page().facts == facts
        after = journal.usage()
        for key in ('records', 'bytes', 'accepted_uses', 'acceptance_groups', 'objects', 'object_bytes'):
            assert after[key] == before[key]
