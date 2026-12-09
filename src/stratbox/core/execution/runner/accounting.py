"""Logical command boundaries are charged for every admitted consumer.

Sharing saves physical work such as transport, decoding and temporary writes.
It does not waive the input or returned-value limits of a consuming run.
"""
from stratbox.core.execution.values.owned import input_materials
from stratbox.shared.data.codecs.identity import fingerprint
from stratbox.shared.data.codecs.isolation import cell_count as _cells, measure_size as _size
from stratbox.shared.data.materials.carriers import staged_references


def account_inputs(meter, inputs):
    cells_before = meter.used("cells")
    meter.charge("input_bytes", _size(inputs))
    for reference in input_materials(inputs):
        meter.charge("input_bytes", reference.identity.size)
    meter.charge("cells", _cells(inputs))
    return cells_before


def account_outputs(meter, outputs, *, cells_before, output_owner):
    output_cells = _cells(outputs)
    charged = meter.used("cells") - cells_before
    if output_cells > charged:
        meter.charge("cells", output_cells - charged, completed=True)
    # Completed representations still consume the byte boundary after a deadline.
    # Descriptor RAM and the bytes behind a staged carrier are separate resources.
    meter.charge("output_bytes", _size(outputs), completed=True)
    for reference in staged_references(outputs):
        meter.account_output(fingerprint(("returned", output_owner, reference.stage_id)),
                             reference.identity, completed=True)
