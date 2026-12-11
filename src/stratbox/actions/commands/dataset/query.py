"""command.dataset.query: authored command contract."""
from stratbox.actions.model import AccessRequirement, SourceBindingPolicy
from stratbox.actions.model.parameter_profiles import parameter_contracts
from stratbox.shared.errors import ErrorRef
from stratbox.shared.data.datasets.models import SnapshotRef
from stratbox.actions.commands._contracts import C, DATASET, P

DEFINITION = C(
    'command.dataset.query',
    {'reference': P('snapshot', SnapshotRef), 'query': P('query', required=False)},
    {'observations': DATASET},
    resource='storage_read',
    providers=('dataset_reader',),
    access_requirements=(AccessRequirement('dataset_reader', 'query', input_name='reference'),),
    handler='stratbox.core.commands.datasets:dataset_query',
    summary='Read selected observations from a retained dataset snapshot.',
    description='Read selected observations from a retained dataset snapshot.',
    parameters=parameter_contracts(('format', 'issue_id', 'source_id')),
    source_binding=SourceBindingPolicy(specialization_inputs=('dataset', 'view')),
    data_stages={},
    action_stage='acquire',
    direct_errors=(ErrorRef('dataset.required'),),
)
