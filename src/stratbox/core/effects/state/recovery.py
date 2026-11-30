"""Verify and retain this owner's exact surviving checkpoint authority."""
from __future__ import annotations
from stratbox.shared.errors import StratboxValueError
from pathlib import Path
import tempfile
from stratbox.core.storage.checkpoints import read_json as _read_json

def verified_checkpoint(package, manifest, cleanup, limits, *, admitted_types=None):
    """Prefer surviving exact ledger authority, with immutable overlap checks."""
    from stratbox.core.effects.state import FileEffectState
    from stratbox.core.effects.evidence import same_effect_intent, valid_intent_update
    saved_path = package / 'effects'
    saved = FileEffectState.checkpoint_view(saved_path, admitted_types=admitted_types)
    owner = manifest['owners']['effect_state']
    database = Path(owner['database'])
    if not database.is_file():
        return saved_path, False
    if database.name != 'effects.sqlite':
        raise StratboxValueError('recovery.effect_owner_location_invalid')
    config = _read_json(saved_path / 'checkpoint.json', 65536)
    live = FileEffectState(database.parent, archive_directory=owner['archive_directory'],
        admitted_types=admitted_types, max_receipt_bytes=config['max_receipt_bytes'],
        max_hot_receipts=config['max_hot_receipts'], max_hot_bytes=config['max_hot_bytes'])
    if live.scope_id != saved.scope_id:
        raise StratboxValueError('recovery.effect_owner_scope_conflict')
    before = dict(live.recovery_metadata())
    temporary = Path(cleanup.enter_context(tempfile.TemporaryDirectory(prefix='stratbox-effect-authority-')))
    current_path = temporary / 'checkpoint'
    live.export_checkpoint(current_path, max_bytes=limits.max_bytes, max_files=limits.max_files,
        max_file_bytes=limits.max_file_bytes)
    if dict(live.recovery_metadata()) != before:
        raise StratboxValueError('recovery.effect_owner_changed_during_capture')
    current = FileEffectState.checkpoint_view(current_path, admitted_types=admitted_types)
    after = ''
    while page := saved.page(after=after, limit=256):
        for item in page:
            previous = saved.get(item['effect_id'])
            latest = current.get(item['effect_id'])
            if (latest is None or (latest.kind, latest.resource) != (previous.kind, previous.resource)
                    or latest.revision < previous.revision):
                raise StratboxValueError('recovery.effect_authority_regressed')
            if previous.status == 'confirmed':
                if latest != previous:
                    raise StratboxValueError('recovery.confirmed_effect_conflict')
            elif previous.status == 'unknown':
                if (latest.claim_id != previous.claim_id or not valid_intent_update(previous.intent, latest.intent)):
                    raise StratboxValueError('recovery.unknown_effect_conflict')
            elif not same_effect_intent(previous.intent, latest.intent):
                raise StratboxValueError('recovery.effect_intent_conflict')
        after = page[-1]['effect_id']
    return current_path, True

