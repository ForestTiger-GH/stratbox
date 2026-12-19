"""Native calendar aggregation for direct use and composition in plans."""
from stratbox.actions.commands.timeseries.aggregate import DEFINITION as AGGREGATE
from stratbox.actions.model import Call, InputRef, OutputRef, SourceBindingPolicy
from stratbox.actions.model.parameter_profiles import parameter_contracts
from stratbox.actions.operations._builders import op

DEFINITION = op(
    'operation.timeseries.aggregate', AGGREGATE.inputs,
    (Call('convert', AGGREGATE.id, {key: InputRef(key) for key in AGGREGATE.inputs}),),
    {key: OutputRef('convert', key) for key in AGGREGATE.outputs}, contracts=AGGREGATE.outputs,
    summary='Aggregate a typed series with explicit period evidence.',
    description='Roll up monthly or quarterly observations without treating missing values as zero.',
    parameters=parameter_contracts(()), source_binding=SourceBindingPolicy(), direct_errors=(),
)
