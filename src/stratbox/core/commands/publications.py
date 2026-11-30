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
    return {"publication": inputs["physical"]}
