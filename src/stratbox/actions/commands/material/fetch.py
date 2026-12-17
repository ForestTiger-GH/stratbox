"""command.material.fetch: authored command contract."""
from stratbox.actions.model import EvidenceRequirement, AccessRequirement, CarrierOutputPolicy, ReuseContract, SourceBindingPolicy
from stratbox.actions.model.parameter_profiles import parameter_contracts
from stratbox.shared.errors import ErrorRef
from stratbox.shared.data.materials.carriers import Material
from stratbox.shared.data.materials.attribution import IdentifiedMaterial
from stratbox.shared.data.materials.acquisition import RequestSpec
from stratbox.shared.data.materials.acquisition import FetchEvidence
from stratbox.actions.commands._contracts import C, P, READABLE, RetainedRepresentation

from stratbox.actions.model.binding import LogicalOutputPolicy

DEFINITION = C(
    'command.material.fetch',
    {'request': P('request', RequestSpec), 'retained': P('retained', RetainedRepresentation, required=False)},
    {
        'material': READABLE,
        'evidence': P('fetch_evidence', FetchEvidence, required=False),
        'request': P('request', RequestSpec, required=False),
    },
    resource='network',
    effects=('network.read',),
    providers=('http',),
    optional_providers=('filestore',),
    access_requirements=(
        AccessRequirement('filestore', 'read', input_name='retained'),
        AccessRequirement('filestore', 'scope', input_name='retained'),
        AccessRequirement('http', 'fetch_buffered', required=False, input_name='request',
            when=('placement', 'buffered', 'buffered')),
        AccessRequirement('http', 'fetch_streamed', required=False, input_name='request',
            when=('placement', 'staged', 'buffered'))),
    evidence_requirements=(EvidenceRequirement('acquisition', ('retained',)),),
    handler='stratbox.core.commands.materials:material_fetch',
    reuse=ReuseContract.observation(),
    work_dependencies=(),
    summary='Acquire a readable HTTP representation with exact transfer evidence.',
    description='Acquire a readable HTTP representation with exact transfer evidence.',
    parameters=parameter_contracts(('format', 'issue_id', 'placement', 'source_id')),
    source_binding=SourceBindingPolicy(specialization_inputs=('dataset', 'view')),
    carrier_output=CarrierOutputPolicy(buffered_value_types=(Material, IdentifiedMaterial)),
    data_stages={'material': 'raw'},
    action_stage='acquire',
    logical_output=LogicalOutputPolicy('acquisition', 'request', ('material',), 'request', 'acquisition', ignore_settings=True, ignore_target=True,
        neutral_parameters=('source_id', 'series_id', 'issue_id', 'asset_id', 'issue', 'as_of', 'target')),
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
        ErrorRef('http.304_body_forbidden'),
        ErrorRef('http.cancelled'),
        ErrorRef('http.capability_missing'),
        ErrorRef('http.connection_failed'),
        ErrorRef('http.destination_forbidden'),
        ErrorRef('http.forbidden'),
        ErrorRef('http.invalid_response'),
        ErrorRef('http.not_found'),
        ErrorRef('http.origin_suspended'),
        ErrorRef('http.provider_protocol'),
        ErrorRef('http.rate_limited'),
        ErrorRef('http.read_only_request_required'),
        ErrorRef('http.redirect_forbidden'),
        ErrorRef('http.response_failed'),
        ErrorRef('http.response_limit'),
        ErrorRef('http.retained_body_required'),
        ErrorRef('http.server_error'),
        ErrorRef('http.staging_failed'),
        ErrorRef('http.stream_identity_mismatch'),
        ErrorRef('http.streaming_provider_required'),
        ErrorRef('http.timeout'),
        ErrorRef('http.truncated'),
        ErrorRef('http.unauthorized'),
        ErrorRef('http.vary_not_reusable'),
        ErrorRef('identity.cyclic_value'),
        ErrorRef('identity.decimal_nan'),
        ErrorRef('identity.opaque_value'),
        ErrorRef('identity.structure_limit'),
        ErrorRef('material.bytes_required'),
        ErrorRef('material.placement_invalid'),
    ),
)
