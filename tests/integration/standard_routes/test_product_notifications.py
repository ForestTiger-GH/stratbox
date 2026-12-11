"""Committed product facts enter the existing bounded outbox independently."""
from datetime import datetime, timezone

import pytest

from product_lifecycle_helpers import build_product
from stratbox.actions.catalog import DomainCatalog
from stratbox.core.notifications import FileNotificationState, MemoryNotificationState
from stratbox.core.storage.filestore import LocalFileStore
from stratbox.sdk import StrategyBox
from stratbox.shared.data.product_lifecycle import ProductPublicationIntent


class LostNotification:
    scope_id = 'fixture.product.notifications'

    def __init__(self):
        self.calls = 0

    def deliver(self, intent):
        self.calls += 1
        raise OSError('Channel acknowledgement was lost')


def publish(box, product, transition_id, operation='publish', predecessor=None):
    intent = ProductPublicationIntent(transition_id, operation, product.scope.slot,
        box.products.current(product.scope.slot), product.reference, 'Explicit product notification fixture.',
        datetime.now(timezone.utc), predecessor)
    with box.invoke('command.release.' + operation, inputs={'intent': intent}) as result:
        assert result.outcome == 'succeeded', result.diagnostics
        return result.output('publication')


@pytest.mark.parametrize('durable', (False, True))
def test_product_notifications_select_exact_committed_facts_and_do_not_republish(tmp_path, durable):
    state = FileNotificationState(tmp_path / 'outbox') if durable else MemoryNotificationState()
    channel = LostNotification()
    with StrategyBox(domains=DomainCatalog({}), providers={
            'filestore': LocalFileStore(tmp_path), 'notification_state': state, 'notification': channel}) as box:
        first, second = build_product(box), build_product(box, value=13)
        publish(box, first, 'publish-first')
        publish(box, second, 'replace-second', 'replace', first.reference)
        withdrawal = publish(box, first, 'withdraw-historical', 'withdraw')
        assert withdrawal.current.current == second.reference
        page = box.session.journal.read_page(limit=1000, scan_limit=1000, max_bytes=8 * 1024**2)
        parameters = {'subscription_id': 'product-facts', 'route': 'fixture-channel',
                      'selector': {'product_id': first.scope.product_id, 'slot_identity': first.scope.slot.identity}}
        with box.invoke('command.notification.prepare', inputs={'page': page}, parameters=parameters) as prepared:
            assert prepared.outcome == 'succeeded', prepared.diagnostics
            intents = prepared.output('intents')
        assert len(intents) == 3 and not channel.calls
        assert [intent['payload']['kind'] for intent in intents] == [
            'product.published', 'product.replaced', 'product.withdrawn']
        assert [intent['payload']['data']['edition'] for intent in intents] == [
            first.reference, second.reference, first.reference]
        assert [intent['payload']['data']['transition_id'] for intent in intents] == [
            'publish-first', 'replace-second', 'withdraw-historical']
        assert all(intent['payload']['data']['action_id'] == intent['payload']['command_id'] for intent in intents)
        with box.invoke('command.notification.prepare', inputs={'page': page}, parameters=parameters) as replay:
            assert replay.outcome == 'succeeded', replay.diagnostics
            assert replay.output('intents') == intents
        before_delivery = box.session.journal.checkpoint().tail
        with box.invoke('command.notification.deliver', inputs={'intent': intents[0]}) as failed:
            assert failed.outcome == 'unknown'
        with box.invoke('command.notification.deliver', inputs={'intent': intents[0]}) as retry:
            assert retry.outcome == 'unknown'
        for change, expected_code in (
                ({'route': 'other-channel'}, 'notification.channel_scope_conflict'),
                ({'payload': {'kind': 'different'}}, 'notification.intent_content_conflict')):
            with box.invoke('command.notification.deliver', inputs={'intent': {**intents[0], **change}}) as refused:
                assert refused.outcome == 'failed'
                assert expected_code in refused.diagnostic_codes
        assert channel.calls == 1 and len(state.pending('product-facts')) == 3
        assert box.products.current(first.scope.slot) == withdrawal.current
        assert len(box.products.history(slot=first.scope.slot).records) == 3
        # All facts produced by notification-only execution keep their origin;
        # generic subscriptions therefore cannot recursively notify about them.
        suffix = box.session.journal.read_page(after=before_delivery, limit=1000, scan_limit=1000)
        state.register('generic-monitor', stream_id=suffix.stream_id, after=before_delivery, selector={})
        with box.invoke('command.notification.prepare', inputs={'page': suffix},
                parameters={'subscription_id': 'generic-monitor', 'selector': {}}) as monitored:
            assert monitored.outcome == 'succeeded', monitored.diagnostics
            assert monitored.output('intents') == ()
        assert box.products.current(first.scope.slot) == withdrawal.current


def test_product_delivery_and_external_manifest_remain_confirmed_when_notification_fails(tmp_path):
    import json
    from stratbox.core.materials.references import provider_scope
    from stratbox.shared.data.product_lifecycle import DeliveryIntent, DeliveryMember
    from stratbox.shared.identity import ByteIdentity

    channel, store = LostNotification(), LocalFileStore(tmp_path)
    with StrategyBox(domains=DomainCatalog({}), providers={
            'filestore': store, 'notification': channel}) as box:
        product = build_product(box)
        publication = publish(box, product, 'product-and-delivery')
        member = DeliveryMember(product.member.key, product.member.artifact, 'deliveries/table.csv',
            provider_scope(store, 'deliveries/table.csv'))
        intent = DeliveryIntent('deliver-one', product.reference, product.requirements.expectation,
            (member,), provider_scope(store, 'deliveries'), 'deliveries',
            expected=publication.current, evaluated_at=datetime.now(timezone.utc))
        plan = box.products.plan_delivery(intent)
        assert not store.exists(member.destination)
        with box.run(plan) as delivered:
            assert delivered.outcome == 'succeeded', delivered.diagnostics
            receipt = delivered.output('delivery')
        assert receipt.outcome == 'confirmed'
        assert ByteIdentity.of(store.read_bytes(member.destination)) == member.artifact.byte_identity
        record = box.products.delivery(intent.delivery_id)
        assert record.receipt == receipt
        summary = box.describe_product(record)
        assert summary['outcome'] == 'confirmed' and summary['complete']
        assert 'deliveries/table.csv' not in json.dumps(summary)
        with box.invoke('command.release.materialize_manifest', inputs={
                'edition': product.reference, 'destination': 'mirrors/edition.json'}) as mirrored:
            assert mirrored.outcome == 'succeeded', mirrored.diagnostics
            assert ByteIdentity.of(store.read_bytes('mirrors/edition.json')) == mirrored.output('identity')
        page = box.session.journal.read_page(limit=1000, scan_limit=1000, max_bytes=8 * 1024**2)
        with box.invoke('command.notification.prepare', inputs={'page': page}, parameters={
                'subscription_id': 'delivered-products', 'selector': {
                    'kind': 'product.delivery_recorded', 'product_id': product.scope.product_id,
                    'slot_identity': product.scope.slot.identity, 'edition': product.reference,
                    'outcome': 'confirmed', 'action_id': 'command.delivery.aggregate'}}) as prepared:
            assert prepared.outcome == 'succeeded', prepared.diagnostics
            notification, = prepared.output('intents')
        assert notification['payload']['data']['delivery_id'] == intent.delivery_id
        with box.invoke('command.notification.deliver', inputs={'intent': notification}) as failed:
            assert failed.outcome == 'unknown'
        assert box.products.current(product.scope.slot) == publication.current
        assert box.products.delivery(intent.delivery_id).receipt == receipt
        assert ByteIdentity.of(store.read_bytes(member.destination)) == member.artifact.byte_identity
