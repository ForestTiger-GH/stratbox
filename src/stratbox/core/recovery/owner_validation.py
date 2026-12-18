"""Read-only qualification of effect and notification package authority."""
from __future__ import annotations

from collections.abc import Mapping
from contextlib import closing
import json
import sqlite3

from stratbox.shared.errors import StratboxValueError
from stratbox.shared.data.codecs.identity import fingerprint
from stratbox.shared.data.codecs.portable import restore_tree
from stratbox.core.storage.schema import validate_sqlite_schema
from stratbox.core.storage.checkpoints import metadata


def _open(path, owner):
    validate_sqlite_schema(path, owner)
    return sqlite3.connect(path.as_uri() + '?mode=ro&immutable=1', uri=True)


def validate_effects(root, expected, *, admitted_types=None):
    """Check every admitted receipt and compare actual counters with the cut."""
    from stratbox.core.effects.state import FileEffectState
    view = FileEffectState.checkpoint_view(root / 'effects', admitted_types=admitted_types)
    if view.scope_id != expected['scope_id']:
        raise StratboxValueError('recovery.effect_owner_scope_conflict')
    counts = {'unknown': 0, 'confirmed': 0, 'rejected': 0}
    revision_sum, after = 0, ''
    while page := view.page(after=after, limit=256):
        for item in page:
            receipt = view.get(item['effect_id'])
            counts[receipt.status] += 1
            revision_sum += receipt.revision
        after = page[-1]['effect_id']
    if (any(counts[status] != expected[status + '_count'] for status in counts)
            or revision_sum != expected['revision_sum']):
        raise StratboxValueError('recovery.effect_checkpoint_conflict')
    with closing(_open(root / 'effects' / 'effects.sqlite', 'effects')) as db:
        identity = dict(db.execute('SELECT key,value FROM state_identity'))
        hot = db.execute('SELECT count(*),coalesce(sum(length(body)),0) FROM receipts WHERE body IS NOT NULL').fetchone()
        unknown = db.execute("SELECT count(*),coalesce(sum(length(body)),0) FROM receipts WHERE status='unknown'").fetchone()
        archived = db.execute('SELECT count(*) FROM receipts WHERE archive_locator IS NOT NULL').fetchone()[0]
        basis_size = db.execute('SELECT bytes FROM retention_basis_usage WHERE id=1').fetchone()[0]
        reserved = unknown[0] * expected['max_receipt_bytes'] - unknown[1]
        if (db.execute('SELECT receipts,bytes FROM hot_usage WHERE id=1').fetchone() != hot
                or db.execute('SELECT receipts,bytes FROM unknown_usage WHERE id=1').fetchone() != unknown
                or identity['namespace_state'] != expected['namespace_state']
                or hot[1] != expected['hot_bytes'] or reserved != expected['reserved_bytes']
                or hot[1] + reserved != expected['effective_hot_bytes']
                or archived != expected['archived_count'] or basis_size != expected['retention_basis_bytes']):
            raise StratboxValueError('recovery.effect_checkpoint_conflict')
    return view


def _retained_fact(journal, sequence):
    page = journal.read_page(after=sequence - 1, limit=1, scan_limit=1, max_bytes=64 * 1024**2)
    if len(page.facts) != 1 or page.facts[0].sequence != sequence:
        raise StratboxValueError('recovery.notification_intent_conflict')
    return page.facts[0]


def validate_notification_cut(snapshot, journal, evidence, effects):
    """Apply identical read-only evidence rules to the backup and final cut."""
    from stratbox.core.notifications.consumption import Selection, member_views
    from stratbox.core.notifications.state import FileNotificationState, build_intent, intent_identity

    expected = snapshot.expected
    head = journal.checkpoint()
    if (expected['provider_id'] != FileNotificationState.provider_id
            or snapshot.scope() != expected['scope_id']
            or snapshot.pending_count() != expected['pending_count']
            or expected['pending_count'] > expected['capacity']):
        raise StratboxValueError('recovery.notification_owner_conflict')
    subscriptions = {}
    for key, policy, cursor, stream, initial in snapshot.subscriptions():
        if (len(subscriptions) >= min(10000, expected['capacity'])
                or not isinstance(key, str) or not 0 < len(key) <= 4096
                or not isinstance(policy, str) or len(policy) != 64
                or any(c not in '0123456789abcdef' for c in policy)):
            raise StratboxValueError('recovery.notification_owner_conflict')
        if (stream != head.stream_id or type(cursor) is not int or type(initial) is not int
                or not 0 <= initial <= cursor <= head.tail):
            raise StratboxValueError('recovery.notification_cursor_conflict')
        subscriptions[key] = policy, cursor, stream, initial
    observed = tuple(dict(subscription_id=key, sequence=cursor, stream_id=stream, initial_after=initial)
                     for key, (_, cursor, stream, initial) in subscriptions.items())
    if metadata(observed) != metadata(expected['subscriptions']):
        raise StratboxValueError('recovery.notification_owner_conflict')

    # An excluded position in a filtered scan may have no stored identity.
    # History may expire independently of pending delivery.
    source_fact = None
    for ordinal, (key, sequence, identity, selected) in enumerate(snapshot.positions(), 1):
        state = subscriptions.get(key)
        if (ordinal > expected['history_limit'] or state is None
                or type(sequence) is not int or not state[3] < sequence <= state[1]
                or selected not in (0, 1) or selected and identity is None):
            raise StratboxValueError('recovery.notification_consumption_conflict')
        if identity is not None and sequence > head.retained_after:
            if source_fact is None or source_fact.sequence != sequence:
                source_fact = _retained_fact(journal, sequence)
            if identity != fingerprint(source_fact):
                raise StratboxValueError('recovery.notification_consumption_conflict')

    source_fact, member_identities = None, None
    for intent_id, subscription, sequence, payload in snapshot.intents():
        intent = restore_tree(json.loads(payload))
        state = subscriptions.get(subscription)
        fact = intent.get('payload') if isinstance(intent, Mapping) else None
        position = snapshot.position(subscription, sequence)
        if (state is None or not isinstance(fact, Mapping) or intent.get('id') != intent_id
                or intent.get('subscription_id') != subscription or fact.get('fact_sequence') != sequence
                or type(sequence) is not int or not state[3] < sequence <= state[1]
                or fact.get('stream_id') != state[2] or position is not None and not position[1]
                or intent_id != intent_identity(subscription, state[0], fact)):
            raise StratboxValueError('recovery.notification_intent_conflict')
        # A retained fact must substantiate the entire selected payload.
        # An outbox entry may legitimately outlive a pruned journal prefix.
        if sequence > head.retained_after:
            if source_fact is None or source_fact.sequence != sequence:
                source_fact, member_identities = _retained_fact(journal, sequence), None
            member = fact.get('member')
            if member is not None:
                if (source_fact.kind not in {'acceptance.committed', 'output.reported'}
                        or 'manifest_ref' not in source_fact.data or not isinstance(member, Mapping)):
                    raise StratboxValueError('recovery.notification_intent_conflict')
                if member_identities is None:
                    member_identities = {fingerprint(item) for item in member_views(evidence, source_fact)}
                if fingerprint(member) not in member_identities:
                    raise StratboxValueError('recovery.notification_intent_conflict')
            exact = build_intent(Selection(source_fact, member), subscription, state[0], intent.get('route'))
            if fingerprint(exact) != fingerprint(intent):
                raise StratboxValueError('recovery.notification_intent_conflict')
        receipt = effects.get(intent_id)
        if receipt is not None and (receipt.kind != 'notification.deliver'
                or fingerprint(receipt.intent) != fingerprint(intent)):
            raise StratboxValueError('recovery.notification_delivery_authority_conflict')
    after = ''
    while page := effects.page(after=after, limit=256, status='confirmed'):
        for item in page:
            receipt = effects.get(item['effect_id'])
            if receipt.kind != 'notification.state' or not isinstance(receipt.value, Mapping):
                continue
            checkpoint = receipt.value.get('checkpoint')
            if isinstance(checkpoint, Mapping):
                current = subscriptions.get(receipt.resource)
                policy = receipt.intent.get('policy_identity') if isinstance(receipt.intent, Mapping) else None
                if (current is None or current[2] != checkpoint.get('stream_id')
                        or current[1] < checkpoint.get('sequence', head.tail + 1)
                        or policy is not None and policy != current[0]):
                    raise StratboxValueError('recovery.notification_preparation_authority_conflict')
            acknowledgement = receipt.value.get('acknowledgement')
            if isinstance(acknowledgement, Mapping) and snapshot.intent(acknowledgement.get('intent_id')):
                raise StratboxValueError('recovery.notification_acknowledgement_authority_conflict')
        after = page[-1]['effect_id']


def validate_products(products, effects):
    """Reconcile canonical product truth with the independent Effects owner.

    An unknown acknowledgement may coexist with a proved canonical commit. A
    confirmed aggregate retains the exact physical receipts it relied on.
    """
    from stratbox.shared.data.product_lifecycle import ProductPublicationReceipt, ProductDeliveryRecord
    stream = products.stream_id
    for transition, receipt in products.publications():
        effect_id='product:'+fingerprint((stream,transition))
        effect=effects.get(effect_id)
        binding={'provider_scope':stream,'transition_identity':fingerprint(transition),
            'operation':transition.operation,'expected_token':transition.expected}
        if (effect is None or effect.kind!='product.publication' or effect.resource!=transition.slot.identity
                or effect.intent!=binding or effect.status not in {'confirmed','unknown'}
                or effect.status=='confirmed' and effect.value!=receipt):
            raise StratboxValueError('recovery.product_effect_conflict')
    for initial in products.delivery_registrations():
        intent = initial.delivery_intent
        binding={'provider_scope':stream,'delivery_identity':intent.identity,'phase':'register'}
        effect=effects.get(fingerprint(('product.delivery.register',stream,intent.identity)))
        if (effect is None or effect.kind!='product.delivery' or effect.resource!=intent.delivery_id
                or effect.intent!=binding or effect.status not in {'confirmed','unknown'}
                or effect.status=='confirmed' and effect.value!=initial):
            raise StratboxValueError('recovery.product_delivery_conflict')
    for record, snapshots in products.delivery_outcomes():
        intent, receipt = record.delivery_intent, record.receipt
        binding={'provider_scope':stream,'delivery_identity':intent.identity,'phase':'record',
            'receipt_identity':receipt.identity}
        aggregate=effects.get(fingerprint(('product.delivery.record',stream,intent.identity,receipt.identity)))
        if (aggregate is None or aggregate.kind!='product.delivery' or aggregate.resource!=intent.delivery_id
                or aggregate.intent!=binding or aggregate.status not in {'confirmed','unknown'}
                or aggregate.status=='confirmed' and aggregate.value!=record):
            raise StratboxValueError('recovery.product_delivery_conflict')
        for snapshot in snapshots:
            effect=effects.get(snapshot['effect_id'])
            if (effect is None or effect.kind!=snapshot['kind'] or effect.resource!=snapshot['resource']
                    or effect.intent!=snapshot['intent'] or effect.revision<snapshot['revision']
                    or snapshot['status'] in {'confirmed','rejected'} and effect.status!=snapshot['status']
                    or snapshot['status']=='confirmed' and effect.value!=snapshot['value']):
                raise StratboxValueError('recovery.product_delivery_conflict')
    after=''
    while page:=effects.page(after=after,limit=256,status='confirmed'):
        for item in page:
            effect=effects.get(item['effect_id'])
            if effect.kind=='product.publication':
                receipt=effect.value
                if not isinstance(receipt,ProductPublicationReceipt):
                    raise StratboxValueError('recovery.product_effect_conflict')
                publication = products.publication(receipt.transition_id)
                if publication is None:
                    raise StratboxValueError('recovery.product_effect_conflict')
                transition, canonical = publication
                if (canonical!=receipt or effect.effect_id!='product:'+fingerprint((stream,transition))):
                    raise StratboxValueError('recovery.product_effect_conflict')
            elif effect.kind=='product.delivery':
                record=effect.value
                if (not isinstance(record,ProductDeliveryRecord)
                        or products.resolve_delivery(record.delivery_intent, record.receipt)!=record):
                    raise StratboxValueError('recovery.product_delivery_conflict')
        after=page[-1]['effect_id']
