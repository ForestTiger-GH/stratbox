"""command.observations.validate: authored command contract."""
from stratbox.actions.commands._diagnostics import (
    OBSERVATION_REVISION_HISTORY_ERRORS, PORTABLE_OBSERVATION_VALUE_ERRORS,
)
from stratbox.actions.model import EvidenceRequirement, SourceBindingPolicy
from stratbox.actions.model.parameter_profiles import parameter_contracts
from stratbox.shared.errors import ErrorRef
from stratbox.shared.errors.contracts import error_refs
from stratbox.actions.commands._contracts import ASSESSMENT, C, DATASET

from dataclasses import replace
from stratbox.actions.model.binding import LogicalOutputPolicy
from stratbox.shared.data.datasets.statistical import StatisticalTable

_VALIDATABLE = replace(DATASET, value_type=(DATASET.value_type, StatisticalTable))

DEFINITION = C(
    'command.observations.validate',
    {'dataset': _VALIDATABLE},
    {'dataset': _VALIDATABLE, 'assessment': ASSESSMENT},
    evidence_requirements=(EvidenceRequirement('validation_certificate', ('dataset',)),),
    handler='stratbox.core.commands.observations:observations_validate',
    summary='Validate observation meaning, membership and scientific coverage.',
    description='Validate observation meaning, membership and scientific coverage.',
    parameters=parameter_contracts(('expected_issues', 'expected_members', 'format', 'grain', 'issue_id', 'source_id')),
    source_binding=SourceBindingPolicy(
        asserted_inputs=('physical', 'tables'),
        identified_inputs=('dataset', 'view'),
        identified_outputs=('dataset',),
        specialization_inputs=('dataset', 'view'),
    ),
    data_stages={'dataset': 'observations'},
    action_stage='validate',
    qualification_producers=frozenset({'valid_observations'}),
    logical_output=LogicalOutputPolicy(authority='validation'),
    direct_errors=error_refs((
        *PORTABLE_OBSERVATION_VALUE_ERRORS,
        *OBSERVATION_REVISION_HISTORY_ERRORS,
        ErrorRef('statistics.coverage_conflict'),
        ErrorRef('dataset.required'),
        ErrorRef('observations.duplicate_grain'),
        ErrorRef('source.typed_uses_required'),
    )),
)
