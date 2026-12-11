"""command.observations.align: authored command contract."""
from stratbox.actions.commands._diagnostics import (
    OBSERVATION_REVISION_HISTORY_ERRORS, PORTABLE_OBSERVATION_VALUE_ERRORS,
)
from stratbox.actions.model import EvidenceRequirement, SourceBindingPolicy
from stratbox.actions.model.parameter_profiles import parameter_contracts
from stratbox.shared.errors import ErrorRef
from stratbox.shared.errors.contracts import error_refs
from stratbox.shared.data.datasets.models import IntegratedDataset
from stratbox.actions.commands._contracts import ASSESSMENT, C, DATASET, P

DEFINITION = C(
    'command.observations.align',
    {'dataset': DATASET},
    {'dataset': P('dataset', IntegratedDataset), 'assessment': ASSESSMENT},
    evidence_requirements=(EvidenceRequirement('validation_certificate', ('dataset',)),),
    handler='stratbox.core.commands.observations:observations_align',
    summary='Align observations under the selected domain correspondence rules.',
    description='Align observations under the selected domain correspondence rules.',
    parameters=parameter_contracts(('expected_issues', 'expected_members', 'format', 'grain', 'issue_id', 'source_id')),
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
        ErrorRef('dataset.required'),
        ErrorRef('mapping.unresolved'),
        ErrorRef('observations.duplicate_grain'),
        ErrorRef('source.typed_uses_required'),
    )),
)
