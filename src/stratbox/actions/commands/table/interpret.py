"""command.table.interpret: authored command contract."""
from stratbox.actions.model import EvidenceRequirement, SourceBindingPolicy
from stratbox.actions.model.parameter_profiles import parameter_contracts
from stratbox.shared.errors import ErrorRef
from stratbox.shared.data.physical import TableEvidenceSet
from stratbox.actions.commands._contracts import ASSESSMENT, C, DATASET, P

DEFINITION = C(
    'command.table.interpret',
    {'tables': P('tables', TableEvidenceSet), 'issue': P('issue', required=False)},
    {'dataset': DATASET, 'assessment': ASSESSMENT},
    specialize=True,
    evidence_requirements=(EvidenceRequirement('validation_certificate', ('tables',)),),
    handler='stratbox.core.commands.observations:table_interpret',
    summary='Interpret selected cells into source-specific observation semantics.',
    description='Interpret selected cells into source-specific observation semantics.',
    parameters=parameter_contracts(('format', 'issue_id', 'source_id')),
    source_binding=SourceBindingPolicy(
        asserted_inputs=('physical', 'tables'),
        identified_inputs=('dataset', 'view'),
        identified_outputs=('dataset',),
        specialization_inputs=('dataset', 'view'),
    ),
    data_stages={'dataset': 'observations'},
    action_stage='extract',
    direct_errors=(ErrorRef('table.semantic_specification_required'),),
)
