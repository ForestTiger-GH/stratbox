"""Each logical callable output has one member in its scope's committed group."""
from collections import Counter
from threading import Event

import pytest

from stratbox.actions.catalog import ActionCatalog, DomainCatalog, standard_action_catalog
from stratbox.actions.model import OperationDefinition,GraphBody,Call,InputRef,OutputRef,PortContract
from stratbox.core.storage.evidence.store import StateEvidenceStore
from stratbox.sdk import StrategyBox
from stratbox.shared.data.codecs.identity import fingerprint
from stratbox.shared.data.materials.acquisition import RequestSpec
from stratbox.shared.data.materials.carriers import Material
from stratbox.shared.data.state_evidence import AuthorityQuery


def test_compiled_command_emits_one_output_fact_including_completed_reuse():
    with StrategyBox() as box:
        for expected_work in ('work.started', 'work.reused'):
            with box.invoke('command.json.decode', inputs={'material': Material(b'{"value":7}')}) as result:
                assert result.outcome == 'succeeded', result.diagnostics
                facts = box.session.journal.read(run_id=result.run_id)
                assert any(fact.kind == expected_work for fact in facts)
                accepted = [fact for fact in facts
                    if fact.kind == 'acceptance.committed' and fact.scope_id == 'root'
                    and any(record['output_name'] == 'physical'
                        for record in box.session.evidence.acceptance_records(fact))]
                assert len(accepted) == 1
                assert accepted[0].command_id == 'command.json.decode'


def test_nested_composite_outputs_keep_their_own_single_fact():
    inner=OperationDefinition('operation.test.inner',inputs={'value':PortContract('value')},
        outputs={'representation':PortContract('representation')},
        body=GraphBody((Call('encode','command.value.encode',{'value':InputRef('value')}),),
            {'representation':OutputRef('encode','representation')}))
    outer=OperationDefinition('operation.test.outer',inputs={'value':PortContract('value')},
        outputs={'representation':PortContract('representation')},
        body=GraphBody((Call('inner',inner.id,{'value':InputRef('value')}),),
            {'representation':OutputRef('inner','representation')}))
    with StrategyBox(catalog=standard_action_catalog().with_definitions(inner,outer)) as box:
        for _ in range(2):
            result=box.invoke(outer.id,inputs={'value':7})
            assert result.outcome=='succeeded',result.diagnostics
            accepted=[fact for fact in box.session.journal.read(run_id=result.run_id)
                if fact.kind=='acceptance.committed'
                and any(record['output_name']=='representation'
                    for record in box.session.evidence.acceptance_records(fact))]
            counts=Counter(fact.scope_id for fact in accepted)
            assert counts=={'root/inner/encode':1,'root/inner':1,'root':1}


@pytest.mark.parametrize(('interruption', 'outcome'), (
    ('refused', 'failed'),
    ('lost_reply', 'succeeded'),
    ('unavailable_resolution', 'unknown'),
))
def test_outer_scope_commit_preserves_child_groups_and_their_exact_authority(monkeypatch, interruption, outcome):
    catalog = standard_action_catalog()
    fetch = catalog.get('command.material.fetch')
    inputs = {'request': fetch.inputs['request']}
    outputs = {'evidence': PortContract('fetch_evidence', fetch.outputs['evidence'].value_type)}
    inner = OperationDefinition('operation.test.acquire_inner', inputs=inputs, outputs=outputs,
        action_stage='inspect',
        body=GraphBody((Call('fetch', fetch.id, {'request': InputRef('request')}),),
            {'evidence': OutputRef('fetch', 'evidence')}))
    outer = OperationDefinition('operation.test.acquire_outer', inputs=inputs, outputs=outputs,
        action_stage='prepare',
        body=GraphBody((Call('inner', inner.id, {'request': InputRef('request')}),),
            {'evidence': OutputRef('inner', 'evidence')}))
    calls = []

    class FixedHTTP:
        def fetch(self, request):
            calls.append(request)
            return Material(b'fixed response', source_id=request.source_id)

    request = RequestSpec('https://fixture.example/data', source_id='fixture', max_bytes=100)
    with StateEvidenceStore.memory() as journal:
        commit, resolve = journal._backend.commit_acceptance, journal._backend.resolve_commit
        outer_candidates, committed, child_groups = [], [], []
        outer_commit_entered, release_outer_commit = Event(), Event()

        def acceptance_groups(run_id):
            return tuple(fact for fact in journal.journal.read(run_id=run_id) if fact.kind == 'acceptance.committed')

        def interrupt_outer_commit(**candidate):
            if candidate['scope_id'] != 'root' or candidate['command_id'] is not None:
                return commit(**candidate)
            outer_candidates.append(candidate)
            child_groups.extend(acceptance_groups(candidate['run_id']))
            outer_commit_entered.set()
            assert release_outer_commit.wait(5)
            if interruption != 'refused':
                committed.append(commit(**candidate))
            raise OSError('simulated outer scope write failure')

        def resolve_outer_commit(commit_id, **expected):
            if interruption == 'unavailable_resolution' and committed and commit_id == committed[0].data['commit_id']:
                raise OSError('simulated outer scope resolution failure')
            return resolve(commit_id, **expected)

        monkeypatch.setattr(journal._backend, 'commit_acceptance', interrupt_outer_commit)
        monkeypatch.setattr(journal._backend, 'resolve_commit', resolve_outer_commit)
        actions = ActionCatalog({action.id: action for action in (fetch, inner, outer)})
        with StrategyBox(catalog=actions, domains=DomainCatalog({}), store=journal,
                providers={'http': FixedHTTP()}, build_identity='output-facts-fixture') as box:
            handle = box.submit(outer.id, inputs={'request': request})
            try:
                assert outer_commit_entered.wait(5)
                live = handle.work_accounting(group_by='stage', key='prepare')
                outer_stage, = live.rows
                assert outer_stage.phases.commitment.samples == 0
                assert outer_stage.phases.commitment.active == 1
                assert live.total.phases.finalization.active == 1
            finally:
                release_outer_commit.set()
            with handle.result(5) as result:
                assert result.outcome == outcome, result.diagnostic_codes
                assert result.scopes == {'root/inner/fetch': 'succeeded',
                    'root/inner': 'succeeded', 'root': outcome}
                assert len(calls) == 1
                candidate, = outer_candidates
                assert acceptance_groups(result.run_id) == (*child_groups, *committed)
                assert [fact.scope_id for fact in child_groups] == ['root/inner/fetch', 'root/inner']
                producer, forwarded = child_groups
                accepted, = (record for record in journal.evidence.acceptance_records(producer)
                    if record['output_name'] == 'evidence')
                accounting = result.work_accounting
                assert accounting.total.phases.commitment.samples == 3
                assert accounting.total.phases.finalization.samples == 1
                assert accounting.total.phases.finalization.active == 0
                for scope_id in ('root', 'root/inner', 'root/inner/fetch'):
                    scope, = handle.work_accounting(group_by='scope', key=scope_id).rows
                    scope_assessment, = (detail.totals for detail in scope.details
                        if detail.phase == 'acceptance' and detail.kind == 'scope')
                    assert scope_assessment.samples == 2 and scope_assessment.active == 0
                outer_stage, = handle.work_accounting(group_by='stage', key='prepare').rows
                inner_stage, = handle.work_accounting(group_by='stage', key='inspect').rows
                for stage in (outer_stage, inner_stage):
                    assert stage.counts.logical_commands_registered == 0
                    assert stage.phases.acceptance.samples == 2
                outer_attempt, = (detail for detail in outer_stage.details if detail.phase == 'commitment')
                assert outer_attempt.kind == ('confirmed' if outcome == 'succeeded' else outcome)
                assert outer_attempt.totals.samples == 1
                inner_member, = journal.evidence.acceptance_records(forwarded)
                reference = accepted['accepted_use_ref']
                assert accepted['producer_authority'] == 'acquisition'
                assert inner_member['forwarded'] and inner_member['accepted_use_ref'] == reference
                assert journal.evidence.accepted_fact(reference) == producer
                assert journal.evidence.authority(AuthorityQuery('acquisition', reference.value_identity, reference)).authorized

                expected = {key: value for key, value in candidate.items()
                    if key not in {'commit_id', 'reservation_id'}}
                group = resolve(candidate['commit_id'], **expected)
                if interruption == 'refused':
                    assert group is None
                else:
                    assert committed == [group]
                    outer_member, = journal.evidence.acceptance_records(group)
                    assert outer_member['forwarded']
                    assert outer_member['accepted_use_ref'] == reference
                    assert outer_member['structural_binding']['accepted_uses'] == (
                        (reference, None),)
                if outcome == 'succeeded':
                    assert fingerprint(result.output('evidence')) == reference.value_identity
                    assert result.accepted_use('evidence') == reference
                else:
                    assert not result.outputs and not result.accepted_uses
                    assert 'journal.publication_failed' in result.diagnostic_codes
                    if outcome == 'unknown':
                        assert 'acceptance.commit_unknown' in result.diagnostic_codes


@pytest.mark.parametrize('reply_recoverable', (True, False))
def test_dependency_guard_requires_confirmed_structural_group(monkeypatch, reply_recoverable):
    catalog = standard_action_catalog()
    encode = catalog.get('command.value.encode')
    decode = catalog.get('command.value.decode')
    inner = OperationDefinition('operation.test.encode', inputs=encode.inputs, outputs=encode.outputs,
        body=GraphBody((Call('encode', encode.id, {'value': InputRef('value')}),),
            {'representation': OutputRef('encode', 'representation')}))
    outer = OperationDefinition('operation.test.roundtrip', inputs=inner.inputs, outputs=decode.outputs,
        body=GraphBody((Call('inner', inner.id, {'value': InputRef('value')}),
            Call('decode', decode.id, {'representation': OutputRef('inner', 'representation')})),
            {'value': OutputRef('decode', 'value')}))
    actions = ActionCatalog({action.id: action for action in (encode, decode, inner, outer)})
    with StateEvidenceStore.memory() as journal:
        commit = journal._backend.commit_acceptance
        guarded_writes = []

        def interrupt_guarded_commit(**candidate):
            if candidate['scope_id'] != 'root/inner':
                return commit(**candidate)
            guarded_writes.append(candidate['commit_id'])
            if reply_recoverable:
                commit(**candidate)
            raise OSError('simulated guarded scope write failure')

        monkeypatch.setattr(journal._backend, 'commit_acceptance', interrupt_guarded_commit)
        with StrategyBox(catalog=actions, domains=DomainCatalog({}), store=journal,
                build_identity='output-facts-fixture') as box:
            handle = box.submit(outer.id, inputs={'value': 7})
            with handle.result(5) as result:
                assert len(guarded_writes) == 1
                facts = journal.journal.read(run_id=result.run_id)
                groups = [fact.scope_id for fact in facts if fact.kind == 'acceptance.committed']
                assert handle.snapshot()['tasks']['root/inner/encode'] == 'succeeded'
                if reply_recoverable:
                    assert result.outcome == 'succeeded' and result.output() == 7
                    assert handle.snapshot()['tasks']['root/decode'] == 'succeeded'
                    assert groups == ['root/inner/encode', 'root/inner', 'root/decode', 'root']
                else:
                    assert result.outcome == 'failed' and not result.outputs
                    assert handle.snapshot()['tasks']['root/decode'] == 'blocked'
                    assert groups == ['root/inner/encode']
