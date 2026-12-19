"""Ordinary graph ownership for archive decoding and durable member retention."""

from dataclasses import replace

from stratbox.actions.model import Call, GraphBody, InputRef, MapCall, OperationDefinition, OutputRef, PortContract
from stratbox.actions.model.parameter_profiles import parameter_contracts
from stratbox.actions.commands.archive.unpack import DEFINITION as UNPACK
from stratbox.actions.commands.artifact.commit import DEFINITION as COMMIT


_TERMINAL = frozenset({'succeeded', 'partial', 'failed', 'unknown', 'cancelled'})

from stratbox.actions.operations._builders import operation

RETAIN_MEMBERS = operation(
    'operation.analytical.retain_archive_members',
    inputs={**UNPACK.inputs, 'destination': COMMIT.inputs['destination']},
    outputs={
        'members': PortContract('materials', tuple, outcomes=_TERMINAL),
        'outcomes': PortContract('unit_outcomes', tuple, role='diagnostic', outcomes=_TERMINAL),
        **{name: replace(UNPACK.outputs[name], outcomes=_TERMINAL)
           for name in ('inventory', 'assessment')},
    },
    parameters=parameter_contracts(('window', 'max_items', 'max_packed_bytes', 'max_unpacked_bytes')),
    body=GraphBody((
        Call('unpack', UNPACK.id, {'material': InputRef('material'), 'selection': InputRef('selection')},
             parameters={'placement': 'staged'}),
        MapCall('retain', COMMIT.id, OutputRef('unpack', 'members'), item_input='material',
                inputs={'destination': InputRef('destination')}, output_port='reference',
                completion='eligible_subset'),
    ), {'members': OutputRef('retain', 'items'), 'outcomes': OutputRef('retain', 'outcomes'),
        'inventory': OutputRef('unpack', 'inventory'), 'assessment': OutputRef('unpack', 'assessment')}),
    summary='Decode selected archive members and retain exact references within one result scope.',
)
