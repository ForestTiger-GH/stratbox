"""command.constraints.build: authored command contract."""
from stratbox.actions.model import SourceBindingPolicy
from stratbox.actions.model.parameter_profiles import parameter_contracts
from stratbox.shared.errors import ErrorRef
from stratbox.actions.commands._contracts import C, P

DEFINITION = C(
    'command.constraints.build',
    {'bundle': P('model_inputs')},
    {'graph': P('constraint_graph'), 'state': P('inference_state')},
    specialize=True,
    handler='stratbox.core.commands.models:model_specification_required',
    summary='Build declared numerical constraints and an initial inference state.',
    description='Build declared numerical constraints and an initial inference state.',
    parameters=parameter_contracts(('format', 'issue_id', 'source_id')),
    source_binding=SourceBindingPolicy(specialization_inputs=('dataset', 'view')),
    data_stages={},
    action_stage='constraints',
    direct_errors=(ErrorRef('calculation.model_specification_required'),),
)
