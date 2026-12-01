"""command.product.render: authored command contract."""
from stratbox.actions.model import SourceBindingPolicy
from stratbox.actions.model.parameter_profiles import parameter_contracts
from stratbox.shared.errors import ErrorRef
from stratbox.shared.data.products import View
from stratbox.shared.data.products import EncodedProduct
from stratbox.actions.commands._contracts import C, P

DEFINITION = C(
    'command.product.render',
    {'view': P('view', View)},
    {'product': P('product', EncodedProduct)},
    resource='render',
    optional_providers=('renderer',),
    handler='stratbox.core.commands.products:product_render',
    summary='Render a qualified view into the requested representation.',
    description='Render a qualified view into the requested representation.',
    parameters=parameter_contracts(('format', 'issue_id', 'source_id')),
    source_binding=SourceBindingPolicy(
        asserted_inputs=('physical', 'tables'),
        identified_inputs=('dataset', 'view'),
        identified_outputs=('dataset',),
        specialization_inputs=('dataset', 'view'),
    ),
    qualification_producers=frozenset({'artifact_representation'}),
    data_stages={'product': 'representation'},
    action_stage='render',
    direct_errors=(
        ErrorRef('codec.cyclic_value'),
        ErrorRef('codec.invalid_limits'),
        ErrorRef('codec.structure_limit'),
        ErrorRef('product.assessment_required'),
    ),
)
