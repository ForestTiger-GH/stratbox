"""Bound adapters for decoding mechanisms."""
import stratbox.core.formats.decoding as mechanisms


def workbook_decode(inputs, settings, context):
    return mechanisms.workbook_decode(inputs, settings, context.parameters, context)


def json_decode(inputs, settings, context):
    return mechanisms.json_decode(inputs, settings, context.parameters, context)


def csv_decode(inputs, settings, context):
    return mechanisms.csv_decode(inputs, settings, context.parameters, context)


def dbf_decode(inputs, settings, context):
    return mechanisms.dbf_decode(inputs, settings, context.parameters, context)


def document_decode(inputs, settings, context):
    return mechanisms.document_decode(inputs, settings, context.parameters, context)


def document_convert(inputs, settings, context):
    return mechanisms.document_convert(inputs, settings, context.parameters, context)
