"""One physical stream with distinct evidence and history capabilities."""
import pytest

from stratbox.core.observability.facts import FactPublisher
from stratbox.core.observability.journal.envelope import FactContext
from stratbox.core.storage.evidence.store import StateEvidenceStore


def test_publisher_requires_only_an_append_sink():
    events = []

    def append(**envelope):
        events.append(envelope)
        return envelope

    publisher = FactPublisher(append=append)
    fact = publisher.append(FactContext('fixture'), 'command.finished', outcome='succeeded')
    publisher.observe_committed(object())

    assert events == [fact]
    assert fact['kind'] == 'command.finished'
    assert fact['data'] == {'outcome': 'succeeded'}
    assert publisher.statistics['published'] == 2


@pytest.mark.parametrize('persistent', (False, True))
def test_one_history_includes_exactly_one_fact_per_accepted_group(tmp_path, persistent):
    owner = StateEvidenceStore.open(tmp_path / 'journal') if persistent else StateEvidenceStore.memory()
    with owner:
        history, evidence, acceptance = owner.journal, owner.evidence, owner.acceptance
        assert owner.journal is history and owner.evidence is evidence and owner.acceptance is acceptance
        assert not any(hasattr(history, name) for name in (
            'resolve_fact', 'accepted_record', 'commit_acceptance', 'reserve_work',
            'record_source_observation', 'ledger', '_db', 'objects'))
        assert not any(hasattr(evidence, name) for name in (
            'append', 'prune', 'commit_acceptance', 'ledger', '_db', 'objects'))

        first = history.append(kind='fixture.started', run_id='fixture')
        candidate = dict(commit_id='fixture-group', run_id='fixture', records=tuple(
            {'accepted_value_id': name, 'value_identity': f'{name}-value',
             'producer_action_id': 'command.fixture', 'producer_authority': 'none',
             'output_name': name}
            for name in ('left', 'right')))
        committed = acceptance.commit_acceptance(**candidate)
        assert acceptance.commit_acceptance(**candidate) == committed
        last = history.append(kind='fixture.finished', run_id='fixture')
        assert history.read() == (first, committed, last)
        assert (first.sequence, committed.sequence, last.sequence) == (1, 2, 3)
        assert {event.stream_id for event in (first, committed, last)} == {history.stream_id}
        assert [row['accepted_value_id'] for row in evidence.acceptance_records(committed)] == ['left', 'right']
        assert owner.validate_integrity()


def test_source_observations_enter_through_the_subject_owner():
    with StateEvidenceStore.memory() as owner:
        candidate = dict(run_id='fixture', data={'source_id': 'source', 'evidence_identity': 'proof'})
        with pytest.raises(ValueError, match='evidence.reserved_event'):
            owner.journal.append(kind='source.observed', **candidate)
        fact = owner.record_source_observation(**candidate)
        assert fact.kind == 'source.observed' and fact.sequence == 1
        assert owner.journal.read() == (fact,)
        assert owner.evidence.resolve_fact(fact).data['source_id'] == 'source'
