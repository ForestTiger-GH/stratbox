"""Pure recipes owned by the adjacent action family."""
from stratbox.shared.errors import StratboxValueError
from dataclasses import replace
from stratbox.actions.commands._contracts import P
from stratbox.actions.model import Call, GraphBody, InputRef, OutputRef
from stratbox.actions.operations._publication import _named
from stratbox.actions.commands.product.render import DEFINITION as COMMAND_PRODUCT_RENDER
from stratbox.actions.commands.artifact.commit import DEFINITION as COMMAND_ARTIFACT_COMMIT


def product(definition, values, parameters, record, catalog=None):
    if 'reference' in values:
        definition = replace(definition, inputs={'reference': COMMAND_ARTIFACT_COMMIT.outputs['reference'], 'named_destination': P('destination'), 'expected_destination': P('byte_identity', required=False)}, entrances={}, outputs={'reference': COMMAND_ARTIFACT_COMMIT.outputs['reference']}, body=GraphBody((), {'reference': InputRef('reference')}))
        if 'named_destination' not in values:
            raise StratboxValueError('publication.named_destination_required')
        return _named(definition, values, reference=InputRef('reference'))
    entrances = {**definition.entrances, 'product': OutputRef('render', 'product')}
    inputs = {**definition.inputs, 'product': replace(COMMAND_PRODUCT_RENDER.outputs['product'], required=False)}
    definition = replace(definition, inputs=inputs, entrances=entrances)
    return _named(definition, values, reference=OutputRef('save', 'reference'))
