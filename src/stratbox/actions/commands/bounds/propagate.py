"""command.bounds.propagate: authored command contract."""
from stratbox.actions.model import SourceBindingPolicy
from stratbox.actions.model.parameter_profiles import parameter_contracts
from stratbox.shared.errors import ErrorRef
from stratbox.actions.commands._contracts import C, P

DEFINITION = C(
    'command.bounds.propagate',
    {'graph': P('constraint_graph'), 'state': P('inference_state')},
    {'state': P('inference_state'), 'derivations': P('derivations', required=False)},
    specialize=True,
    handler='stratbox.core.commands.models:model_specification_required',
    summary='Propagate proven bounds through a finite constraint graph.',
    description='Propagate proven bounds through a finite constraint graph.',
    parameters=parameter_contracts(('format', 'issue_id', 'source_id')),
    source_binding=SourceBindingPolicy(specialization_inputs=('dataset', 'view')),
    data_stages={},
    action_stage='calculate',
    direct_errors=(ErrorRef('calculation.model_specification_required'),),
)
