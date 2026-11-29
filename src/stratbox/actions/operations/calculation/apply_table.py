"""operation.calculation.apply_table: authored operation contract."""
from stratbox.actions.model import SourceBindingPolicy
from stratbox.actions.model.parameter_profiles import parameter_contracts
from stratbox.actions.model import Call, InputRef, MapCall, OutputRef
from stratbox.actions.commands._contracts import P, DATASET
from stratbox.actions.operations._builders import op

DEFINITION = op(
    'operation.calculation.apply_table',
    {'table': DATASET},
    (
        Call('partition', 'command.timeseries.partition', {'dataset': InputRef('table')}),
        MapCall(
            'apply',
            'operation.timeseries.adjust',
            OutputRef('partition', 'items'),
            item_input='series',
            output_port='adjustment',
        ),
    ),
    {'results': OutputRef('apply', 'items'), 'outcomes': OutputRef('apply', 'outcomes')},
    contracts={'results': P('calculation_batch', tuple), 'outcomes': P('unit_outcomes', tuple)},
    summary='Apply independent adjustments across a bounded table partition.',
    description='Apply independent adjustments across a bounded table partition.',
    parameters=parameter_contracts(('window', 'max_items', 'completion')),
    source_binding=SourceBindingPolicy(
        asserted_inputs=('material', 'physical', 'tables'),
        identified_inputs=('dataset', 'view'),
        specialization_inputs=('dataset', 'view'),
    ),
    direct_errors=(),
)
