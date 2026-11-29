"""command.observations.assemble: authored command contract."""
from stratbox.actions.model import SourceBindingPolicy
from stratbox.actions.model.parameter_profiles import parameter_contracts
from stratbox.shared.errors import ErrorRef
from stratbox.shared.data.datasets.models import DerivedDataset
from stratbox.actions.commands._contracts import C, P

DEFINITION = C(
    'command.observations.assemble',
    {'values': P('certified_values')},
    {'dataset': P('dataset', DerivedDataset)},
    specialize=True,
    handler='stratbox.core.commands.models:model_specification_required',
    summary='Assemble certified numerical values into a qualified dataset.',
    description='Assemble certified numerical values into a qualified dataset.',
    parameters=parameter_contracts(('format', 'issue_id', 'source_id')),
    source_binding=SourceBindingPolicy(specialization_inputs=('dataset', 'view')),
    data_stages={'dataset': 'observations'},
    action_stage='observations',
    direct_errors=(ErrorRef('calculation.model_specification_required'),),
)
