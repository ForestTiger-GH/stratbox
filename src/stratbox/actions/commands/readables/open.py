"""Validate transcription bytes and an optional independent review."""
from collections.abc import Mapping

from stratbox.actions.commands._contracts import C, P
from stratbox.actions.model.parameter_profiles import parameter_contracts
from stratbox.actions.commands.publication.transcribe import ERRORS, OUTPUTS

DEFINITION = C(
    'command.readables.open',
    {'publication': OUTPUTS['publication'], 'claim': P('transcription_claim', Mapping),
     'review': P('transcription_review', Mapping, required=False)},
    OUTPUTS, handler='stratbox.core.commands.publications:open_rendition',
    summary='Open and verify a transcription independently of its provider.',
    description='Verify the rendition against a pinned publication and optional reviewer decision.',
    parameters=parameter_contracts(('use',)), action_stage='readable', direct_errors=ERRORS,
)
