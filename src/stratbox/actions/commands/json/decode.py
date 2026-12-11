"""command.json.decode: authored command contract."""
from stratbox.actions.model import ReuseContract, SourceBindingPolicy, WorkDependency
from stratbox.actions.model.parameter_profiles import parameter_contracts
from stratbox.shared.errors import ErrorRef
from stratbox.shared.data.physical import JsonEvidence
from stratbox.actions.commands._contracts import C, P, READABLE, RETAINED_FILE_ACCESS

from stratbox.actions.model.binding import LogicalOutputPolicy

DEFINITION = C(
    'command.json.decode',
    {'material': READABLE},
    {'physical': P('physical', JsonEvidence)},
    resource='parse',
    optional_providers=('filestore',),
    access_requirements=RETAINED_FILE_ACCESS,
    handler='stratbox.core.commands.decoding:json_decode',
    reuse=ReuseContract.deterministic_work(completed=True),
    work_dependencies=(WorkDependency('json_parser', 'revision', 'stratbox.json.lossless.v2'),),
    summary='Decode JSON values with their exact physical source.',
    description='Decode JSON values with their exact physical source.',
    parameters=parameter_contracts(('format', 'issue_id', 'max_bytes', 'max_materialized_bytes',
        'max_nesting', 'max_nodes', 'max_number_chars', 'source_id')),
    source_binding=SourceBindingPolicy(specialization_inputs=('dataset', 'view')),
    data_stages={'physical': 'physical'},
    action_stage='decode',
    logical_output=LogicalOutputPolicy('material_binding', 'material', ('physical',), ignore_target=True,
        neutral_parameters=('source_id', 'series_id', 'issue_id', 'asset_id', 'issue', 'as_of', 'target')),
    direct_errors=(
        ErrorRef('json.encoding_invalid'),
        ErrorRef('json.invalid_document'),
        ErrorRef('codec.cyclic_value'),
        ErrorRef('codec.invalid_limits'),
        ErrorRef('codec.structure_limit'),
        ErrorRef('json.duplicate_key'),
        ErrorRef('json.nonfinite'),
        ErrorRef('json.number_limit'),
        ErrorRef('json.structure_limit'),
        ErrorRef('material.acquisition_evidence_required'),
        ErrorRef('material.buffered_required'),
        ErrorRef('material.byte_identity_required'),
        ErrorRef('material.bytes_required'),
        ErrorRef('material.decoded_identity_mismatch'),
        ErrorRef('material.identity_mismatch'),
        ErrorRef('material.materialization_limit'),
        ErrorRef('material.readable_carrier_required'),
        ErrorRef('material.reader_context_required'),
        ErrorRef('material.wrapper_cycle'),
        ErrorRef('material.wrapper_depth_limit'),
        ErrorRef('material.wrapper_links_limit'),
        ErrorRef('material.wrapper_limit_invalid'),
        ErrorRef('source.claim_required'),
        ErrorRef('source.context_conflict'),
        ErrorRef('source.typed_uses_required'),
    ),
)
