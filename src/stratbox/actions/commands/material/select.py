"""command.material.select: authored command contract."""
from stratbox.actions.model import SourceBindingPolicy
from stratbox.actions.model.parameter_profiles import parameter_contracts
from stratbox.shared.errors import ErrorRef
from stratbox.actions.commands._contracts import ASSESSMENT, C, P

DEFINITION = C(
    'command.material.select',
    {'materials': P('materials', tuple)},
    {'materials': P('materials', tuple), 'assessment': ASSESSMENT},
    handler='stratbox.core.commands.materials:material_select',
    summary='Select a bounded subset of materials by declared formats and names.',
    description='Select a bounded subset of materials by declared formats and names.',
    parameters=parameter_contracts(('format', 'formats', 'issue_id', 'names', 'source_id')),
    source_binding=SourceBindingPolicy(specialization_inputs=('dataset', 'view')),
    data_stages={},
    action_stage='acquire',
    direct_errors=(
        ErrorRef('codec.cyclic_value'),
        ErrorRef('codec.invalid_limits'),
        ErrorRef('codec.structure_limit'),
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
