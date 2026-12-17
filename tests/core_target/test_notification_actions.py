"""Standard notification actions preserve authoritative intent and transaction truth."""
from dataclasses import replace
import pytest
from stratbox.core.notifications import MemoryNotificationState, FileNotificationState
from stratbox.core.storage.evidence.store import StateEvidenceStore
from stratbox.sdk import StrategyBox

class Channel:
    scope_id="fixture.notifications.channel"
    def __init__(self): self.calls=[]
    def deliver(self,intent):
        self.calls.append(intent)
        return {'status':'confirmed','effect_id':intent['id']}

def facts(*runs):
    journal=StateEvidenceStore.memory()
    for run in runs: journal.journal.append(kind='fixture.observed',run_id=run,data={'value':run})
    return journal,journal.journal.read()

@pytest.mark.parametrize('durable',(False,True))
@pytest.mark.parametrize('change',('payload','route'))
def test_subscribed_intent_tampering_is_rejected_before_channel(tmp_path,durable,change):
    state=FileNotificationState(tmp_path/'state') if durable else MemoryNotificationState()
    _,source=facts('source');intent,=state.prepare(source,route='channel')
    mutated={**intent}
    if change=='route': mutated['route']='another-channel'
    else: mutated['payload']={**intent['payload'],'data':{'value':'tampered'}}
    channel=Channel()
    with StrategyBox(providers={'notification_state':state,'notification':channel}) as box:
        result=box.invoke('command.notification.deliver',inputs={'intent':mutated})
        assert result.outcome=='failed' and not channel.calls
        assert state.pending()==(intent,)


def test_confirmed_delivery_retry_after_pending_retirement_never_sends_again():
    state=MemoryNotificationState();_,source=facts('source');intent,=state.prepare(source)
    channel=Channel()
    with StrategyBox(providers={'notification_state':state,'notification':channel}) as box:
        first=box.invoke('command.notification.deliver',inputs={'intent':intent})
        assert first.outcome=='succeeded',first.diagnostics
        assert not state.pending()
        repeated=box.invoke('command.notification.deliver',inputs={'intent':intent})
        assert repeated.outcome=='succeeded',repeated.diagnostics
        assert len(channel.calls)==1


def test_manual_intent_cannot_reuse_a_confirmed_effect_for_different_content():
    channel=Channel();intent={'id':'explicit','route':'channel','payload':{'value':'original'}}
    with StrategyBox(providers={'notification':channel}) as box:
        assert box.invoke('command.notification.deliver',inputs={'intent':intent}).outcome=='succeeded'
        changed={**intent,'payload':{'value':'changed'}}
        rejected=box.invoke('command.notification.deliver',inputs={'intent':changed})
        assert rejected.outcome=='failed' and len(channel.calls)==1


def test_sequence_gap_is_a_rejected_state_transaction_not_an_unknown_write():
    state=MemoryNotificationState();journal,source=facts('one','two')
    with StrategyBox(store=journal,providers={'notification_state':state}) as box:
        result=box.invoke('command.notification.prepare',inputs={'facts':source[1:]})
        assert result.outcome=='failed',result.diagnostics
        assert any('state_rejected' in code for code in result.diagnostic_codes)
        assert state.checkpoint() is None and not state.pending()


def test_conflicting_replay_content_cannot_bypass_cached_state_effect():
    state=MemoryNotificationState();journal,source=facts('one')
    with StrategyBox(store=journal,providers={'notification_state':state}) as box:
        assert box.invoke('command.notification.prepare',inputs={'facts':source}).outcome=='succeeded'
        changed=(replace(source[0],data={'value':'changed'}),)
        result=box.invoke('command.notification.prepare',inputs={'facts':changed})
        assert result.outcome=='failed',result.diagnostics
        assert state.checkpoint()['sequence']==1 and len(state.pending())==1


def test_preparation_capacity_rejection_can_retry_after_confirmed_delivery():
    state=MemoryNotificationState(capacity=1);journal,source=facts('one','two');channel=Channel()
    with StrategyBox(store=journal,providers={'notification_state':state,'notification':channel}) as box:
        first=box.invoke('command.notification.prepare',inputs={'facts':source[:1]})
        intent,=first.output('intents')
        rejected=box.invoke('command.notification.prepare',inputs={'facts':source[1:]})
        assert rejected.outcome=='failed'
        assert box.invoke('command.notification.deliver',inputs={'intent':intent}).outcome=='succeeded'
        retried=box.invoke('command.notification.prepare',inputs={'facts':source[1:]})
        assert retried.outcome=='succeeded',retried.diagnostics
        assert state.checkpoint()['sequence']==2 and len(state.pending())==1


def test_standard_preparation_consumes_filtered_page_coverage():
    state=MemoryNotificationState();journal,_=facts('other','other','selected')
    selector={'run_id':'selected'}
    with StrategyBox(store=journal,providers={'notification_state':state}) as box:
        empty=journal.journal.read_page(run_id='selected',scan_limit=2)
        first=box.invoke('command.notification.prepare',inputs={'page':empty},parameters={'selector':selector})
        assert first.outcome=='succeeded' and first.output('intents')==()
        assert state.checkpoint()['sequence']==2
        next_page=journal.journal.read_page(after=2,run_id='selected',scan_limit=1)
        second=box.invoke('command.notification.prepare',inputs={'page':next_page},parameters={'selector':selector})
        assert second.outcome=='succeeded' and len(second.output('intents'))==1
        assert state.checkpoint()['sequence']==3


def test_channel_scope_is_required_before_handoff():
    class Unscoped:
        calls=0
        def deliver(self,intent):self.calls+=1;return {'status':'confirmed'}
    channel=Unscoped()
    with StrategyBox(providers={'notification':channel}) as box:
        result=box.invoke('command.notification.deliver',inputs={'intent':{'id':'unscoped','payload':{}}})
        assert result.outcome=='failed' and not channel.calls
        assert any('channel_scope_required' in code for code in result.diagnostic_codes)


def test_binding_scope_survives_unwrapping_and_blocks_foreign_channel_reuse(tmp_path):
    from stratbox.core.effects.state import FileEffectState
    from stratbox.core.runtime.capabilities import ProviderBinding,CapabilityRequirement
    channel=Channel();requirement=CapabilityRequirement('notification')
    first=ProviderBinding('channel',requirement,'ready',channel,'account-a')
    second=ProviderBinding('channel',requirement,'ready',channel,'account-b')
    intent={'id':'scoped','route':'channel','payload':{'value':'one'}}
    ledger = FileEffectState(tmp_path)
    with StrategyBox(providers={'notification':first, 'effect_state':ledger}) as box:
        assert box.invoke('command.notification.deliver',inputs={'intent':intent}).outcome=='succeeded'
    with StrategyBox(providers={'notification':second, 'effect_state':ledger}) as box:
        rejected=box.invoke('command.notification.deliver',inputs={'intent':intent})
        assert rejected.outcome=='failed' and len(channel.calls)==1
        assert not rejected.effects


def test_natural_command_output_selector_creates_one_intent_per_acceptance():
    with StrategyBox() as box:
        source=box.invoke('command.value.encode',inputs={'value':7})
        assert source.outcome=='succeeded'
        page=box.session.journal.read_page(run_id=source.run_id)
        prepared=box.invoke('command.notification.prepare',inputs={'page':page},parameters={
            'selector':{'run_id':source.run_id,'kind':'acceptance.committed',
                'action_id':'command.value.encode','scope_id':'root','output_name':'representation'}})
        assert prepared.outcome=='succeeded',prepared.diagnostics
        assert len(prepared.output('intents'))==1


@pytest.mark.parametrize('tamper', ('content', 'stream'))
def test_preparation_accepts_only_the_configured_journals_committed_events(tamper):
    journal, source = facts('source')
    state = MemoryNotificationState()
    supplied = (replace(source[0], data={'value':'forged'}),) if tamper == 'content' else facts('foreign')[1]
    with StrategyBox(store=journal, providers={'notification_state': state}) as box:
        with box.invoke('command.notification.prepare', inputs={'facts': supplied}) as result:
            assert result.outcome == 'failed'
            assert ('notification.invalid_fact' if tamper == 'content'
                else 'notification.journal_stream_changed') in result.diagnostic_codes
            assert state.checkpoint() is None and not state.pending()


class UncertainChannel:
    def __init__(self, scope):
        self.scope_id = scope
        self.deliveries = 0
        self.lookups = 0

    def deliver(self, intent):
        self.deliveries += 1
        raise OSError('acknowledgement lost')

    def lookup(self, identity):
        self.lookups += 1
        return {'status': 'confirmed', 'effect_id': identity}


@pytest.fixture
def uncertain_delivery(tmp_path):
    from stratbox.core.effects.state import FileEffectState
    channel = UncertainChannel('account-a')
    intent = {'id': 'reconcile-scoped', 'route': 'channel', 'payload': {'value': 'one'}}
    ledger = FileEffectState(tmp_path)
    with StrategyBox(providers={'notification': channel, 'effect_state': ledger}) as box:
        delivered = box.invoke('command.notification.deliver', inputs={'intent': intent})
        assert delivered.outcome == 'unknown'
        receipt = delivered.effects[intent['id']]
        assert receipt.status == 'unknown'
    return channel, ledger, receipt


def test_reconciliation_confirms_original_receipt_without_resending(uncertain_delivery):
    channel, ledger, receipt = uncertain_delivery
    with StrategyBox(providers={'notification': channel, 'effect_state': ledger}) as box:
        recovered = box.invoke('command.notification.reconcile', inputs={'receipt': receipt})
        assert recovered.outcome == 'succeeded', recovered.diagnostics
        assert recovered.output('assessment').status == 'confirmed'
        assert box.session.lookup_effect(receipt.effect_id).status == 'confirmed'
        assert channel.lookups == channel.deliveries == 1


@pytest.mark.parametrize('change', ('kind', 'resource', 'intent', 'all', 'missing', 'channel'))
def test_reconciliation_rejects_unverified_receipts_before_provider_lookup(uncertain_delivery, change):
    original, ledger, receipt = uncertain_delivery
    channel = original
    expected = 'notification.delivery_evidence_conflict'
    if change == 'channel':
        channel = UncertainChannel('account-b')
        expected = 'notification.channel_scope_conflict'
        supplied = receipt
    elif change == 'missing':
        supplied = replace(receipt, effect_id='absent', intent={**receipt.intent, 'id': 'absent'})
        expected = 'notification.delivery_evidence_required'
    else:
        changes = {'kind': 'storage.write', 'resource': 'wrong',
                   'intent': {**receipt.intent, 'payload': {'value': 'tampered'}}}
        supplied = replace(receipt, **(changes if change == 'all' else {change: changes[change]}))
    with StrategyBox(providers={'notification': channel, 'effect_state': ledger}) as box:
        rejected = box.invoke('command.notification.reconcile', inputs={'receipt': supplied})
        assert rejected.outcome == 'failed' and expected in rejected.diagnostic_codes
        assert box.session.lookup_effect(receipt.effect_id).status == 'unknown'
        assert original.deliveries == 1 and channel.lookups == original.lookups == 0
        if channel is not original:
            assert channel.deliveries == 0


def test_reconciliation_cannot_confirm_a_non_notification_effect(tmp_path):
    from stratbox.core.effects.contracts import EffectReceipt
    class Lookup(Channel):
        def __init__(self):super().__init__();self.lookups=0
        def lookup(self,identity):self.lookups+=1;return {'status':'confirmed','effect_id':identity}
    channel=Lookup()
    from stratbox.core.effects.state import FileEffectState
    ledger = FileEffectState(tmp_path)
    authoritative=EffectReceipt('foreign-kind','storage.write','unknown',resource='storage',intent={'id':'foreign-kind'})
    ledger.begin(authoritative)
    with StrategyBox(providers={'notification':channel, 'effect_state': ledger}) as box:
        forged=replace(authoritative,kind='notification.deliver')
        result=box.invoke('command.notification.reconcile',inputs={'receipt':forged})
        assert result.outcome=='failed' and not channel.lookups
