"""operation.timeseries.adjust: authored operation contract."""
from stratbox.actions.model import SourceBindingPolicy
from stratbox.actions.model.parameter_profiles import parameter_contracts
from stratbox.actions.model import Call, InputRef, OutputRef
from stratbox.actions.operations._builders import op
from stratbox.actions.commands.timeseries.adjust import DEFINITION as COMMAND_TIMESERIES_ADJUST
from stratbox.actions.commands.timeseries.diagnose import DEFINITION as COMMAND_TIMESERIES_DIAGNOSE

DEFINITION = op(
    'operation.timeseries.adjust',
    {'series': COMMAND_TIMESERIES_ADJUST.inputs['series']},
    (
        Call('validate', 'command.timeseries.validate', {'series': InputRef('series')}),
        Call('estimate', 'command.timeseries.adjust', {'series': InputRef('series')}, depends_on=('validate',)),
        Call('diagnose', 'command.timeseries.diagnose', {'adjustment': OutputRef('estimate', 'adjustment')}),
    ),
    {'adjustment': OutputRef('estimate', 'adjustment'), 'diagnostics': OutputRef('diagnose', 'diagnostics')},
    checks=('validate', 'diagnose'),
    contracts={
        'adjustment': COMMAND_TIMESERIES_ADJUST.outputs['adjustment'],
        'diagnostics': COMMAND_TIMESERIES_DIAGNOSE.outputs['diagnostics'],
    },
    summary='Validate, estimate and diagnose a seasonal adjustment.',
    description='Validate, estimate and diagnose a seasonal adjustment.',
    parameters=parameter_contracts(()),
    source_binding=SourceBindingPolicy(
        asserted_inputs=('material', 'physical', 'tables'),
        identified_inputs=('dataset', 'view'),
        specialization_inputs=('dataset', 'view'),
    ),
    direct_errors=(),
)
