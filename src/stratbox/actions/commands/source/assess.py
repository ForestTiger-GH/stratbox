"""command.source.assess: authored command contract."""
from stratbox.actions.model import EvidenceRequirement, SourceBindingPolicy
from stratbox.actions.model.parameter_profiles import parameter_contracts
from stratbox.shared.errors import ErrorRef
from stratbox.shared.data.assessment import UpdateAssessment
from stratbox.shared.data.materials.acquisition import FetchEvidence
from stratbox.actions.commands._contracts import C, P, PortContract

DEFINITION = C(
    'command.source.assess',
    {
        'evidence': PortContract(
            'source_evidence',
            alternatives=frozenset({'material', 'listing', 'selection', 'inventory'}),
        ),
        'baseline': P('baseline', required=False),
        'query': P('query', required=False),
        'acquisition_evidence': P('fetch_evidence', FetchEvidence, required=False),
    },
    {'assessment': P('update_assessment', UpdateAssessment)},
    evidence_requirements=(
        EvidenceRequirement('acquisition', ('acquisition_evidence',)),
        EvidenceRequirement('source_use', ('evidence', 'baseline')),
    ),
    handler='stratbox.core.commands.publications:source_assess',
    summary='Compare observed source evidence with a qualified baseline.',
    description='Compare observed source evidence with a qualified baseline.',
    parameters=parameter_contracts(('format', 'issue_id', 'source_id')),
    source_binding=SourceBindingPolicy(specialization_inputs=('dataset', 'view')),
    data_stages={},
    action_stage='inspect',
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
        ErrorRef('source.validation_evidence_unverified'),
        ErrorRef('source.validation_material_conflict'),
    ),
)
