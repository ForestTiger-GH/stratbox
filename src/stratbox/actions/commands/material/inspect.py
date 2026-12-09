"""command.material.inspect: authored command contract."""
from stratbox.actions.model import SourceBindingPolicy
from stratbox.actions.model.parameter_profiles import parameter_contracts
from stratbox.shared.errors import ErrorRef
from stratbox.actions.commands._contracts import C, MaterialInspection, P, READABLE, RETAINED_FILE_ACCESS

from stratbox.actions.model.binding import LogicalOutputPolicy

DEFINITION = C(
    'command.material.inspect',
    {'material': READABLE},
    {'inspection': P('inspection', MaterialInspection)},
    resource='storage_read',
    optional_providers=('filestore',),
    access_requirements=RETAINED_FILE_ACCESS,
    handler='stratbox.core.commands.materials:material_inspect',
    summary='Inspect physical format metadata without asserting publisher attribution.',
    description='Inspect physical format metadata without asserting publisher attribution.',
    parameters=parameter_contracts(('format', 'issue_id', 'max_entries', 'max_inspection_bytes', 'source_id')),
    source_binding=SourceBindingPolicy(specialization_inputs=('dataset', 'view')),
    data_stages={'inspection': 'inspection'},
    action_stage='inspect',
    logical_output=LogicalOutputPolicy(authority='inspection'),
    direct_errors=(
        ErrorRef('inspection.declared_format_invalid'),
        ErrorRef('inspection.status_invalid'),
        ErrorRef('inspection.entries_limit'),
        ErrorRef('inspection.limits_invalid'),
        ErrorRef('archive.directory_geometry_invalid'),
        ErrorRef('archive.invalid_zip'),
        ErrorRef('archive.invalid_zip64'),
        ErrorRef('archive.inventory_limit'),
        ErrorRef('archive.multivolume_or_invalid_zip'),
        ErrorRef('archive.reader_contract_invalid'),
        ErrorRef('archive.size_limit'),
        ErrorRef('codec.cyclic_value'),
        ErrorRef('codec.invalid_limits'),
        ErrorRef('codec.structure_limit'),
        ErrorRef('inspection.content_types_limit'),
        ErrorRef('inspection.content_types_size_mismatch'),
        ErrorRef('inspection.identity_and_format_required'),
        ErrorRef('material.acquisition_evidence_required'),
        ErrorRef('material.byte_identity_required'),
        ErrorRef('material.bytes_required'),
        ErrorRef('material.decoded_identity_mismatch'),
        ErrorRef('material.readable_carrier_required'),
        ErrorRef('material.wrapper_cycle'),
        ErrorRef('material.wrapper_depth_limit'),
        ErrorRef('material.wrapper_links_limit'),
        ErrorRef('material.wrapper_limit_invalid'),
        ErrorRef('source.claim_required'),
        ErrorRef('source.context_conflict'),
        ErrorRef('source.typed_uses_required'),
    ),
)
