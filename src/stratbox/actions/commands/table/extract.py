"""command.table.extract: authored command contract."""
from stratbox.actions.model import EvidenceRequirement, SourceBindingPolicy
from stratbox.actions.model.parameter_profiles import parameter_contracts
from stratbox.shared.errors import ErrorRef
from stratbox.shared.data.physical import TableEvidenceSet
from stratbox.actions.commands._contracts import ASSESSMENT, ArchiveInventory, C, P, PHYSICAL

DEFINITION = C(
    'command.table.extract',
    {'physical': PHYSICAL, 'inventory': P('archive_inventory', ArchiveInventory, required=False)},
    {'tables': P('tables', TableEvidenceSet), 'coverage': ASSESSMENT},
    resource='parse',
    specialize=True,
    evidence_requirements=(
        EvidenceRequirement('validation_certificate', ('physical',)),
        EvidenceRequirement('source_use', ('physical',)),
    ),
    handler='stratbox.core.commands.observations:table_extract',
    summary='Select the domain-declared tables from qualified physical evidence.',
    description='Select the domain-declared tables from qualified physical evidence.',
    parameters=parameter_contracts(('format', 'issue_id', 'source_id')),
    source_binding=SourceBindingPolicy(
        asserted_inputs=('physical', 'tables'),
        identified_inputs=('dataset', 'view'),
        identified_outputs=('dataset',),
        specialization_inputs=('dataset', 'view'),
    ),
    data_stages={'tables': 'tables'},
    action_stage='extract',
    direct_errors=(ErrorRef('table.source_specification_required'),),
)
