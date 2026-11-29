"""command.processing.assess: authored command contract."""
from stratbox.actions.model import SourceBindingPolicy
from stratbox.actions.model.parameter_profiles import parameter_contracts
from stratbox.shared.errors import ErrorRef
from stratbox.actions.commands._contracts import C, Mapping, P, ProcessingAssessment, ProcessingBasis, ProcessingGoal, ProcessingPolicy, SourceObservation, SourceStateSnapshot, datetime

DEFINITION = C(
    'command.processing.assess',
    {
        'goal': P('processing_goal', (ProcessingGoal, Mapping)),
        'state': P('source_state', SourceStateSnapshot),
        'evaluation_time': P('evaluation_time', datetime),
        'candidate': P('candidate', SourceObservation, required=False),
        'basis': P('processing_basis', (ProcessingBasis, Mapping), required=False),
        'policy': P('processing_policy', (ProcessingPolicy, Mapping), required=False),
        'observation_cutoff': P('observation_cutoff', datetime, required=False),
    },
    {
        'assessment': P('processing_assessment', ProcessingAssessment),
        'decisions': P('processing_decisions', tuple),
    },
    handler='stratbox.core.commands.processing:processing_assess',
    summary='Assess required processing from a stated goal and observed source state.',
    description='Assess required processing from a stated goal and observed source state.',
    parameters=parameter_contracts(('format', 'issue_id', 'source_id')),
    source_binding=SourceBindingPolicy(specialization_inputs=('dataset', 'view')),
    data_stages={},
    action_stage='processing',
    direct_errors=(
        ErrorRef('codec.cyclic_value'),
        ErrorRef('codec.invalid_limits'),
        ErrorRef('codec.invalid_semantic_type'),
        ErrorRef('codec.invalid_type_schema'),
        ErrorRef('codec.ndarray_dtype_not_admitted'),
        ErrorRef('codec.structure_limit'),
        ErrorRef('dataframe.dtype_unsupported'),
        ErrorRef('dataframe.scalar_unsupported'),
        ErrorRef('dataframe.timezone_unsupported'),
        ErrorRef('identity.cyclic_value'),
        ErrorRef('identity.decimal_nan'),
        ErrorRef('identity.opaque_value'),
        ErrorRef('identity.structure_limit'),
        ErrorRef('processing.action_invalid'),
        ErrorRef('processing.availability_required'),
        ErrorRef('processing.aware_time_required'),
        ErrorRef('processing.basis_invalid'),
        ErrorRef('processing.evaluation_time_required'),
        ErrorRef('processing.freshness_invalid'),
        ErrorRef('processing.future_availability'),
        ErrorRef('processing.future_observation_cutoff'),
        ErrorRef('processing.invalid_members'),
        ErrorRef('processing.observation_scope_conflict'),
        ErrorRef('processing.policy_conflict'),
        ErrorRef('processing.source_observation_required'),
        ErrorRef('processing.state_snapshot_required'),
        ErrorRef('processing.typed_input_required'),
    ),
)
