"""command.publication.transcribe: authored command contract."""
from stratbox.actions.model import SourceBindingPolicy
from stratbox.actions.model.parameter_profiles import parameter_contracts
from stratbox.actions.commands._contracts import C, P, PHYSICAL

DEFINITION = C(
    'command.publication.transcribe',
    {'physical': PHYSICAL},
    {'publication': P('readable')},
    handler='stratbox.core.commands.publications:publication_transcribe',
    summary='Transcribe physical publication evidence into a readable intermediate.',
    description='Transcribe physical publication evidence into a readable intermediate.',
    parameters=parameter_contracts(('format', 'issue_id', 'source_id')),
    source_binding=SourceBindingPolicy(specialization_inputs=('dataset', 'view')),
    data_stages={},
    action_stage='publication',
    direct_errors=(),
)
