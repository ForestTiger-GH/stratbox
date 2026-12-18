"""One release owns two inseparable, independently readable CSV members."""
from stratbox.actions.commands.rosstat.population import DEFINITION as ENCODE
from stratbox.actions.model import Call, InputRef, OutputRef, SourceBindingPolicy
from stratbox.actions.model.parameter_profiles import parameter_contracts
from stratbox.actions.operations._builders import op

DEFINITION = op(
    "operation.rosstat.population.extract", ENCODE.inputs,
    (Call("encode", ENCODE.id, {key: InputRef(key) for key in ENCODE.inputs}),),
    {key: OutputRef("encode", key) for key in ENCODE.outputs}, contracts=ENCODE.outputs,
    summary="Extract region and municipality records from one annual release.",
    description="Check edition, evidence and coverage before returning both named members.",
    parameters=parameter_contracts(("format", "issue_id")),
    source_binding=SourceBindingPolicy(asserted_inputs=("material",)), direct_errors=(),
)
