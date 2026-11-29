"""command.model.inputs: authored command contract."""
from stratbox.actions.model import SourceBindingPolicy
from stratbox.actions.model.parameter_profiles import parameter_contracts
from stratbox.shared.errors import ErrorRef
from stratbox.actions.commands._contracts import C, P

DEFINITION = C(
    'command.model.inputs',
    {'datasets': P('model_sources')},
    {'bundle': P('model_inputs')},
    specialize=True,
    handler='stratbox.core.commands.models:model_specification_required',
    summary='Bind domain observations into the selected inference model inputs.',
    description='Bind domain observations into the selected inference model inputs.',
    parameters=parameter_contracts(('format', 'issue_id', 'source_id')),
    source_binding=SourceBindingPolicy(specialization_inputs=('dataset', 'view')),
    data_stages={},
    action_stage='calculate',
    direct_errors=(ErrorRef('calculation.model_specification_required'),),
)
