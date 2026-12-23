"""Produce a technical CSV pair in memory without any persistence obligation."""
from dataclasses import replace
from stratbox.actions.model import Call, InputRef, OutputRef
from stratbox.actions.commands.dbf.export_csv import DEFINITION as CONVERT
from stratbox.actions.operations._builders import op

DEFINITION = op(
    "operation.dbf.convert",
    {"material": CONVERT.inputs["material"], "policy": replace(CONVERT.inputs["policy"], required=True)},
    (Call("convert", CONVERT.id, {"material": InputRef("material"), "policy": InputRef("policy")}),),
    {name: OutputRef("convert", name) for name in CONVERT.outputs},
    contracts=CONVERT.outputs,
    summary="Convert a DBF into its technical CSV and preservation evidence.",
    description="Return the pair in memory. Use the export operation for explicit artifact retention.",
)
