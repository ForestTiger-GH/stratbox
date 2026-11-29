"""command.calculate.flow: authored command contract."""
from stratbox.actions.model import SourceBindingPolicy
from stratbox.actions.model.parameter_profiles import parameter_contracts
from stratbox.shared.errors import ErrorRef
from stratbox.shared.data.datasets.models import DerivedDataset
from stratbox.actions.commands._contracts import C, DATASET, P

DEFINITION = C(
    'command.calculate.flow',
    {'observations': DATASET},
    {'dataset': P('dataset', DerivedDataset)},
    resource='calculate',
    handler='stratbox.core.commands.calculations:calculate_flow',
    summary='Derive periodic flows from compatible accumulated observations.',
    description='Derive periodic flows from compatible accumulated observations.',
    parameters=parameter_contracts(('format', 'issue_id', 'source_id')),
    source_binding=SourceBindingPolicy(specialization_inputs=('dataset', 'view')),
    data_stages={'dataset': 'calculation'},
    action_stage='calculate',
    direct_errors=(
        ErrorRef('calculation.cumulative_flow_required'),
        ErrorRef('calculation.explicit_flow_period_required'),
        ErrorRef('calculation.flow_frequency_unsupported'),
        ErrorRef('calculation.flow_period_invalid'),
        ErrorRef('calculation.nonfinite'),
        ErrorRef('calculation.numeric_value_required'),
        ErrorRef('calculation.preceding_ytd_required'),
        ErrorRef('calculation.ytd_period_gap'),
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
    ),
)
