"""command.facts.reconcile: authored command contract."""
from stratbox.actions.model import SourceBindingPolicy
from stratbox.actions.model.parameter_profiles import parameter_contracts
from stratbox.shared.errors import ErrorRef
from stratbox.actions.commands._contracts import ASSESSMENT, C, P

DEFINITION = C(
    'command.facts.reconcile',
    {
        'state': P('inference_state'),
        'candidates': P('candidate_facts', required=False),
        'optimization': P('optimization', required=False),
    },
    {'state': P('inference_state'), 'assessment': ASSESSMENT},
    specialize=True,
    handler='stratbox.core.commands.models:model_specification_required',
    summary='Reconcile candidate facts and optimization evidence with inference state.',
    description='Reconcile candidate facts and optimization evidence with inference state.',
    parameters=parameter_contracts(('format', 'issue_id', 'source_id')),
    source_binding=SourceBindingPolicy(specialization_inputs=('dataset', 'view')),
    data_stages={},
    action_stage='calculate',
    direct_errors=(ErrorRef('calculation.model_specification_required'),),
)
