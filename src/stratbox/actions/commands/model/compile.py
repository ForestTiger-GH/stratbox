"""command.model.compile: authored command contract."""
from stratbox.actions.model import SourceBindingPolicy
from stratbox.actions.model.parameter_profiles import parameter_contracts
from stratbox.shared.errors import ErrorRef
from stratbox.actions.commands._contracts import C, P

DEFINITION = C(
    'command.model.compile',
    {'graph': P('constraint_graph'), 'state': P('inference_state')},
    {'problem': P('compiled_problem')},
    specialize=True,
    handler='stratbox.core.commands.models:model_specification_required',
    summary='Compile the selected numerical inference problem.',
    description='Compile the selected numerical inference problem.',
    parameters=parameter_contracts(('format', 'issue_id', 'source_id')),
    source_binding=SourceBindingPolicy(specialization_inputs=('dataset', 'view')),
    data_stages={},
    action_stage='calculate',
    direct_errors=(ErrorRef('calculation.model_specification_required'),),
)
