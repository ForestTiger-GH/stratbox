"""command.values.certify: authored command contract."""
from stratbox.actions.model import SourceBindingPolicy
from stratbox.actions.model.parameter_profiles import parameter_contracts
from stratbox.shared.errors import ErrorRef
from stratbox.actions.commands._contracts import C, P

DEFINITION = C(
    'command.values.certify',
    {
        'state': P('inference_state'),
        'feasibility': P('feasibility'),
        'optimization': P('optimization', required=False),
    },
    {'values': P('certified_values')},
    specialize=True,
    handler='stratbox.core.commands.models:model_specification_required',
    summary='Certify reconstructed values against feasibility and inference evidence.',
    description='Certify reconstructed values against feasibility and inference evidence.',
    parameters=parameter_contracts(('format', 'issue_id', 'source_id')),
    source_binding=SourceBindingPolicy(specialization_inputs=('dataset', 'view')),
    data_stages={},
    action_stage='calculate',
    direct_errors=(ErrorRef('calculation.model_specification_required'),),
)
