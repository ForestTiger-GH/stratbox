"""Verify and retain this owner's exact surviving checkpoint authority."""
from __future__ import annotations
from stratbox.shared.errors import StratboxValueError
from contextlib import closing
import json
from pathlib import Path
import sqlite3
import tempfile
from stratbox.shared.data.codecs.portable import restore_tree
from stratbox.shared.data.codecs.identity import fingerprint
from stratbox.core.storage.checkpoints import metadata as _metadata

from stratbox.core.notifications.snapshot import open_snapshot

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
    # Compare overlapping history only. The coordinated verifier checks the
    # selected snapshot against the merged journal before writer transfer.
    with open_snapshot(saved_path) as saved, open_snapshot(current_path) as current:
        for subscription, policy, cursor, stream, initial in saved.subscriptions():
            latest = current.subscription(subscription)
            if (latest is None or (latest[0], latest[2], latest[3]) != (policy, stream, initial)
                    or latest[1] < cursor):
                raise StratboxValueError('recovery.notification_subscription_regressed')
        for subscription, sequence, identity, selected in saved.positions():
            latest = current.position(subscription, sequence)
            if latest is not None and latest != (identity, selected):
                raise StratboxValueError('recovery.notification_consumption_conflict')
        for intent_id, subscription, sequence, payload in saved.intents():
            latest = current.intent(intent_id)
            if latest is not None:
                if latest != (subscription, sequence, payload):
                    raise StratboxValueError('recovery.notification_intent_conflict')
            else:
                receipt = effects.get(intent_id)
                if (receipt is None or receipt.kind != 'notification.deliver' or receipt.status != 'confirmed'
                        or fingerprint(receipt.intent) != fingerprint(restore_tree(json.loads(payload)))):
                    raise StratboxValueError('recovery.notification_delivery_authority_missing')
    return current_path, True, before
