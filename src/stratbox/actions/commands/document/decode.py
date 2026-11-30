"""command.document.decode: authored command contract."""
from stratbox.actions.model import SourceBindingPolicy
from stratbox.actions.model.parameter_profiles import parameter_contracts
from stratbox.shared.errors import ErrorRef
from stratbox.shared.data.physical import DocumentEvidence
from stratbox.actions.commands._contracts import C, P, READABLE

from stratbox.actions.model.binding import LogicalOutputPolicy

DEFINITION = C(
    'command.document.decode',
    {'material': READABLE},
    {'physical': P('physical', DocumentEvidence)},
    resource='parse',
    optional_providers=('filestore',),
    handler='stratbox.core.commands.decoding:document_decode',
    summary='Decode a document into ordered physical content and evidence.',
    description='Decode a document into ordered physical content and evidence.',
    parameters=parameter_contracts(('format', 'issue_id', 'max_bytes', 'max_pages', 'source_id')),
    source_binding=SourceBindingPolicy(specialization_inputs=('dataset', 'view')),
    data_stages={'physical': 'physical'},
    action_stage='decode',
    logical_output=LogicalOutputPolicy('material_binding', 'material', ('physical',), ignore_target=True,
        neutral_parameters=('source_id', 'series_id', 'issue_id', 'asset_id', 'issue', 'as_of', 'target')),
    direct_errors=(
        ErrorRef('provider.optional_dependency_missing'),
        ErrorRef('archive.depth_limit'),
        ErrorRef('archive.directory_geometry_invalid'),
        ErrorRef('archive.file_parent_conflict'),
        ErrorRef('archive.invalid_zip'),
        ErrorRef('archive.invalid_zip64'),
        ErrorRef('archive.inventory_limit'),
        ErrorRef('archive.multivolume_or_invalid_zip'),
        ErrorRef('archive.reader_contract_invalid'),
        ErrorRef('archive.size_limit'),
        ErrorRef('archive.unsafe_member'),
        ErrorRef('codec.cyclic_value'),
        ErrorRef('codec.invalid_limits'),
        ErrorRef('codec.structure_limit'),
        ErrorRef('document.docx_required'),
        ErrorRef('document.format_unsupported'),
        ErrorRef('document.input_limit'),
        ErrorRef('document.pdf_limits'),
        ErrorRef('material.acquisition_evidence_required'),
        ErrorRef('material.buffered_required'),
        ErrorRef('material.byte_identity_required'),
        ErrorRef('material.bytes_required'),
        ErrorRef('material.decoded_identity_mismatch'),
        ErrorRef('material.readable_carrier_required'),
        ErrorRef('material.reader_context_required'),
        ErrorRef('material.wrapper_cycle'),
        ErrorRef('material.wrapper_depth_limit'),
        ErrorRef('material.wrapper_limit_invalid'),
        ErrorRef('operation.cancelled'),
        ErrorRef('source.claim_required'),
        ErrorRef('source.context_conflict'),
        ErrorRef('source.typed_uses_required'),
        ErrorRef('xml.dtd_forbidden'),
        ErrorRef('xml.invalid'),
        ErrorRef('xml.size_limit'),
        ErrorRef('xml.structure_limit'),
        ErrorRef('xml.text_limit'),
    ),
)
