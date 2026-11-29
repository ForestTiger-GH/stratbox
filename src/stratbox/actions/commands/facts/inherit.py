"""command.facts.inherit: authored command contract."""
from stratbox.actions.model import SourceBindingPolicy
from stratbox.actions.model.parameter_profiles import parameter_contracts
from stratbox.shared.errors import ErrorRef
from stratbox.actions.commands._contracts import C, P

DEFINITION = C(
    'command.facts.inherit',
    {'graph': P('constraint_graph'), 'state': P('inference_state')},
    {'candidates': P('candidate_facts')},
    specialize=True,
    handler='stratbox.core.commands.models:model_specification_required',
    summary='Derive candidate facts from currently supported constraints.',
    description='Derive candidate facts from currently supported constraints.',
    parameters=parameter_contracts(('format', 'issue_id', 'source_id')),
    source_binding=SourceBindingPolicy(specialization_inputs=('dataset', 'view')),
    data_stages={},
    action_stage='calculate',
    direct_errors=(ErrorRef('calculation.model_specification_required'),),
)
