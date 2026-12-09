"""command.csv.decode: authored command contract."""
from stratbox.actions.model import SourceBindingPolicy
from stratbox.actions.model.parameter_profiles import parameter_contracts
from stratbox.shared.errors import ErrorRef
from stratbox.shared.data.physical import TableEvidenceSet
from stratbox.actions.commands._contracts import C, P, READABLE, RETAINED_FILE_ACCESS

from stratbox.actions.model.binding import LogicalOutputPolicy

DEFINITION = C(
    'command.csv.decode',
    {'material': READABLE},
    {'physical': P('physical', TableEvidenceSet)},
    resource='parse',
    optional_providers=('filestore',),
    access_requirements=RETAINED_FILE_ACCESS,
    handler='stratbox.core.commands.decoding:csv_decode',
    summary='Decode a delimited table while preserving source text and coordinates.',
    description='Decode a delimited table while preserving source text and coordinates.',
    parameters=parameter_contracts(('delimiter', 'encoding', 'format', 'issue_id', 'max_rows', 'source_id')),
    source_binding=SourceBindingPolicy(specialization_inputs=('dataset', 'view')),
    data_stages={'physical': 'physical'},
    action_stage='decode',
    logical_output=LogicalOutputPolicy('material_binding', 'material', ('physical',), ignore_target=True,
        neutral_parameters=('source_id', 'series_id', 'issue_id', 'asset_id', 'issue', 'as_of', 'target')),
    direct_errors=(
        ErrorRef('csv.encoding_invalid'),
        ErrorRef('csv.invalid_document'),
        ErrorRef('codec.cyclic_value'),
        ErrorRef('codec.invalid_limits'),
        ErrorRef('codec.structure_limit'),
        ErrorRef('csv.row_limit'),
        ErrorRef('material.acquisition_evidence_required'),
        ErrorRef('material.buffered_required'),
        ErrorRef('material.byte_identity_required'),
        ErrorRef('material.bytes_required'),
        ErrorRef('material.decoded_identity_mismatch'),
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
