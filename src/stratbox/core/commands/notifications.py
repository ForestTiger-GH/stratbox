"""Bind declared notification inputs to the journal-consumption owner."""
from collections.abc import Mapping

from stratbox.shared.errors.failures import ExecutionFailure
from stratbox.core.notifications.dispatch import (
    prepare_notifications, deliver_notification, reconcile_notification,
)
from stratbox.shared.data.configuration import parameter


def notification_prepare(inputs, settings, context):
    if 'facts' in inputs and 'page' in inputs:
        raise ExecutionFailure('notification.one_consumption_input_required')
    return prepare_notifications(inputs.get('page', inputs.get('facts', ())),
        state=context.provider('notification_state'),
        selector=parameter(context.parameters, settings, 'selector', {}),
        route=parameter(context.parameters, settings, 'route'),
        subscription=parameter(context.parameters, settings, 'subscription_id', 'default'),
        after_sequence=parameter(context.parameters, settings, 'after_sequence', 0),
        after_intent=parameter(context.parameters, settings, 'after_intent'),
        limit=parameter(context.parameters, settings, 'limit', 1000), effect=context.effect,
        resolve_members=context.journal_members, verify_source=context.verify_journal_source)


def notification_deliver(inputs, settings, context):
    intent = inputs['intent']
    subscribed = isinstance(intent, Mapping) and intent.get('subscription_id') is not None
    return deliver_notification(intent, provider=context.provider('notification'),
        binding=context.provider_binding('notification'),
        state=context.provider('notification_state') if subscribed else None,
        effect=context.effect, lookup=context.lookup_effect)


def notification_reconcile(inputs, settings, context):
    return reconcile_notification(inputs['receipt'], provider=context.provider('notification'),
        binding=context.provider_binding('notification'),
        lookup=context.lookup_effect, reconcile=context.reconcile_effect)
