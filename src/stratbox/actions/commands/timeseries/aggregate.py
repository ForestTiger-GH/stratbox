"""Calendar conversion of one homogeneous numerical series."""
from stratbox.actions.commands._contracts import C, P
from stratbox.actions.model import SourceBindingPolicy
from stratbox.actions.model.parameter_profiles import parameter_contracts
from stratbox.shared.data.assessment import Assessment
from stratbox.shared.data.period_conversion import PeriodConversion
from stratbox.shared.data.timeseries import TimeSeries
from stratbox.shared.errors import ErrorRef

DEFINITION = C(
    'command.timeseries.aggregate',
    {'series': P('timeseries', TimeSeries), 'conversion': P('period_conversion', PeriodConversion)},
    {'series': P('timeseries', TimeSeries), 'periods': P('period_evidence', tuple),
     'assessment': P('assessment', Assessment)},
    handler='stratbox.core.commands.timeseries:timeseries_aggregate',
    summary='Convert a series to closed calendar periods.',
    description='Apply the declared measure rule and retain required and missing operand dates.',
    parameters=parameter_contracts(()), source_binding=SourceBindingPolicy(),
    data_stages={'series': 'calculation', 'periods': 'calculation'}, action_stage='calculate',
    direct_errors=(ErrorRef('timeseries.semantics_required'), ErrorRef('timeseries.invalid_periods'),
                   ErrorRef('timeseries.insufficient_history')),
)
