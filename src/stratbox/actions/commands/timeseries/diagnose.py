"""command.timeseries.diagnose: authored command contract."""
from stratbox.actions.model import SourceBindingPolicy
from stratbox.actions.model.parameter_profiles import parameter_contracts
from stratbox.shared.errors import ErrorRef
from stratbox.shared.data.timeseries import TimeSeriesAdjustment
from stratbox.shared.data.timeseries import AdjustmentDiagnostics
from stratbox.actions.commands._contracts import C, P

DEFINITION = C(
    'command.timeseries.diagnose',
    {'adjustment': P('adjustment', TimeSeriesAdjustment)},
    {'diagnostics': P('diagnostics', AdjustmentDiagnostics)},
    optional_providers=('seasonal_adjustment',),
    handler='stratbox.core.commands.timeseries:timeseries_diagnose',
    summary='Qualify an adjustment using its numerical diagnostics.',
    description='Qualify an adjustment using its numerical diagnostics.',
    parameters=parameter_contracts(('format', 'issue_id', 'source_id')),
    source_binding=SourceBindingPolicy(specialization_inputs=('dataset', 'view')),
    data_stages={},
    action_stage='timeseries',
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
        ErrorRef('timeseries.adjustment_input_mismatch'),
        ErrorRef('timeseries.adjustment_invalid_values'),
        ErrorRef('timeseries.adjustment_not_admitted'),
        ErrorRef('timeseries.adjustment_semantic_mismatch'),
        ErrorRef('timeseries.diagnostics_not_admitted'),
        ErrorRef('timeseries.typed_adjustment_required'),
    ),
)
