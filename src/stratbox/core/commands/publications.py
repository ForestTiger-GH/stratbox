"""Neutral publication evidence selection and source-assessment fallbacks."""
from __future__ import annotations
from stratbox.shared.errors.failures import ExecutionFailure
from stratbox.shared.data.configuration import field_value


def publication_scan(inputs, settings, context):
    raise ExecutionFailure("publication.source_specification_required")


def issue_select(inputs, settings, context):
    from stratbox.shared.data.selection import select_publication_assets, SelectionError
    query = inputs.get("query")
    if query is None:
        query = context.parameters.get("query", {})
    expected = field_value(settings, "source_id")
    try:
        selection, report = select_publication_assets(inputs["listing"], query,
            source_ids=(expected,) if expected else ())
    except SelectionError as error:
        raise ExecutionFailure(error.code) from error
    return {"selection": selection, "report": report}



def source_assess(inputs, settings, context):
    from stratbox.core.processing.availability import source_assess as assess
    return assess(inputs, settings, context.parameters, context)


def publication_transcribe(inputs, settings, context):
    from stratbox.shared.data.transcription import encode, request
    from stratbox.shared.data.materials.attribution import resolve_material_semantics
    from stratbox.shared.data.materials.carriers import Material
    from stratbox.shared.errors import StratboxValueError
    carrier = resolve_material_semantics(inputs['material']).carrier
    if not isinstance(carrier, Material):
        raise StratboxValueError('material.bytes_required')
    claim = request(carrier, inputs['profile'])
    if context.parameters.get('source_id', claim['target']) != claim['target']:
        raise StratboxValueError('source.context_conflict')
    provider = context.provider('transcription')
    if getattr(provider, 'local_only', False) is not True:
        raise ExecutionFailure('provider.capability_missing', context={'subject': 'transcription'})
    response = provider.transcribe(carrier.data, dict(claim))
    context.checkpoint()
    return encode(response, claim)


def open_rendition(inputs, settings, context):
    from stratbox.shared.data.transcription import open_rendition
    from stratbox.shared.errors import StratboxValueError
    claim = inputs['claim']
    if context.parameters.get('source_id', claim.get('target')) != claim.get('target'):
        raise StratboxValueError('source.context_conflict')
    result = open_rendition(inputs['publication'], claim, inputs.get('review'))
    if context.parameters.get('use') == 'retention' and result['evidence']['review'] != 'accepted':
        raise StratboxValueError('statistics.profile_invalid')
    return result
