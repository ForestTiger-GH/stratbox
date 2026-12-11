"""command.dataset.ingest: authored command contract."""
from stratbox.actions.model import AccessRequirement, SourceBindingPolicy
from stratbox.actions.model.parameter_profiles import parameter_contracts
from stratbox.shared.errors import ErrorRef
from stratbox.shared.data.datasets.models import SnapshotRef
from stratbox.actions.commands._contracts import C, DATASET, P

DEFINITION = C(
    'command.dataset.ingest',
    {'dataset': DATASET, 'destination': P('destination', required=False)},
    {'reference': P('snapshot', SnapshotRef), 'receipt': P('receipt', required=False)},
    resource='storage_write',
    effects=('dataset.write',),
    providers=('dataset_writer',),
    access_requirements=(AccessRequirement('dataset_writer', 'storage_scope', input_name='destination'),),
    handler='stratbox.core.commands.datasets:dataset_ingest',
    summary='Persist a dataset through its selected writer and return a receipt.',
    description='Persist a dataset through its selected writer and return a receipt.',
    parameters=parameter_contracts(('destination', 'format', 'issue_id', 'source_id')),
    source_binding=SourceBindingPolicy(specialization_inputs=('dataset', 'view')),
    qualification_producers=frozenset({'artifact_representation'}),
    data_stages={'reference': 'retained'},
    action_stage='retain',
    direct_errors=(
        ErrorRef('codec.cyclic_value'),
        ErrorRef('codec.invalid_limits'),
        ErrorRef('codec.invalid_semantic_type'),
        ErrorRef('codec.invalid_type_schema'),
        ErrorRef('codec.ndarray_dtype_not_admitted'),
        ErrorRef('codec.structure_limit'),
        ErrorRef('dataframe.dtype_unsupported'),
        ErrorRef('dataframe.scalar_unsupported'),
        ErrorRef('dataframe.timezone_unsupported'),
        ErrorRef('dataset.provider_scope_required'),
        ErrorRef('dataset.required'),
        ErrorRef('dataset.unknown'),
        ErrorRef('identity.cyclic_value'),
        ErrorRef('identity.decimal_nan'),
        ErrorRef('identity.opaque_value'),
        ErrorRef('identity.structure_limit'),
    ),
)
