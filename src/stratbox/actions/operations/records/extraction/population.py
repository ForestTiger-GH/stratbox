"""One release owns two inseparable, independently readable CSV members."""
from stratbox.actions.commands._contracts import MATERIAL
from stratbox.actions.commands.rosstat.population import DEFINITION as ENCODE
from stratbox.actions.model import Call, InputRef, OutputRef, SourceBindingPolicy
from stratbox.actions.model.parameter_profiles import parameter_contracts
from stratbox.actions.operations._builders import op

DEFINITION = op(
    "operation.rosstat.population.extract", {"material": MATERIAL, "issue": ENCODE.inputs["issue"]},
    (Call("inspect", "command.material.inspect", {"material": InputRef("material")}),
     Call("identify", "command.material.identify",
          {"material": InputRef("material"), "inspection": OutputRef("inspect", "inspection")}),
     Call("encode", ENCODE.id, {"material": OutputRef("identify", "material"), "issue": InputRef("issue")})),
    {key: OutputRef("encode", key) for key in ENCODE.outputs}, contracts=ENCODE.outputs,
    checks=("identify", "encode"),
    summary="Extract region and municipality records from one annual release.",
    description="Check edition, evidence and coverage before returning both named members.",
    parameters=parameter_contracts(("format", "issue_id")),
    source_binding=SourceBindingPolicy(asserted_inputs=("material",)), direct_errors=(),
)
