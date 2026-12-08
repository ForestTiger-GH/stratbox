"""command.request.prepare: authored command contract."""
from stratbox.actions.model import ReuseContract, SourceBindingPolicy
from stratbox.actions.model.parameter_profiles import parameter_contracts
from stratbox.shared.errors import ErrorRef
from stratbox.shared.data.materials.acquisition import RequestSpec
from stratbox.shared.data.publications import AssetSelection
from stratbox.actions.commands._contracts import C, P

DEFINITION = C(
    'command.request.prepare',
    {
        'locator': P('locator', required=False),
        'query': P('query', required=False),
        'selection': P('selection', AssetSelection, required=False),
    },
    {'request': P('request', RequestSpec)},
    handler='stratbox.core.commands.materials:request_prepare',
    reuse=ReuseContract(),  # The request carries the current run's observation ID.
    summary='Prepare a bounded acquisition request from a locator and source selection.',
    description='Prepare a bounded acquisition request from a locator and source selection.',
    parameters=parameter_contracts(
        ('asset_id', 'format', 'issue_id', 'max_bytes', 'method', 'mode', 'role', 'source_id', 'timeout', 'url'),
    ),
    source_binding=SourceBindingPolicy(specialization_inputs=('dataset', 'view')),
    data_stages={},
    action_stage='locate',
    direct_errors=(
        ErrorRef('codec.cyclic_value'),
        ErrorRef('codec.invalid_limits'),
        ErrorRef('codec.structure_limit'),
        ErrorRef('request.ambiguous_body'),
        ErrorRef('request.invalid'),
        ErrorRef('request.locator_required'),
    ),
)
