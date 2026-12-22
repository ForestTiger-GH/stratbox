"""Selected additions without requiring a fully comparable observation."""
from dataclasses import replace

from stratbox.actions.commands.observations.align import DEFINITION as ALIGN
from stratbox.actions.commands._contracts import C
from stratbox.actions.model import AcceptanceContract
from stratbox.shared.data.datasets.statistical import StatisticalTable


OUTPUTS = {key: replace(port, required=True) for key, port in ALIGN.outputs.items()}
OUTPUTS['dataset'] = replace(OUTPUTS['dataset'], value_type=(StatisticalTable, tuple))
DEFINITION = C(
    'command.observations.standardise', ALIGN.inputs, OUTPUTS,
    handler='stratbox.core.commands.observations:standardise', specialize=True,
    parameters=ALIGN.parameters, source_binding=ALIGN.source_binding, action_stage='align',
    acceptance=AcceptanceContract(coherent_outputs=tuple(OUTPUTS)),
    summary='Evaluate a declared subset of statistical properties on a verified native basis.',
    direct_errors=ALIGN.direct_errors,
)
