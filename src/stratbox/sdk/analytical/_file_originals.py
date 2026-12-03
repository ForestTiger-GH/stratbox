"""One ordinary plan for staged local acquisition and exact durable retention."""

from dataclasses import replace

from stratbox.actions.model import Call, GraphBody, InputRef, OperationDefinition, OutputRef
from stratbox.actions.commands.artifact.commit import DEFINITION as COMMIT
from stratbox.actions.commands.material.read import DEFINITION as READ
from stratbox.actions.operations.material.acquire_file import DEFINITION as ACQUIRE
from stratbox.shared.data.materials.attribution import IdentifiedMaterial


RETAIN_BYTES = OperationDefinition(
    'operation.analytical.retain_file',
    inputs={'location': READ.inputs['location'], 'destination': COMMIT.inputs['destination']},
    outputs=COMMIT.outputs,
    body=GraphBody((
        Call('read', READ.id, {'location': InputRef('location')}, parameters={'placement': 'staged'}),
        Call('retain', COMMIT.id, {'material': OutputRef('read', 'material'),
                                 'destination': InputRef('destination')}),
    ), {name: OutputRef('retain', name) for name in COMMIT.outputs}, required_effects=('retain',)),
    summary='Retain exact local file bytes within one bounded execution plan.',
)


RETAIN_FILE = OperationDefinition(
    'operation.analytical.receive_file',
    inputs={'locator': ACQUIRE.inputs['locator'], 'destination': COMMIT.inputs['destination']},
    outputs={'material': ACQUIRE.outputs['material'], **COMMIT.outputs},
    body=GraphBody((
        Call('acquire', ACQUIRE.id, {'locator': InputRef('locator')}, parameters={'placement': 'staged'}),
        Call('retain', COMMIT.id, {'material': OutputRef('acquire', 'material'),
                                 'destination': InputRef('destination')}),
    ), {'material': OutputRef('acquire', 'material'),
        **{name: OutputRef('retain', name) for name in COMMIT.outputs}}, required_effects=('retain',)),
    summary='Identify a delivered original and retain its exact bytes before continuing.',
)


def retained_material(result):
    """Keep the verified attribution shell while releasing its staged carrier."""
    result.require()
    if result.output('receipt').status != 'confirmed':
        raise RuntimeError('The supplied original has no confirmed retention receipt.')
    material, reference = result.output('material'), result.output('reference')
    return (replace(material, material=reference)
            if isinstance(material, IdentifiedMaterial) else reference), reference
