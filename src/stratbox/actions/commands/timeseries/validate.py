"""command.timeseries.validate: authored command contract."""
from stratbox.actions.model import SourceBindingPolicy
from stratbox.actions.model.parameter_profiles import parameter_contracts
from stratbox.shared.errors import ErrorRef
from stratbox.shared.data.timeseries import TimeSeries
from stratbox.shared.data.assessment import Assessment
from stratbox.actions.commands._contracts import C, P

DEFINITION = C(
    'command.timeseries.validate',
    {'series': P('timeseries', TimeSeries)},
    {'assessment': P('assessment', Assessment)},
    handler='stratbox.core.commands.timeseries:timeseries_validate',
    summary='Check the period coverage and fitness of a numerical series.',
    description='Check the period coverage and fitness of a numerical series.',
    parameters=parameter_contracts(('format', 'issue_id', 'minimum_periods', 'source_id')),
    source_binding=SourceBindingPolicy(specialization_inputs=('dataset', 'view')),
    data_stages={},
    action_stage='timeseries',
    direct_errors=(
        ErrorRef('timeseries.insufficient_history'),
        ErrorRef('timeseries.missing_values'),
        ErrorRef('timeseries.semantics_required'),
    ),
)
