"""command.timeseries.adjust: authored command contract."""
from stratbox.actions.model import SourceBindingPolicy
from stratbox.actions.model.parameter_profiles import parameter_contracts
from stratbox.shared.errors import ErrorRef
from stratbox.shared.data.timeseries import TimeSeriesAdjustment
from stratbox.shared.data.timeseries import TimeSeries
from stratbox.actions.commands._contracts import C, P

DEFINITION = C(
    'command.timeseries.adjust',
    {'series': P('timeseries', TimeSeries)},
    {'adjustment': P('adjustment', TimeSeriesAdjustment)},
    resource='calculate',
    providers=('seasonal_adjustment',),
    handler='stratbox.core.commands.timeseries:timeseries_adjust',
    summary='Estimate a seasonal adjustment through an admitted provider.',
    description='Estimate a seasonal adjustment through an admitted provider.',
    parameters=parameter_contracts(('format', 'issue_id', 'minimum_periods', 'source_id')),
    source_binding=SourceBindingPolicy(specialization_inputs=('dataset', 'view')),
    data_stages={'adjustment': 'calculation'},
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
        ErrorRef('timeseries.insufficient_history'),
        ErrorRef('timeseries.missing_values'),
        ErrorRef('timeseries.semantics_required'),
        ErrorRef('timeseries.typed_adjustment_required'),
    ),
)
