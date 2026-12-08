"""Compact notification selection has one finite preparation-wide read budget."""
from __future__ import annotations

from types import SimpleNamespace

import pytest

from stratbox.core.notifications import FileNotificationState, MemoryNotificationState
from stratbox.core.notifications import consumption
from stratbox.core.storage.evidence.store import StateEvidenceStore


@pytest.fixture(params=('memory', 'sqlite'))
def owners(request, tmp_path):
    owner = StateEvidenceStore.memory() if request.param == 'memory' else StateEvidenceStore.open(tmp_path / 'journal')
    state = MemoryNotificationState() if request.param == 'memory' else FileNotificationState(tmp_path / 'outbox')
    with owner:
        yield owner, state


def records(group, count, *, assessment=None):
    return tuple({'accepted_value_id': f'{group}:{index}', 'value_identity': 'same-body-identity',
        'output_name': f'output-{index}', 'output_role': 'data',
        'producer_authority': 'none', 'producer_action_id': 'command.fixture',
        'source_uses': (), 'assessment': assessment} for index in range(count))


def compact_reads_only(monkeypatch, source):
    observed = []
    original_get = source.objects.get

    def read(reference, **kwargs):
        assert not reference.kind.startswith(('proof.', 'value.')), reference.kind
        value = original_get(reference, **kwargs)
        observed.append((reference.kind, reference.size))
        return value

    def rich_read(*args, **kwargs):
        raise AssertionError('Notification selection must not expand an accepted record')

    monkeypatch.setattr(source.objects, 'get', read)
    monkeypatch.setattr(source, 'acceptance_records', rich_read)
    monkeypatch.setattr(source, '_record_body', rich_read)
    return observed


def test_notification_selection_reads_no_shared_proof_and_preserves_inherited_selectors(owners, monkeypatch):
    owner, state = owners
    journal, evidence = owner.journal, owner.evidence
    common_source = 'source:' + 's' * 700
    members = list(records('shared', 3, assessment={'observations': tuple(range(15000))}))
    members[1] = {**members[1], 'data_stage': 'encoded'}
    members[2] = {**members[2], 'source_id': 'record-specific-source'}
    fact = owner.acceptance.commit_acceptance(commit_id='shared-proof', run_id='run',
        records=tuple(members), data={'data_stage': 'physical', 'source_id': common_source})
    assert 'source_id' not in fact.data and fact.data['details_ref'].size > 700
    expected_members = tuple({key: value for key, value in record.items()
        if key in consumption.MEMBER_SUMMARY_FIELDS} for record in evidence.acceptance_records(fact))
    observed = compact_reads_only(monkeypatch, owner._backend)
    resolve = lambda event: consumption.member_views(evidence, event)

    selected = state.prepare(journal.read_page(),
        selector={'kind': 'acceptance.committed', 'data_stage': 'physical', 'source_id': common_source},
        resolve_members=resolve)
    assert len(selected) == 1
    member = selected[0]['payload']['member']
    assert member['accepted_value_id'] == 'shared:0'
    assert member['accepted_use_ref'].accepted_value_id == 'shared:0'
    assert member['record_ref'].kind == 'accepted.record'
    assert member['source_id'] == common_source and member['data_stage'] == 'physical'
    assert member == expected_members[0]
    assert not {'source_uses', 'assessment', 'proof_refs', 'value_payload_ref'} & member.keys()
    assert selected[0]['payload']['fact_sequence'] == fact.sequence
    expected = MemoryNotificationState().prepare((fact,),
        selector={'kind': 'acceptance.committed', 'data_stage': 'physical', 'source_id': common_source},
        resolve_members=lambda event: expected_members)
    assert selected == expected

    physical = state.prepare(journal.read_page(), subscription_id='physical',
        selector={'data_stage': 'physical'}, resolve_members=resolve)
    assert {item['payload']['member']['accepted_value_id'] for item in physical} == {'shared:0', 'shared:2'}
    assert len({item['id'] for item in physical}) == 2
    assert state.prepare(journal.read_page(),
        selector={'kind': 'acceptance.committed', 'data_stage': 'physical', 'source_id': common_source},
        resolve_members=resolve) == ()
    assert {kind for kind, _ in observed} <= {
        'fact.details', 'acceptance.manifest', 'acceptance.manifest.chunk', 'accepted.record'}


def test_notification_member_pages_preserve_every_exact_occurrence_and_cursor(owners, monkeypatch):
    owner, state = owners
    journal, evidence = owner.journal, owner.evidence
    owner.acceptance.commit_acceptance(commit_id='paged', run_id='run', records=records('paged', 130))
    observed = compact_reads_only(monkeypatch, owner._backend)
    original_page, pages = evidence.acceptance_page, []

    def page(fact, **kwargs):
        value = original_page(fact, **kwargs)
        pages.append((kwargs, value))
        return value

    evidence = SimpleNamespace(resolve_fact=evidence.resolve_fact, acceptance_page=page)
    prepared = state.prepare(journal.read_page(), selector={'output_role': 'data'},
        resolve_members=lambda event: consumption.member_views(evidence, event))
    assert len(prepared) == 130 and len({item['id'] for item in prepared}) == 130
    assert {item['payload']['member']['accepted_value_id'] for item in prepared} == {
        f'paged:{index}' for index in range(130)}
    assert [value['offset'] for _, value in pages] == [0, 128]
    assert [value['scanned'] for _, value in pages] == [128, 2]
    assert pages[0][0]['cursor'] is None and pages[1][0]['cursor'] == pages[0][1]['next_cursor']
    assert pages[-1][1]['has_more'] is False
    assert all(kwargs['limit'] <= 128 and kwargs['scan_limit'] <= 128
        and value['bytes_used'] <= kwargs['max_bytes'] <= 1024**2 for kwargs, value in pages)
    assert sum(kind == 'accepted.record' for kind, _ in observed) == 130


@pytest.mark.parametrize('dimension', ('bytes', 'members'))
def test_notification_budget_is_shared_across_groups_and_refusal_is_atomic(owners, monkeypatch, dimension):
    owner, state = owners
    journal, evidence = owner.journal, owner.evidence
    facts = tuple(owner.acceptance.commit_acceptance(commit_id=f'group-{index}', run_id=f'run-{index}',
        records=records(f'group-{index}', 2), data={'data_stage': 'physical', 'padding': 'x' * 1024})
        for index in range(2))
    first_budget = consumption._MemberBudget()
    assert len(tuple(consumption.member_views(evidence, facts[0]).read(first_budget))) == 2
    one_group_cost = consumption.MAX_MEMBER_BYTES - first_budget.bytes_left
    if dimension == 'bytes':
        monkeypatch.setattr(consumption, 'MAX_MEMBER_BYTES', one_group_cost + 1)
    else:
        monkeypatch.setattr(consumption, 'MAX_ACCEPTANCE_MEMBERS', 3)
    observed = compact_reads_only(monkeypatch, owner._backend)
    resolve = lambda event: consumption.member_views(evidence, event)

    with pytest.raises(ValueError, match='notification.member_limit'):
        state.prepare(journal.read_page(), selector={'data_stage': 'physical'}, resolve_members=resolve)
    assert state.checkpoint() is None and state.pending() == ()
    assert sum(size for _, size in observed) <= consumption.MAX_MEMBER_BYTES
    assert sum(kind == 'accepted.record' for kind, _ in observed) <= (2 if dimension == 'bytes' else 3)

    monkeypatch.setattr(consumption, 'MAX_MEMBER_BYTES', 64 * 1024**2)
    monkeypatch.setattr(consumption, 'MAX_ACCEPTANCE_MEMBERS', 10000)
    prepared = state.prepare(journal.read_page(), selector={'data_stage': 'physical'}, resolve_members=resolve)
    assert len(prepared) == 4 and len({item['id'] for item in prepared}) == 4
    assert state.checkpoint()['sequence'] == facts[-1].sequence


def test_zero_member_group_remains_a_verified_empty_selection(owners):
    owner, state = owners
    journal, evidence = owner.journal, owner.evidence
    fact = owner.acceptance.commit_acceptance(commit_id='empty', run_id='run', records=())
    assert state.prepare(journal.read_page(), selector={'output_role': 'data'},
        resolve_members=lambda event: consumption.member_views(evidence, event)) == ()
    assert state.checkpoint()['sequence'] == fact.sequence
