"""Journal-driven notification intent, delivery and acknowledgement actions."""
from collections.abc import Mapping
from dataclasses import replace

from stratbox.shared.data.assessment import Assessment
from stratbox.shared.data.codecs.identity import fingerprint
from stratbox.shared.data.codecs.immutable import immutable
from stratbox.shared.errors.failures import ExecutionFailure
from stratbox.core.materials.references import provider_scope


def _channel_scope(provider, binding, route):
    scope = getattr(binding, 'scope_id', None)
    identity = getattr(binding, 'provider_id', None) or getattr(provider, 'provider_id', None)
    if scope is None:
        declared=getattr(provider,'storage_scope',None)
        scope=declared(str(route)) if callable(declared) else getattr(provider,'scope_id',None)
    if not isinstance(scope,str) or not scope or len(scope)>4096:
        raise ExecutionFailure('notification.channel_scope_required')
    return fingerprint((identity,scope,route))


def prepare_notifications(source, *, state, selector, route, subscription,
                          after_sequence, limit, effect, resolve_members=None, after_intent=None,
                          verify_source=None):
    from stratbox.core.notifications.consumption import normalize
    from stratbox.shared.data.journal import JournalPage
    consumption = normalize(source, selector)
    source = replace(source,facts=consumption.facts) if isinstance(source,JournalPage) else consumption.facts
    if verify_source is not None:
        verify_source(source)
    effect_id = fingerprint(("notification.state", provider_scope(state, subscription), subscription, selector, route,
        consumption,state.preparation_basis(subscription)))
    def prepare_state():
        # This transaction is idempotent: the cursor and deterministic intent
        # keys are committed together. Replay can safely resolve a lost reply.
        prepared = state.prepare(source, subscription_id=subscription, selector=selector, route=route,
            resolve_members=resolve_members)
        return {"status": "confirmed", "effect_id": effect_id, "prepared": len(prepared),
            'checkpoint':state.checkpoint(subscription)}
    receipt = effect("notification.state", effect_id,
        prepare_state, reconcile=lambda previous: prepare_state(), resource=subscription,
        intent={'operation': 'prepare', 'subscription_id': subscription,
                'source_identity': fingerprint(source), 'policy_identity': fingerprint((selector, route))})
    if receipt.status != "confirmed":
        raise ExecutionFailure('notification.state_unknown' if receipt.status=='unknown' else 'notification.state_rejected',
            outcome='unknown' if receipt.status=='unknown' else 'failed')
    # A repeated preparation confirms the input transaction, then reads the
    # current pending page; its old effect receipt is not a current queue view.
    return {"intents": state.pending(subscription, after_sequence=after_sequence,
        after_intent=after_intent, limit=limit)}


def deliver_notification(intent, *, provider, binding, state, effect, lookup):
    if not isinstance(intent,Mapping) or not isinstance(intent.get('id'),str) or not intent['id']:
        raise ExecutionFailure('notification.intent_identity_required')
    sealed=immutable(dict(intent))
    channel_scope=_channel_scope(provider, binding, intent.get('route'))
    try:
        previous = lookup(intent['id'], expected=('notification.deliver', channel_scope, sealed))
    except ExecutionFailure as error:
        if error.code != 'effect.identity_conflict':
            raise
        code = ('notification.channel_scope_conflict' if error.context.get('subject') == 'resource'
                else 'notification.intent_content_conflict')
        raise ExecutionFailure(code) from None
    subscription = intent.get("subscription_id")
    if subscription is not None and (not callable(getattr(state, "acknowledge", None))
            or not callable(getattr(state,'intent',None))):
        raise ExecutionFailure("notification.acknowledgement_state_required")
    if subscription is not None:
        authoritative=state.intent(subscription,intent['id'])
        if authoritative is None:
            if previous is None or previous.status!='confirmed':
                raise ExecutionFailure('notification.pending_intent_missing')
        elif fingerprint(authoritative)!=fingerprint(sealed):
            raise ExecutionFailure('notification.intent_content_conflict')
    # Direct acknowledgement, retry lookup and explicit reconciliation enter
    # the same typed admission boundary in the effect coordinator.
    receipt = effect("notification.deliver", intent["id"], lambda: provider.deliver(sealed),
        reconcile=lambda previous: provider.lookup(previous.effect_id) if hasattr(provider, "lookup") else None,
        resource=channel_scope,intent=sealed)
    if receipt.status != "confirmed":
        raise ExecutionFailure('notification.delivery_unknown' if receipt.status=='unknown' else 'notification.delivery_rejected',
            outcome="unknown" if receipt.status == "unknown" else "failed",cause_refs=receipt.diagnostic_refs)
    if subscription is not None:
        acknowledgement_id = fingerprint(("notification.acknowledge", provider_scope(state, subscription),
            subscription, intent["id"]))
        def acknowledge():
            result = state.acknowledge(subscription, intent["id"], receipt)
            return {"status": "confirmed", "effect_id": acknowledgement_id, 'acknowledgement': result}
        acknowledged = effect("notification.state", acknowledgement_id, acknowledge,
            reconcile=lambda previous: acknowledge(), resource=subscription,
            intent={'operation': 'acknowledge', 'subscription_id': subscription, 'intent_id': intent['id']})
        if acknowledged.status != "confirmed":
            raise ExecutionFailure("notification.state_unknown", outcome="unknown")
    return {"receipt": receipt}


def reconcile_notification(supplied, *, provider, binding, lookup, reconcile):
    effect_id=getattr(supplied,'effect_id',None)
    if not isinstance(effect_id,str) or not effect_id:
        raise ExecutionFailure('notification.effect_identity_required')
    try:
        receipt = lookup(effect_id)
    except ExecutionFailure as error:
        if error.code != 'effect.identity_conflict':
            raise
        raise ExecutionFailure('notification.delivery_evidence_conflict') from None
    if receipt is None or receipt.kind!='notification.deliver' or not isinstance(receipt.intent,Mapping):
        raise ExecutionFailure('notification.delivery_evidence_required')
    if receipt.intent.get('id')!=effect_id:
        raise ExecutionFailure('notification.intent_content_conflict')
    if receipt.resource!=_channel_scope(provider, binding, receipt.intent.get('route')):
        raise ExecutionFailure('notification.channel_scope_conflict')
    return {'assessment':reconcile(effect_id,provider.lookup)
        if callable(getattr(provider,'lookup',None)) else Assessment('indeterminate')}
