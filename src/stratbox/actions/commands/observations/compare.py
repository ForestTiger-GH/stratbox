"""command.observations.compare: authored command contract."""
from stratbox.actions.model import SourceBindingPolicy
from stratbox.actions.model.parameter_profiles import parameter_contracts
from stratbox.shared.errors import ErrorRef
from stratbox.actions.commands._contracts import ASSESSMENT, C, DATASET, P

DEFINITION = C(
    'command.observations.compare',
    {'before': DATASET, 'after': DATASET},
    {'changes': P('changes'), 'assessment': ASSESSMENT},
    handler='stratbox.core.commands.calculations:observations_compare',
    summary='Compare qualified observation values and return meaningful changes.',
    description='Compare qualified observation values and return meaningful changes.',
    parameters=parameter_contracts(('format', 'issue_id', 'source_id')),
    source_binding=SourceBindingPolicy(specialization_inputs=('dataset', 'view')),
    data_stages={},
    action_stage='inspect',
    direct_errors=(
        ErrorRef('qualification.operand_invalid'),
        ErrorRef('qualification.operand_scale_invalid'),
        ErrorRef('qualification.operand_period_invalid'),
        ErrorRef('qualification.operand_dimensions_invalid'),
        ErrorRef('qualification.operand_assumptions_invalid'),
        ErrorRef('qualification.operand_row_required'),
        ErrorRef('qualification.operands_invalid'),
        ErrorRef('calculation.nonfinite'),
        ErrorRef('calculation.numeric_value_required'),
        ErrorRef('codec.cyclic_value'),
        ErrorRef('codec.invalid_limits'),
        ErrorRef('codec.invalid_semantic_type'),
        ErrorRef('codec.invalid_type_schema'),
        ErrorRef('codec.ndarray_dtype_not_admitted'),
        ErrorRef('codec.structure_limit'),
        ErrorRef('comparison.duplicate_grain'),
        ErrorRef('dataframe.dtype_unsupported'),
        ErrorRef('dataframe.scalar_unsupported'),
        ErrorRef('dataframe.timezone_unsupported'),
        ErrorRef('dataset.required'),
        ErrorRef('identity.cyclic_value'),
        ErrorRef('identity.decimal_nan'),
        ErrorRef('identity.opaque_value'),
        ErrorRef('identity.structure_limit'),
    ),
)
