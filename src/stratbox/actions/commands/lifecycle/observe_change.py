"""Commit a competent change observation through the ordinary action path."""
from stratbox.actions.model import AccessRequirement
from stratbox.actions.commands._contracts import C, P
from stratbox.shared.data.lifecycle import ChangeObservation, ChangeRecord
from stratbox.shared.errors import ErrorRef

DEFINITION = C(
    'command.lifecycle.observe_change',
    {'change': P('change_observation', ChangeObservation)},
    {'change': P('change_record', ChangeRecord), 'receipt': P('effect_receipt')},
    handler='stratbox.core.commands.processing:lifecycle_observe_change',
    providers=('lifecycle',), effects=('lifecycle.change',),
    access_requirements=(AccessRequirement('lifecycle', 'storage_scope'),
        AccessRequirement('lifecycle', 'resolve_change', input_name='change')),
    observes_mutable_state=True, action_stage='maintain',
    summary='Commit an exact evidenced source, rule or scientific result relation.',
    direct_errors=(ErrorRef('evidence.accepted_use_invalid'),
        ErrorRef('evidence.query_invalid'), ErrorRef('evidence.authority_query_invalid'),
        ErrorRef('evidence.commit_conflict'), ErrorRef('evidence.scan_limit'),
        ErrorRef('evidence.relation_index_unavailable'), ErrorRef('evidence.relation_scope_unproven'),
        ErrorRef('evidence.relation_clock_unproven'), ErrorRef('effect.evidence_binding_conflict')),
)
