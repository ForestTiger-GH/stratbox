"""command.material.identify: authored command contract."""
from stratbox.actions.model import EvidenceRequirement, SourceBindingPolicy
from stratbox.actions.model.parameter_profiles import parameter_contracts
from stratbox.shared.errors import ErrorRef
from stratbox.shared.data.materials.attribution import SourceClaim
from stratbox.shared.data.materials.acquisition import RequestSpec
from stratbox.shared.data.materials.acquisition import ReadEvidence
from stratbox.shared.data.publications import PublicationAsset
from stratbox.shared.data.materials.acquisition import FetchEvidence
from stratbox.actions.commands._contracts import ASSESSMENT, C, MaterialInspection, P, PortContract, READABLE, RetainedRepresentation

from stratbox.actions.model.binding import LogicalOutputPolicy

DEFINITION = C(
    'command.material.identify',
    {
        'material': READABLE,
        'inspection': P('inspection', MaterialInspection, required=False),
        'retained': P('retained', RetainedRepresentation, required=False),
        'claim': P('claim', SourceClaim, required=False),
        'request': P('request', RequestSpec, required=False),
        'evidence': PortContract(
            'acquisition_evidence',
            (FetchEvidence, ReadEvidence),
            required=False,
            alternatives=frozenset({'fetch_evidence', 'read_evidence'}),
        ),
        'asset': P('asset', PublicationAsset, required=False),
    },
    {'material': READABLE, 'assessment': ASSESSMENT},
    evidence_requirements=(
        EvidenceRequirement('inspection', ('inspection',)),
        EvidenceRequirement('acquisition', ('retained', 'evidence')),
        EvidenceRequirement('source_use', ('material',)),
    ),
    handler='stratbox.core.commands.materials:material_identify',
    summary='Qualify source attribution against material, acquisition and inspection evidence.',
    description='Qualify source attribution against material, acquisition and inspection evidence.',
    parameters=parameter_contracts(('asset_id', 'format', 'issue_id', 'source_id', 'claim_from_pin')),
    source_binding=SourceBindingPolicy(specialization_inputs=('dataset', 'view')),
    data_stages={'material': 'original'},
    action_stage='inspect',
    logical_output=LogicalOutputPolicy(authority='identification'),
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
        ErrorRef('identity.cyclic_value'),
        ErrorRef('identity.decimal_nan'),
        ErrorRef('identity.opaque_value'),
        ErrorRef('identity.structure_limit'),
        ErrorRef('material.acquisition_evidence_required'),
        ErrorRef('material.byte_identity_required'),
        ErrorRef('material.bytes_required'),
        ErrorRef('material.decoded_identity_mismatch'),
        ErrorRef('material.readable_carrier_required'),
        ErrorRef('material.wrapper_cycle'),
        ErrorRef('material.wrapper_depth_limit'),
        ErrorRef('material.wrapper_links_limit'),
        ErrorRef('material.wrapper_limit_invalid'),
        ErrorRef('source.acquisition_evidence_conflict'),
        ErrorRef('source.claim_required'),
        ErrorRef('source.context_conflict'),
        ErrorRef('source.selected_asset_conflict'),
        ErrorRef('source.typed_uses_required'),
    ),
)
