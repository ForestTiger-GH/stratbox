"""command.document.convert: authored command contract."""
from stratbox.actions.model import SourceBindingPolicy
from stratbox.actions.model.parameter_profiles import parameter_contracts
from stratbox.shared.errors import ErrorRef
from stratbox.actions.commands._contracts import C, MATERIAL, P, READABLE

DEFINITION = C(
    'command.document.convert',
    {'material': READABLE},
    {'material': MATERIAL, 'evidence': P('conversion_evidence', required=False)},
    resource='converter',
    providers=('document_converter',),
    optional_providers=('filestore',),
    handler='stratbox.core.commands.decoding:document_convert',
    summary='Convert a document through a selected technical provider with conversion evidence.',
    description='Convert a document through a selected technical provider with conversion evidence.',
    parameters=parameter_contracts(('format', 'issue_id', 'max_bytes', 'max_materialized_bytes', 'source_id')),
    source_binding=SourceBindingPolicy(specialization_inputs=('dataset', 'view')),
    data_stages={},
    action_stage='decode',
    direct_errors=(
        ErrorRef('codec.cyclic_value'),
        ErrorRef('codec.invalid_limits'),
        ErrorRef('codec.structure_limit'),
        ErrorRef('document.conversion_invalid'),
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
