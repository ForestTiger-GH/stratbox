"""command.dbf.decode: authored command contract."""
from stratbox.actions.model import ReuseContract, SourceBindingPolicy
from stratbox.actions.model.parameter_profiles import parameter_contracts
from stratbox.shared.errors import ErrorRef
from stratbox.shared.data.dbf import DbfEvidence
from stratbox.actions.commands._contracts import C, DBFPreservationPolicy, P, READABLE, RETAINED_FILE_ACCESS

from stratbox.actions.model.binding import LogicalOutputPolicy

DEFINITION = C(
    'command.dbf.decode',
    {'material': READABLE, 'policy': P('dbf_policy', DBFPreservationPolicy, required=False)},
    {'physical': P('physical', DbfEvidence)},
    resource='parse',
    optional_providers=('filestore',),
    access_requirements=RETAINED_FILE_ACCESS,
    handler='stratbox.core.commands.decoding:dbf_decode',
    reuse=ReuseContract(),  # Encoding overrides read the material's source and member metadata.
    summary='Decode DBF records according to an explicit preservation policy.',
    description='Decode DBF records according to an explicit preservation policy.',
    parameters=parameter_contracts(
        ('encoding', 'encoding_basis', 'format', 'issue_id', 'max_cells', 'max_records', 'policy', 'source_id'),
    ),
    source_binding=SourceBindingPolicy(specialization_inputs=('dataset', 'view')),
    data_stages={'physical': 'physical'},
    action_stage='decode',
    logical_output=LogicalOutputPolicy('material_binding', 'material', ('physical',), ignore_target=True,
        neutral_parameters=('source_id', 'series_id', 'issue_id', 'asset_id', 'issue', 'as_of', 'target')),
    direct_errors=(
        ErrorRef('codec.invalid_semantic_type'),
        ErrorRef('codec.invalid_type_schema'),
        ErrorRef('codec.ndarray_dtype_not_admitted'),
        ErrorRef('dataframe.dtype_unsupported'),
        ErrorRef('dataframe.scalar_unsupported'),
        ErrorRef('dataframe.timezone_unsupported'),
        ErrorRef('dbf.binary_dialect_unsupported'),
        ErrorRef('dbf.cell_limit'),
        ErrorRef('dbf.decoded_content_mismatch'),
        ErrorRef('dbf.deletion_flag_invalid'),
        ErrorRef('dbf.dialect_unsupported'),
        ErrorRef('dbf.encoding_basis_required'),
        ErrorRef('dbf.encoding_invalid'),
        ErrorRef('dbf.encoding_override_ambiguous'),
        ErrorRef('dbf.field_encoding_invalid'),
        ErrorRef('dbf.field_invalid'),
        ErrorRef('dbf.field_type_unsupported'),
        ErrorRef('dbf.field_width_invalid'),
        ErrorRef('dbf.file_geometry_invalid'),
        ErrorRef('dbf.header_evidence_invalid'),
        ErrorRef('dbf.header_evidence_mismatch'),
        ErrorRef('dbf.header_geometry_invalid'),
        ErrorRef('dbf.limits_invalid'),
        ErrorRef('dbf.memo_companion_required'),
        ErrorRef('dbf.preservation_policy_invalid'),
        ErrorRef('dbf.reader_contract_invalid'),
        ErrorRef('dbf.record_geometry_invalid'),
        ErrorRef('dbf.records_already_consumed'),
        ErrorRef('dbf.records_truncated'),
        ErrorRef('dbf.source_identity_mismatch'),
        ErrorRef('dbf.source_identity_required'),
        ErrorRef('dbf.trailing_data'),
        ErrorRef('dbf.transaction_or_encryption_unsupported'),
        ErrorRef('dbf.value_encoding_invalid'),
        ErrorRef('identity.cyclic_value'),
        ErrorRef('identity.decimal_nan'),
        ErrorRef('identity.opaque_value'),
        ErrorRef('identity.structure_limit'),
        ErrorRef('material.buffered_required'),
        ErrorRef('material.bytes_required'),
        ErrorRef('material.reader_context_required'),
        ErrorRef('material.wrapper_links_limit'),
        ErrorRef('material.wrapper_limit_invalid'),
    ),
)
