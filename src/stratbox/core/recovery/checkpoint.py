"""Cross-owner sequence and projection-cut qualification."""
from __future__ import annotations
from stratbox.shared.errors import StratboxValueError

def _validate_cut(owners):
    journal = owners['journal']['checkpoint']
    stream, floor, tail = journal['stream_id'], journal['retained_after'], journal['tail']
    checkpoints = owners['source_state']['checkpoints']
    selected = [item for item in checkpoints if item['stream_id'] == stream]
    if len(selected) != 1 or selected[0]['applied_through'] != tail or not selected[0]['coverage_complete']:
        raise StratboxValueError('recovery.projection_cut_incomplete')
    if any(item['stream_id'] != stream for item in checkpoints):
        raise StratboxValueError('recovery.foreign_projection_stream')
    for item in owners.get('notification_state', {}).get('subscriptions', ()):
        if item['stream_id'] != stream or not floor <= item['sequence'] <= tail:
            raise StratboxValueError('recovery.notification_replay_gap')

