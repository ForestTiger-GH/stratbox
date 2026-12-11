"""command.material.list: authored command contract."""
from stratbox.actions.model import AccessRequirement, SourceBindingPolicy
from stratbox.actions.model.parameter_profiles import parameter_contracts
from stratbox.shared.errors import ErrorRef
from stratbox.actions.commands._contracts import C, P

DEFINITION = C(
    'command.material.list',
    {'location': P('location'), 'query': P('query', required=False)},
    {'inventory': P('inventory', tuple)},
    resource='storage_read',
    providers=('filestore',),
    access_requirements=(
        AccessRequirement('filestore', 'enumerate', input_name='location'),
        AccessRequirement('filestore', 'stat', required=False, input_name='location'),
    ),
    observes_mutable_state=True,
    handler='stratbox.core.commands.materials:material_list',
    summary='List material candidates from a caller-selected storage location.',
    description='List material candidates from a caller-selected storage location.',
    parameters=parameter_contracts(('format', 'issue_id', 'max_items', 'source_id')),
    source_binding=SourceBindingPolicy(specialization_inputs=('dataset', 'view')),
    data_stages={},
    action_stage='locate',
    direct_errors=(ErrorRef('storage.inventory_limit'), ErrorRef('storage.list_protocol')),
)
