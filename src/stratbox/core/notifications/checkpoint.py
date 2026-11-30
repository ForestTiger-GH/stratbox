"""Verify and retain this owner's exact surviving checkpoint authority."""
from __future__ import annotations
from stratbox.shared.errors import StratboxValueError
from collections.abc import Mapping
from contextlib import closing
import json
from pathlib import Path
import sqlite3
import tempfile
from stratbox.shared.data.codecs.portable import restore_tree
from stratbox.shared.data.codecs.identity import fingerprint
from stratbox.core.storage.checkpoints import metadata as _metadata

def notification_metadata(value):
    """Database location changes on transfer; logical owner identity does not."""
    return {key: part for key, part in _metadata(value).items() if key != 'database'}


def _readonly_database(path):
    return sqlite3.connect(Path(path).resolve().as_uri() + '?mode=ro', uri=True)


def verified_checkpoint(package, manifest, cleanup, limits, effects, recovered_tail,
                                      *, admitted_types=None):
    """Preserve cursor, consumed evidence and exact pending intents together."""
    from stratbox.core.notifications.state import FileNotificationState
    from stratbox.core.effects.state import FileEffectState
    config = manifest['owners']['notification_state']
    saved_path = package / 'notifications' / 'dispatch.sqlite'
    original = Path(config['database'])
    saved_effects = FileEffectState.checkpoint_view(package / 'effects', admitted_types=admitted_types)
    if not original.is_file():
        # A later journal with no surviving queue cannot establish that its
        # notification transactions left the older outbox unchanged, even if
        # their effect ledger was lost too. Keep the older owner untransferred.
        if recovered_tail > manifest['owners']['journal']['checkpoint']['tail']:
            raise StratboxValueError('recovery.notification_owner_missing')
        after = ''
        while page := effects.page(after=after, limit=256):
            for item in page:
                receipt = effects.get(item['effect_id'])
                if (receipt.kind.startswith('notification.')
                        and receipt != saved_effects.get(receipt.effect_id)):
                    raise StratboxValueError('recovery.notification_owner_missing')
            after = page[-1]['effect_id']
        return saved_path, False, notification_metadata(config)
    if original.name != 'dispatch.sqlite':
        raise StratboxValueError('recovery.notification_owner_location_invalid')
    live = FileNotificationState(original.parent, capacity=config['capacity'], history_limit=config['history_limit'])
    if live.scope_id != config['scope_id'] or live.provider_id != config['provider_id']:
        raise StratboxValueError('recovery.notification_owner_scope_conflict')
    temporary = Path(cleanup.enter_context(tempfile.TemporaryDirectory(prefix='stratbox-notification-authority-')))
    current_path = temporary / 'dispatch.sqlite'
    with closing(_readonly_database(original)) as monitor:
        generation = monitor.execute('PRAGMA data_version').fetchone()[0]
        before = notification_metadata(live.recovery_metadata())
        live.export_checkpoint(current_path, max_bytes=min(limits.max_bytes, limits.max_file_bytes))
        if (monitor.execute('PRAGMA data_version').fetchone()[0] != generation
                or notification_metadata(live.recovery_metadata()) != before):
            raise StratboxValueError('recovery.notification_owner_changed_during_capture')
    stream_id = manifest['owners']['journal']['checkpoint']['stream_id']
    with closing(_readonly_database(saved_path)) as saved, closing(_readonly_database(current_path)) as current:
        if current.execute('PRAGMA integrity_check').fetchone()[0] != 'ok':
            raise StratboxValueError('recovery.notification_checkpoint_integrity')
        for subscription, policy, cursor, stream, initial in saved.execute(
                'SELECT id,policy,cursor,stream,initial_after FROM subscriptions ORDER BY id'):
            latest = current.execute('SELECT policy,cursor,stream,initial_after FROM subscriptions WHERE id=?',
                                     (subscription,)).fetchone()
            if (latest is None or (latest[0], latest[2], latest[3]) != (policy, stream, initial)
                    or latest[1] < cursor):
                raise StratboxValueError('recovery.notification_subscription_regressed')
        for subscription, cursor, stream, initial in current.execute(
                'SELECT id,cursor,stream,initial_after FROM subscriptions ORDER BY id'):
            if (stream != stream_id or type(cursor) is not int or type(initial) is not int
                    or not 0 <= initial <= cursor <= recovered_tail):
                raise StratboxValueError('recovery.notification_cursor_conflict')
        for subscription, sequence, identity, selected in saved.execute(
                'SELECT subscription,sequence,identity,selected FROM consumed ORDER BY subscription,sequence'):
            latest = current.execute('SELECT identity,selected FROM consumed WHERE subscription=? AND sequence=?',
                                     (subscription, sequence)).fetchone()
            # Bounded consumed-position history may expire. A surviving overlap
            # still has to identify exactly the same consumed fact and choice.
            if latest is not None and latest != (identity, selected):
                raise StratboxValueError('recovery.notification_consumption_conflict')
        for intent_id, subscription, sequence, payload in saved.execute(
                'SELECT id,subscription,sequence,payload FROM intents ORDER BY id'):
            latest = current.execute('SELECT subscription,sequence,payload FROM intents WHERE id=?',
                                     (intent_id,)).fetchone()
            if latest is not None:
                if latest != (subscription, sequence, payload):
                    raise StratboxValueError('recovery.notification_intent_conflict')
            else:
                receipt = effects.get(intent_id)
                if (receipt is None or receipt.kind != 'notification.deliver' or receipt.status != 'confirmed'
                        or fingerprint(receipt.intent) != fingerprint(restore_tree(json.loads(payload)))):
                    raise StratboxValueError('recovery.notification_delivery_authority_missing')
        for intent_id, subscription, sequence, payload in current.execute(
                'SELECT id,subscription,sequence,payload FROM intents ORDER BY id'):
            intent = restore_tree(json.loads(payload))
            state = current.execute('SELECT policy,cursor,stream FROM subscriptions WHERE id=?',
                                    (subscription,)).fetchone()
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
        # A confirmed preparation/acknowledgement cannot coexist with an older
        # queue merely because both have the same number of rows.
        after = ''
        while page := effects.page(after=after, limit=256, status='confirmed'):
            for item in page:
                receipt = effects.get(item['effect_id'])
                if receipt.kind != 'notification.state' or not isinstance(receipt.value, Mapping):
                    continue
                checkpoint = receipt.value.get('checkpoint')
                if isinstance(checkpoint, Mapping):
                    current_checkpoint = current.execute('SELECT cursor,stream FROM subscriptions WHERE id=?',
                                                         (receipt.resource,)).fetchone()
                    if (current_checkpoint is None or current_checkpoint[1] != checkpoint.get('stream_id')
                            or current_checkpoint[0] < checkpoint.get('sequence', recovered_tail + 1)):
                        raise StratboxValueError('recovery.notification_preparation_authority_conflict')
                acknowledgement = receipt.value.get('acknowledgement')
                if isinstance(acknowledgement, Mapping) and current.execute(
                        'SELECT 1 FROM intents WHERE id=?', (acknowledgement.get('intent_id'),)).fetchone():
                    raise StratboxValueError('recovery.notification_acknowledgement_authority_conflict')
            after = page[-1]['effect_id']
    return current_path, True, before

