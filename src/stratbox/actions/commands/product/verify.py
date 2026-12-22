"""Verify the representation against its exact qualified view."""
from stratbox.actions.commands._contracts import C, P
from stratbox.actions.commands.product.render import DEFINITION as RENDER
from stratbox.actions.commands.view.prepare import VIEW_PARAMETERS
from stratbox.actions.model import AcceptanceContract
from stratbox.shared.data.assessment import Assessment
from stratbox.shared.errors import ErrorRef

DEFINITION = C(
    'command.product.verify',
    {'view': RENDER.inputs['view'], 'product': RENDER.outputs['product']},
    {'representation': RENDER.outputs['product'], 'assessment': P('assessment', Assessment)},
    handler='stratbox.core.commands.products:product_verify',
    parameters={**RENDER.parameters, **VIEW_PARAMETERS},
    acceptance=AcceptanceContract(coherent_outputs=('representation', 'assessment')),
    summary='Verify bytes, media type, row content, lineage and coverage against the selected view.',
    action_stage='validate',
    data_stages={'representation': 'representation', 'assessment': 'product_assessment'},
    direct_errors=(ErrorRef('qualification.authority_required'), ErrorRef('product.assessment_required')),
)
