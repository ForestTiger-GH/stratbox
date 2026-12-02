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
        reserved = unknown[0] * expected['max_receipt_bytes'] - unknown[1]
        if (db.execute('SELECT receipts,bytes FROM hot_usage WHERE id=1').fetchone() != hot
                or db.execute('SELECT receipts,bytes FROM unknown_usage WHERE id=1').fetchone() != unknown
                or identity['namespace_state'] != expected['namespace_state']
                or hot[1] != expected['hot_bytes'] or reserved != expected['reserved_bytes']
                or hot[1] + reserved != expected['effective_hot_bytes']
                or archived != expected['archived_count']):
            raise StratboxValueError('recovery.effect_checkpoint_conflict')
    return view


def validate_notifications(root, expected, journal, effects):
    """Validate cursor, dedup history, outbox and receipt obligations together."""
    stream, tail = journal['stream_id'], journal['tail']
    with closing(_open(root / 'notifications' / 'dispatch.sqlite', 'notifications')) as db:
        scope = db.execute("SELECT value FROM state_identity WHERE key='identity'").fetchone()
        subscriptions = tuple({'subscription_id': row[0], 'sequence': row[1],
                               'stream_id': row[2], 'initial_after': row[3]}
                              for row in db.execute('SELECT id,cursor,stream,initial_after FROM subscriptions ORDER BY id LIMIT 10001'))
        if (len(subscriptions) > 10000 or scope != (expected['scope_id'],)
                or metadata(subscriptions) != expected['subscriptions']
                or db.execute('SELECT count(*) FROM intents').fetchone()[0] != expected['pending_count']):
            raise StratboxValueError('recovery.notification_owner_conflict')
        for item in subscriptions:
            if (item['stream_id'] != stream or type(item['sequence']) is not int
                    or type(item['initial_after']) is not int
                    or not 0 <= item['initial_after'] <= item['sequence'] <= tail):
                raise StratboxValueError('recovery.notification_cursor_conflict')
        if db.execute('''SELECT 1 FROM consumed c LEFT JOIN subscriptions s ON s.id=c.subscription
                WHERE s.id IS NULL OR c.sequence<=s.initial_after OR c.sequence>s.cursor
                OR c.selected NOT IN (0,1) LIMIT 1''').fetchone() is not None:
            raise StratboxValueError('recovery.notification_consumption_conflict')
        for intent_id, subscription, sequence, payload in db.execute(
                'SELECT id,subscription,sequence,payload FROM intents ORDER BY id'):
            intent = restore_tree(json.loads(payload))
            state = db.execute('SELECT policy,cursor,stream FROM subscriptions WHERE id=?', (subscription,)).fetchone()
            fact = intent.get('payload') if isinstance(intent, Mapping) else None
            if (state is None or not isinstance(fact, Mapping) or intent.get('id') != intent_id
                    or intent.get('subscription_id') != subscription or fact.get('fact_sequence') != sequence
                    or fact.get('stream_id') != state[2] or not 0 < sequence <= state[1]
                    or intent_id != fingerprint((subscription, state[0], fact['stream_id'],
                                                 fact.get('run_id'), sequence, fingerprint(fact)))):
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
                    current = db.execute('SELECT cursor,stream FROM subscriptions WHERE id=?', (receipt.resource,)).fetchone()
                    if (current is None or current[1] != checkpoint.get('stream_id')
                            or current[0] < checkpoint.get('sequence', tail + 1)):
                        raise StratboxValueError('recovery.notification_preparation_authority_conflict')
                acknowledgement = receipt.value.get('acknowledgement')
                if isinstance(acknowledgement, Mapping) and db.execute(
                        'SELECT 1 FROM intents WHERE id=?', (acknowledgement.get('intent_id'),)).fetchone():
                    raise StratboxValueError('recovery.notification_acknowledgement_authority_conflict')
            after = page[-1]['effect_id']


def validate_products(journal, effects):
    """Reconcile canonical product truth with the independent Effects owner.

An unknown acknowledgement may coexist with a proved canonical commit. A
confirmed aggregate must retain the exact physical receipts it relied on; a
coherently rehashed package cannot invent those receipts in product metadata.
"""
    from stratbox.core.storage.evidence.products import _ProductBudget
    from stratbox.core.storage.evidence.objects import decode
    from stratbox.shared.data.product_lifecycle import ProductPublicationReceipt,ProductDeliveryRecord
    for row in journal._db.execute('SELECT * FROM product_transitions ORDER BY sequence'):
        transition,receipt=journal._product_transition(row,_ProductBudget(min(journal.max_value_bytes,64*1024**2)))
        effect_id='product:'+fingerprint((journal.stream_id,transition))
        effect=effects.get(effect_id)
        binding={'provider_scope':journal.stream_id,'transition_identity':fingerprint(transition),
            'operation':transition.operation,'expected_token':transition.expected}
        if (effect is None or effect.kind!='product.publication' or effect.resource!=transition.slot.identity
                or effect.intent!=binding or effect.status not in {'confirmed','unknown'}
                or effect.status=='confirmed' and effect.value!=receipt):
            raise StratboxValueError('recovery.product_effect_conflict')
    for row in journal._db.execute('SELECT * FROM product_delivery_intents ORDER BY sequence'):
        intent=journal._delivery_intent(row,_ProductBudget(min(journal.max_value_bytes,64*1024**2)))
        initial=ProductDeliveryRecord(intent,None,row[3],None)
        binding={'provider_scope':journal.stream_id,'delivery_identity':intent.identity,'phase':'register'}
        effect=effects.get(fingerprint(('product.delivery.register',journal.stream_id,intent.identity)))
        if (effect is None or effect.kind!='product.delivery' or effect.resource!=intent.delivery_id
                or effect.intent!=binding or effect.status not in {'confirmed','unknown'}
                or effect.status=='confirmed' and effect.value!=initial):
            raise StratboxValueError('recovery.product_delivery_conflict')
    for delivery_id,identity,outcome,sequence,raw in journal._db.execute(
            'SELECT * FROM product_delivery_outcomes ORDER BY sequence'):
        proof=journal.objects.get(decode(raw),max_bytes=min(journal.max_value_bytes,64*1024**2))
        receipt=proof['receipt']
        row=journal._db.execute('SELECT * FROM product_delivery_intents WHERE delivery_id=?',
            (delivery_id,)).fetchone()
        intent=journal._delivery_intent(row,_ProductBudget(min(journal.max_value_bytes,64*1024**2)))
        binding={'provider_scope':journal.stream_id,'delivery_identity':intent.identity,'phase':'record',
            'receipt_identity':receipt.identity}
        aggregate=effects.get(fingerprint(('product.delivery.record',journal.stream_id,intent.identity,receipt.identity)))
        record=ProductDeliveryRecord(intent,receipt,row[3],sequence)
        if (aggregate is None or aggregate.kind!='product.delivery' or aggregate.resource!=delivery_id
                or aggregate.intent!=binding or aggregate.status not in {'confirmed','unknown'}
                or aggregate.status=='confirmed' and aggregate.value!=record):
            raise StratboxValueError('recovery.product_delivery_conflict')
        for snapshot in proof['effects']:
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
                row=journal._db.execute('SELECT * FROM product_transitions WHERE transition_id=?',
                    (receipt.transition_id,)).fetchone()
                if row is None:
                    raise StratboxValueError('recovery.product_effect_conflict')
                transition,canonical=journal._product_transition(row,_ProductBudget(min(journal.max_value_bytes,64*1024**2)))
                if (canonical!=receipt or effect.effect_id!='product:'+fingerprint((journal.stream_id,transition))):
                    raise StratboxValueError('recovery.product_effect_conflict')
            elif effect.kind=='product.delivery':
                record=effect.value
                if (not isinstance(record,ProductDeliveryRecord)
                        or journal.resolve_product_delivery(record.delivery_intent,record.receipt,
                            max_bytes=min(journal.max_value_bytes,64*1024**2))!=record):
                    raise StratboxValueError('recovery.product_delivery_conflict')
        after=page[-1]['effect_id']
