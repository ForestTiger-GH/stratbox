"""Cross-owner sequence and projection-cut qualification."""
from __future__ import annotations
from stratbox.shared.errors import StratboxValueError

def _validate_cut(owners):
    try:
        journal = owners['journal']['checkpoint']
        stream, floor, tail = journal['stream_id'], journal['retained_after'], journal['tail']
        checkpoints = owners['source_state']['checkpoints']
        if (not isinstance(stream, str) or not stream or type(floor) is not int
                or type(tail) is not int or not 0 <= floor <= tail
                or not isinstance(checkpoints, (tuple, list))
                or any(not isinstance(item, dict) or not {'stream_id', 'applied_through', 'coverage_complete'} <= item.keys()
                       for item in checkpoints)):
            raise StratboxValueError('recovery.manifest_identity_invalid')
    except (KeyError, TypeError):
        raise StratboxValueError('recovery.manifest_identity_invalid') from None
    selected = [item for item in checkpoints if item['stream_id'] == stream]
    if len(selected) != 1 or selected[0]['applied_through'] != tail or not selected[0]['coverage_complete']:
        raise StratboxValueError('recovery.projection_cut_incomplete')
    if any(item['stream_id'] != stream for item in checkpoints):
        raise StratboxValueError('recovery.foreign_projection_stream')
    for item in owners.get('notification_state', {}).get('subscriptions', ()):
        if item['stream_id'] != stream or not floor <= item['sequence'] <= tail:
            raise StratboxValueError('recovery.notification_replay_gap')

