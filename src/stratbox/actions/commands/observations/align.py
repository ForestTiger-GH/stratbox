"""command.observations.align: authored command contract."""
from stratbox.actions.commands._diagnostics import (
    OBSERVATION_REVISION_HISTORY_ERRORS, PORTABLE_OBSERVATION_VALUE_ERRORS,
)
from stratbox.actions.model import EvidenceRequirement, SourceBindingPolicy
from stratbox.actions.model.parameter_profiles import parameter_contracts
from stratbox.shared.errors import ErrorRef
from stratbox.shared.errors.contracts import error_refs
from stratbox.shared.data.datasets.models import IntegratedDataset, SourceDataset
from stratbox.shared.data.datasets.statistical import StatisticalTable
from stratbox.actions.model import PortContract
from stratbox.actions.commands._contracts import ASSESSMENT, C, DATASET, P

STATISTICAL_INPUT = P('dataset', (SourceDataset, StatisticalTable))
STATISTICAL_OUTPUTS = {
    'dataset': PortContract('dataset', (IntegratedDataset, StatisticalTable, tuple), element_types=(StatisticalTable,)),
    'assessment': ASSESSMENT,
    'applications': P('applications', tuple, required=False),
    'unresolved': P('unresolved', tuple, required=False),
    'gaps': P('gaps', tuple, required=False),
}

DEFINITION = C(
    'command.observations.align',
    {'dataset': STATISTICAL_INPUT},
    STATISTICAL_OUTPUTS,
    evidence_requirements=(EvidenceRequirement('validation_certificate', ('dataset',)),),
    handler='stratbox.core.commands.observations:observations_align',
    summary='Align observations under the selected domain correspondence rules.',
    description='Align observations under the selected domain correspondence rules.',
    parameters=parameter_contracts(('properties', 'languages', 'use', 'expected_issues', 'expected_members', 'format', 'grain', 'issue_id', 'source_id')),
    source_binding=SourceBindingPolicy(
        asserted_inputs=('physical', 'tables'),
        identified_inputs=('dataset', 'view'),
        identified_outputs=('dataset',),
        specialization_inputs=('dataset', 'view'),
    ),
    data_stages={},
    action_stage='align',
    direct_errors=error_refs((
        *PORTABLE_OBSERVATION_VALUE_ERRORS,
        *OBSERVATION_REVISION_HISTORY_ERRORS,
        *(ErrorRef('statistics.' + name) for name in (
            'invalid_selection', 'invalid_row', 'invalid_quantity', 'native_basis_required',
            'receipt_mismatch', 'unknown_source', 'unknown_rule', 'coverage_conflict', 'invalid_names',
            'invalid_reference', 'duplicate_coordinate', 'invalid_span', 'profile_invalid')),
        ErrorRef('dataset.required'),
        ErrorRef('mapping.unresolved'),
        ErrorRef('observations.duplicate_grain'),
        ErrorRef('source.typed_uses_required'),
    )),
)
