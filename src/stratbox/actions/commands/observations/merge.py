"""command.observations.merge: authored command contract."""
from stratbox.actions.commands._diagnostics import (
    OBSERVATION_REVISION_HISTORY_ERRORS, PORTABLE_OBSERVATION_VALUE_ERRORS,
)
from stratbox.actions.model import EvidenceRequirement, SourceBindingPolicy
from stratbox.actions.model.parameter_profiles import parameter_contracts
from stratbox.shared.errors import ErrorRef
from stratbox.shared.errors.contracts import error_refs
from stratbox.actions.commands._contracts import ASSESSMENT, C, DATASET, PortContract

DEFINITION = C(
    'command.observations.merge',
    {'datasets': PortContract('datasets', tuple, alternatives=frozenset({'result_collection'}), element_types=(DATASET.value_type,))},
    {'dataset': DATASET, 'assessment': ASSESSMENT},
    evidence_requirements=(EvidenceRequirement('validation_certificate', ('datasets',)),),
    handler='stratbox.core.commands.observations:observations_merge',
    summary='Merge compatible observation histories without discarding revision evidence.',
    description='Merge compatible observation histories without discarding revision evidence.',
    parameters=parameter_contracts(
        (
            'allow_cross_source',
            'expected_issues',
            'expected_members',
            'format',
            'grain',
            'history_limits',
            'issue_id',
            'source_id',
        ),
    ),
    source_binding=SourceBindingPolicy(specialization_inputs=('dataset', 'view')),
    qualification_producers=frozenset({'valid_observations'}),
    data_stages={'dataset': 'observations'},
    action_stage='align',
    direct_errors=error_refs((
        *PORTABLE_OBSERVATION_VALUE_ERRORS,
        *OBSERVATION_REVISION_HISTORY_ERRORS,
        ErrorRef('dataset.required'),
        ErrorRef('history.datasets_required'),
        ErrorRef('history.member_conflict'),
        ErrorRef('observations.datasets_required'),
        ErrorRef('observations.duplicate_grain'),
        ErrorRef('observations.semantic_mismatch'),
        ErrorRef('observations.source_mismatch'),
        ErrorRef('source.typed_uses_required'),
    )),
)
