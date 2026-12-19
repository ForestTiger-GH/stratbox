"""operation.product.retain: authored operation contract."""
from stratbox.actions.model import SourceBindingPolicy
from stratbox.actions.model.parameter_profiles import parameter_contracts
from dataclasses import replace
from stratbox.actions.model import Call, InputRef, MethodRef, OutputRef
from stratbox.actions.commands._contracts import P, DATASET
from stratbox.actions.operations._builders import op
from stratbox.actions.commands.artifact.commit import DEFINITION as COMMAND_ARTIFACT_COMMIT
from stratbox.actions.commands.product.render import DEFINITION as COMMAND_PRODUCT_RENDER

DEFINITION = op(
    'operation.product.retain',
    {
        **{'dataset': replace(DATASET, required=False), 'destination': P('destination', required=False)},
        'view': P('view', required=False),
        'product': replace(COMMAND_PRODUCT_RENDER.outputs['product'], required=False),
        'reference': replace(COMMAND_ARTIFACT_COMMIT.outputs['reference'], required=False),
        'named_destination': P('destination', required=False),
        'expected_destination': P('byte_identity', required=False),
    },
    (
        Call('view', 'command.view.prepare', {'dataset': InputRef('dataset')}),
        Call('render', 'command.product.render', {'view': OutputRef('view', 'view')}),
        Call(
            'save',
            'command.artifact.commit',
            {'material': OutputRef('render', 'product'), 'destination': InputRef('destination')},
        ),
    ),
    {'product': OutputRef('render', 'product'), 'reference': OutputRef('save', 'reference')},
    effects=('save',),
    entrances={'view': OutputRef('view', 'view'), 'product': OutputRef('render', 'product'),
        'reference': OutputRef('save', 'reference')},
    recipe=MethodRef('stratbox.actions.operations.wiki.product._recipe:product'),
    contracts={
        **{
            'product': replace(COMMAND_PRODUCT_RENDER.outputs['product'], required=False),
            'reference': COMMAND_ARTIFACT_COMMIT.outputs['reference'],
        },
        'delivery_receipt': P('receipt', required=False),
    },
    summary='Prepare, render and retain a product, with optional requested delivery.',
    description='Prepare, render and retain a product, with optional requested delivery.',
    parameters=parameter_contracts(()),
    possible_calls=frozenset(
        (
            'command.artifact.commit',
            'command.artifact.materialize',
            'command.product.render',
            'command.view.prepare',
        ),
    ),
    source_binding=SourceBindingPolicy(
        asserted_inputs=('material', 'physical', 'tables'),
        identified_inputs=('dataset', 'view'),
        specialization_inputs=('dataset', 'view'),
    ),
    recipe_bounds={'graph_nodes': 64},
    direct_errors=(),
)
