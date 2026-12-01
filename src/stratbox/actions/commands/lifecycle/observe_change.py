"""Commit a competent change observation through the ordinary action path."""
from stratbox.actions.commands._contracts import C, P
from stratbox.shared.data.lifecycle import ChangeObservation, ChangeRecord
from stratbox.shared.errors import ErrorRef

DEFINITION = C(
    'command.lifecycle.observe_change',
    {'change': P('change_observation', ChangeObservation)},
    {'change': P('change_record', ChangeRecord), 'receipt': P('effect_receipt')},
    handler='stratbox.core.commands.processing:lifecycle_observe_change',
    providers=('lifecycle',), effects=('lifecycle.change',),
    observes_mutable_state=True, action_stage='maintain',
    summary='Commit an exact evidenced source or rule change.',
    direct_errors=(ErrorRef('evidence.accepted_use_invalid'),
        ErrorRef('evidence.query_invalid'), ErrorRef('evidence.authority_query_invalid'),
        ErrorRef('evidence.commit_conflict'), ErrorRef('effect.evidence_binding_conflict')),
)
