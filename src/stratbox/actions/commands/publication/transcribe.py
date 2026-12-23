"""Generate a machine-readable rendition from source bytes using a local provider."""
from collections.abc import Mapping

from stratbox.actions.commands._contracts import C, MATERIAL, P
from stratbox.shared.data.materials.carriers import Material
from stratbox.shared.errors import ErrorRef

OUTPUTS = {'publication': P('material', Material), 'evidence': P('transcription_evidence', Mapping)}
ERRORS = tuple(ErrorRef(key) for key in ('statistics.profile_invalid', 'source.context_conflict',
                                         'material.bytes_required', 'provider.capability_missing'))

DEFINITION = C(
    'command.publication.transcribe',
    {'material': MATERIAL, 'profile': P('transcription_profile', Mapping)},
    OUTPUTS,
    handler='stratbox.core.commands.publications:publication_transcribe',
    providers=('transcription',),
    summary='Generate anchored text through a local transcription provider.',
    description='Check the requested model, source identity, confidence scores and byte anchors.',
    action_stage='readable', direct_errors=ERRORS,
)
