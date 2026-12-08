"""Journal pagination and durable dispatch keep independently scoped factual truth."""
from pathlib import Path
import json

import pytest

from stratbox.core.notifications import FileNotificationState
from stratbox.core.storage.evidence.store import StateEvidenceStore
from stratbox.sdk import StrategyBox


def test_sqlite_history_cursor_and_intents_survive_restart(tmp_path):
    journal = StateEvidenceStore.open(tmp_path/'journal')
    for index in range(9):
        journal.journal.append(kind='fixture.observed', run_id='run-a' if index % 2 else 'run-b',
            scope_id='root/selected' if index % 3 else 'root/other', command_id='command.value.encode',
            output_name='representation', data={'action_id':'command.value.encode'})
    selector={'kind':'fixture.observed', 'run_id':'run-a', 'scope_id':'root/selected'}
    state=FileNotificationState(tmp_path/'dispatch')
    after=0; selected=[]
    while True:
        page=journal.journal.read(after=after,limit=2)
        if not page: break
        selected.extend(state.prepare(page,subscription_id='selected',selector=selector,route='local'))
        after=page[-1].sequence
    assert len(selected)==3
    restored=FileNotificationState(tmp_path/'dispatch')
    assert restored.pending('selected')==tuple(selected)
    journal.close()
    reopened=StateEvidenceStore.open(tmp_path/'journal')
    assert len(reopened.journal.read(limit=100))==9
    assert restored.prepare(reopened.journal.read(limit=100),subscription_id='selected',selector=selector,route='local')==()
    assert (tmp_path/'journal'/'ledger.sqlite').is_file()
    reopened.close()


def test_composite_subscription_reads_exact_members_after_observer_overflow(tmp_path):
    from stratbox.actions.catalog import standard_action_catalog
    from stratbox.actions.model import Call, GraphBody, InputRef, OperationDefinition, OutputRef, PortContract
    from stratbox.core.execution.contracts import ExecutionSettings

    operation = OperationDefinition('operation.test.encode', inputs={'value': PortContract('value')},
        outputs={'representation': PortContract('representation')},
        body=GraphBody((Call('encode', 'command.value.encode', {'value': InputRef('value')}),),
            {'representation': OutputRef('encode', 'representation')}))

    class Channel:
        scope_id = 'fixture.notifications.composite'

        def __init__(self):
            self.intents = []

        def deliver(self, intent):
            self.intents.append(intent)
            return {'status': 'confirmed'}

    state, channel, observed = FileNotificationState(tmp_path / 'outbox'), Channel(), []
    settings = ExecutionSettings(observer_queue_bytes=1)
    with StrategyBox(catalog=standard_action_catalog().with_definitions(operation),
            settings=settings, observer=observed.append,
            providers={'notification_state': state, 'notification': channel}) as box:
        with box.invoke(operation.id, inputs={'value': {'metric': 'x', 'value': 0}}) as result:
            assert result.outcome == 'succeeded', result.diagnostics
            run_id = result.run_id
        journal = box.session.store
        page = journal.journal.read_page()
        completed, = (fact for fact in page.facts if fact.run_id == run_id
            and fact.kind == 'scope.completed' and fact.data.get('action_id') == operation.id)
        assert completed.scope_id == 'root'
        accepted, = (fact for fact in page.facts if fact.run_id == run_id
            and fact.kind == 'acceptance.committed' and fact.data.get('action_id') == operation.id)
        member, = journal.evidence.acceptance_records(accepted)
        assert accepted.scope_id == 'root' and member['output_name'] == 'representation'
        health = box.session.observer_status()
        assert health.dropped == len(page.facts) and health.delivered == 0 and not observed
        assert health.replay_after == ((accepted.stream_id, page.after),)

        subscription = 'compound-result'
        parameters = {'subscription_id': subscription, 'route': 'channel', 'selector': {
            'kind': accepted.kind, 'run_id': run_id, 'scope_id': 'root', 'action_id': operation.id,
            'output_name': 'representation'}}
        with box.invoke('command.notification.prepare', inputs={'page': page}, parameters=parameters) as prepared:
            assert prepared.outcome == 'succeeded', prepared.diagnostics
            intent, = prepared.output('intents')
        payload = intent['payload']
        assert (payload['stream_id'], payload['fact_sequence']) == (accepted.stream_id, accepted.sequence)
        assert payload['member']['accepted_use_ref'] == member['accepted_use_ref']
        assert payload['member']['forwarded'] is True
        checkpoint = {'sequence': page.scanned_through, 'stream_id': page.stream_id}
        assert state.checkpoint(subscription) == checkpoint
        with box.invoke('command.notification.prepare', inputs={'page': page}, parameters=parameters) as replay:
            assert replay.outcome == 'succeeded', replay.diagnostics
            assert replay.output('intents') == (intent,)
        assert state.pending(subscription) == (intent,) and state.checkpoint(subscription) == checkpoint

        with box.invoke('command.notification.deliver', inputs={'intent': intent}) as delivered:
            assert delivered.outcome == 'succeeded', delivered.diagnostics
        with box.invoke('command.notification.prepare', inputs={'page': page}, parameters=parameters) as replay:
            assert replay.outcome == 'succeeded', replay.diagnostics
            assert replay.output('intents') == ()
        assert channel.intents == [intent] and state.checkpoint(subscription) == checkpoint


@pytest.mark.parametrize('acknowledgement',(None,False,{}, {'status':'rejected'},{'status':'unknown'}))
def test_notification_without_positive_acknowledgement_cannot_confirm_delivery(acknowledgement):
    class Provider:
        scope_id="fixture.notifications.provider"
        def deliver(self,intent): return acknowledgement
    intent={'id':'one-effect','route':'one-channel','payload':{'text':'test'}}
    with StrategyBox(providers={'notification':Provider()}) as box:
        result=box.invoke('command.notification.deliver',inputs={'intent':intent})
        assert result.effects[intent['id']].status!='confirmed'
        assert result.outcome!='succeeded'


@pytest.mark.parametrize('lookup',(False,{'status':'rejected'},{'status':'unknown'},
    {'status':'confirmed','effect_id':'another-effect'},
    {'status':'confirmed','effect_kind':'storage.write'}))
def test_negative_lookup_cannot_reconcile_unknown_delivery(lookup):
    class Provider:
        scope_id="fixture.notifications.provider"
        calls=0
        def deliver(self,intent):
            self.calls+=1
            raise OSError('acknowledgement lost')
        def lookup(self,identity):return lookup
    provider=Provider();intent={'id':'uncertain-effect','route':'one-channel','payload':{}}
    with StrategyBox(providers={'notification':provider}) as box:
        first=box.invoke('command.notification.deliver',inputs={'intent':intent})
        assert first.outcome=='unknown'
        second=box.invoke('command.notification.deliver',inputs={'intent':intent})
        assert second.effects[intent['id']].status!='confirmed'
        assert provider.calls==1


def test_acknowledgement_evidence_is_a_snapshot_of_the_actual_handoff():
    acknowledgement={'status':'confirmed','message_id':'original'}
    class Provider:
        scope_id="fixture.notifications.provider"
        def deliver(self,intent):return acknowledgement
    intent={'id':'immutable-ack','route':'one-channel','payload':{}}
    with StrategyBox(providers={'notification':Provider()}) as box:
        result=box.invoke('command.notification.deliver',inputs={'intent':intent})
        assert result.outcome=='succeeded'
        acknowledgement['message_id']='changed later'
        assert result.effects[intent['id']].value['message_id']=='original'


@pytest.mark.parametrize('durable',(False,True))
def test_confirmed_handoff_closes_pending_intent_and_frees_capacity(tmp_path,durable):
    from stratbox.core.notifications import MemoryNotificationState
    state=FileNotificationState(tmp_path/'state') if durable else MemoryNotificationState(capacity=2)
    journal=StateEvidenceStore.open(tmp_path/'source')
    for index in range(2):journal.journal.append(kind='fixture.observed',run_id='source-'+str(index))
    class Channel:
        scope_id="fixture.notifications.channel"
        calls=0
        def deliver(self,intent):
            self.calls+=1
            return {'status':'accepted','message_id':str(self.calls)}
    channel=Channel();parameters={'subscription_id':'source','selector':{'kind':'fixture.observed'},'route':'channel'}
    facts=journal.journal.read(limit=10)
    with StrategyBox(store=journal,providers={'notification_state':state,'notification':channel}) as box:
        prepared=box.invoke('command.notification.prepare',inputs={'facts':facts},parameters=parameters)
        assert prepared.outcome=='succeeded',prepared.diagnostics
        for intent in prepared.output('intents'):
            delivered=box.invoke('command.notification.deliver',inputs={'intent':intent})
            assert delivered.outcome=='succeeded',delivered.diagnostics
        assert not state.pending('source') and channel.calls==2
        # Replaying the same facts and transaction must read the current queue.
        repeated=box.invoke('command.notification.prepare',inputs={'facts':facts},parameters=parameters)
        assert repeated.outcome=='succeeded' and repeated.output('intents')==()
        journal.journal.append(kind='fixture.observed',run_id='later')
        later=box.invoke('command.notification.prepare',inputs={'facts':journal.journal.read(after=2)},parameters=parameters)
        assert later.outcome=='succeeded' and len(later.output('intents'))==1


def test_prepare_resumes_an_unknown_pending_handoff_without_new_facts(tmp_path):
    from stratbox.core.notifications import MemoryNotificationState
    state=MemoryNotificationState();journal=StateEvidenceStore.open(tmp_path/'source')
    journal.journal.append(kind='fixture.observed',run_id='source')
    class Channel:
        scope_id="fixture.notifications.channel"
        calls=0
        def deliver(self,intent):self.calls+=1;raise OSError('ack lost')
        def lookup(self,identity):return None
    channel=Channel();parameters={'subscription_id':'source','route':'channel'}
    with StrategyBox(store=journal,providers={'notification_state':state,'notification':channel}) as box:
        intent,=box.invoke('command.notification.prepare',inputs={'facts':journal.journal.read()},parameters=parameters).output('intents')
        first=box.invoke('command.notification.deliver',inputs={'intent':intent})
        assert first.outcome=='unknown' and len(state.pending('source'))==1
        resumed=box.invoke('command.notification.prepare',inputs={'facts':()},parameters=parameters)
        assert resumed.outcome=='succeeded' and resumed.output('intents')==(intent,)
        again=box.invoke('command.notification.deliver',inputs={'intent':intent})
        assert again.outcome=='unknown' and channel.calls==1


def test_persisted_cursor_rejects_a_replaced_journal_stream(tmp_path):
    first=StateEvidenceStore.memory();first.journal.append(kind='fixture.observed',run_id='before')
    state=FileNotificationState(tmp_path/'state')
    state.prepare(first.journal.read(),subscription_id='source')
    replacement=StateEvidenceStore.memory();replacement.journal.append(kind='fixture.observed',run_id='after')
    with pytest.raises(ValueError,match='stream'):
        FileNotificationState(tmp_path/'state').prepare(replacement.journal.read(),subscription_id='source')
    assert len(state.pending('source'))==1


@pytest.mark.parametrize('depth', (1, 2, 3))
@pytest.mark.parametrize('required', (True, False))
def test_default_subscription_excludes_notification_wrapper_feedback(tmp_path, depth, required):
    from stratbox.actions.catalog import standard_action_catalog
    from stratbox.actions.model import CommandDefinition, OperationDefinition, PortContract, MethodRef, Call, GraphBody, InputRef, OutputRef
    from stratbox.core.notifications import MemoryNotificationState
    command=CommandDefinition('command.custom.handoff',inputs={'intent':PortContract('intent')},
        outputs={'receipt':PortContract('receipt')},method=MethodRef('stratbox.core.commands.notifications:notification_deliver'),
        effects=frozenset({'notification.deliver'}),required_providers=frozenset({'notification'}))
    operation=OperationDefinition('operation.custom.handoff',inputs=command.inputs,outputs=command.outputs,
        body=GraphBody((Call('send',command.id,{'intent':InputRef('intent')}, required=required),),
                       {'receipt':OutputRef('send','receipt')}))
    definitions = [command, operation]
    for level in range(1, depth):
        operation = OperationDefinition('operation.custom.handoff_' + str(level),
            inputs=command.inputs, outputs=command.outputs,
            body=GraphBody((Call('wrapped', operation.id, {'intent': InputRef('intent')}, required=required),),
                           {'receipt': OutputRef('wrapped', 'receipt')}))
        definitions.append(operation)
    class Channel:
        scope_id="fixture.notifications.channel"
        def deliver(self,intent):return {'status':'confirmed'}
    state=MemoryNotificationState()
    with StrategyBox(catalog=standard_action_catalog().with_definitions(*definitions),providers={'notification':Channel()}) as box:
        result=box.invoke(operation.id,inputs={'intent':{'id':'notice','route':'channel','payload':{}}})
        assert result.outcome=='succeeded',result.diagnostics
        facts=box.session.journal.read(run_id=result.run_id)
        assert state.prepare(facts,subscription_id='default',selector={'kind':'acceptance.committed'})==()
        explicit=state.prepare(facts,subscription_id='monitor-handoff',selector={'kind':'acceptance.committed','origin':'notification'})
        assert explicit
