"""Processing decisions use one confirmed canonical and projection sequence."""
from datetime import datetime, timezone

import pytest

from stratbox.core.processing.evidence import resolve_processing_evidence
from stratbox.sdk import LocalProfile
from stratbox.shared.data.datasets.models import SourceDataset
from stratbox.shared.data.processing import ProcessingGoal, ProcessingPolicy, ProcessingRequirement, SourceStateKey


KEY = SourceStateKey('test.processing', '2026-01')


def _validate(box, amount):
    dataset = SourceDataset(KEY.source_id, ({'value': amount},), issue_id=KEY.issue_id)
    with box.invoke('command.observations.validate', inputs={'dataset': dataset}) as result:
        assert result.outcome == 'succeeded', result.diagnostics
        return result.accepted_use('dataset')


def _settled_state(box):
    box.state.advance()
    return box.state.read((KEY,), view='history')


def _goal(state, ref):
    basis = next(output.basis_identity for output in state.results if output.accepted_use_ref == ref)
    return ProcessingGoal(KEY, (ProcessingRequirement('observations', basis, persistent=False,
        allow_partial=True, currentness='not_required'),))


def test_pinned_projection_replays_only_to_the_canonical_cut(tmp_path, monkeypatch):
    with LocalProfile(tmp_path / 'profile', artifact_root=tmp_path / 'files') as profile:
        box = profile.box
        first = _validate(box, 1)
        input_state = _settled_state(box)
        owner = box.session.resolve_provider('lifecycle')
        cut = owner.knowledge_cut()
        second = _validate(box, 2)
        monkeypatch.setattr(owner, 'knowledge_cut', lambda: cut)

        page, policy = resolve_processing_evidence(owner, _goal(input_state, first), input_state,
            ProcessingPolicy(), evaluation_time=datetime.now(timezone.utc))
        assert page.complete and page.checkpoint.applied_through == cut.sequence
        assert page.checkpoint.observed_tail <= profile.journal.checkpoint().tail
        assert {output.accepted_use_ref for output in page.results} == {first}
        assert policy.knowledge_cut == cut
        with pytest.raises(ValueError, match='accepted_use_missing'):
            box.session.evidence.accepted_record(second, cut=cut)
        with pytest.raises(ValueError, match='accepted_use_missing'):
            box.session.evidence.qualifications(second, cut=cut)

        _settled_state(box)
        page, policy = resolve_processing_evidence(owner, _goal(input_state, first), input_state,
            ProcessingPolicy(), evaluation_time=datetime.now(timezone.utc))
        assert not page.complete and not page.results and policy.knowledge_cut == cut


def test_retirement_between_projection_checkpoint_and_read_refuses_mixed_state(tmp_path, monkeypatch):
    with LocalProfile(tmp_path / 'profile', artifact_root=tmp_path / 'files') as profile:
        box = profile.box
        first = _validate(box, 1)
        input_state = _settled_state(box)
        owner = box.session.resolve_provider('lifecycle')
        state = profile.providers['source_state']
        query = state.query

        def retire_then_query(*args, **kwargs):
            monkeypatch.setattr(state, 'query', query)
            box.session.store.retire_accepted((first,))
            box.state.advance()
            return query(*args, **kwargs)

        monkeypatch.setattr(state, 'query', retire_then_query)
        page, policy = resolve_processing_evidence(owner, _goal(input_state, first), input_state,
            ProcessingPolicy(), evaluation_time=datetime.now(timezone.utc))
        assert not page.complete and not page.results
        assert owner.knowledge_cut().generation > policy.knowledge_cut.generation


def test_projection_budget_yields_an_incomplete_decision(tmp_path):
    with LocalProfile(tmp_path / 'profile', artifact_root=tmp_path / 'files') as profile:
        box = profile.box
        first = _validate(box, 1)
        state = _settled_state(box)
        with box.assess_processing(_goal(state, first), state=state,
                evaluation_time=datetime.now(timezone.utc), max_bytes=1) as result:
            assert result.outcome == 'succeeded', result.diagnostics
            assessment = result.output('assessment')
            decision, = assessment.decisions
            assert decision.status == 'incomplete'
            assert decision.accepted_use is None
            assert assessment.checkpoint.stream_id == first.stream_id
