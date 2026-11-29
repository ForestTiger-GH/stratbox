"""command.bounds.optimize: authored command contract."""
from stratbox.actions.model import SourceBindingPolicy
from stratbox.actions.model.parameter_profiles import parameter_contracts
from stratbox.shared.errors import ErrorRef
from stratbox.actions.commands._contracts import C, P

DEFINITION = C(
    'command.bounds.optimize',
    {
        'problem': P('compiled_problem'),
        'feasibility': P('feasibility'),
        'state': P('inference_state', required=False),
        'targets': P('targets', required=False),
    },
    {'optimization': P('optimization')},
    resource='solver',
    specialize=True,
    handler='stratbox.core.commands.models:model_specification_required',
    summary='Optimize admitted bounds within a feasible numerical problem.',
    description='Optimize admitted bounds within a feasible numerical problem.',
    parameters=parameter_contracts(('format', 'issue_id', 'source_id')),
    source_binding=SourceBindingPolicy(specialization_inputs=('dataset', 'view')),
    data_stages={},
    action_stage='calculate',
    direct_errors=(ErrorRef('calculation.model_specification_required'),),
)
