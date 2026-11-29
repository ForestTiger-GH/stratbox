"""command.source.state.read: authored command contract."""
from stratbox.actions.model import SourceBindingPolicy
from stratbox.actions.model.parameter_profiles import parameter_contracts
from stratbox.shared.errors import ErrorRef
from stratbox.actions.commands._contracts import C, P, SourceStateSnapshot, StateProjectionCheckpoint

DEFINITION = C(
    'command.source.state.read',
    {
        'keys': P('source_state_keys', tuple),
        'stream_id': P('journal_stream', str),
        'minimum_applied_through': P('journal_horizon', int, required=False),
        'after': P('state_cursor', required=False),
    },
    {
        'state': P('source_state', SourceStateSnapshot),
        'checkpoint': P('state_checkpoint', StateProjectionCheckpoint),
    },
    resource='storage_read',
    providers=('source_state',),
    observes_mutable_state=True,
    handler='stratbox.core.commands.processing:source_state_read',
    summary='Read source-state evidence through a precise journal horizon.',
    description='Read source-state evidence through a precise journal horizon.',
    parameters=parameter_contracts(
        ('format', 'issue_id', 'keys', 'limit', 'minimum_applied_through', 'source_id', 'stream_id', 'view'),
    ),
    source_binding=SourceBindingPolicy(specialization_inputs=('dataset', 'view')),
    data_stages={},
    action_stage='locate',
    direct_errors=(ErrorRef('source_state.explicit_keys_and_stream_required'),),
)
