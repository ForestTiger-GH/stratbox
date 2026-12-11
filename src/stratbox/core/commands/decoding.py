"""Bound adapters for decoding mechanisms."""
from stratbox.core.formats import csv, dbf, decoding, json
from stratbox.core.formats.spreadsheets import decoding as spreadsheets


def workbook_decode(inputs, settings, context):
    return spreadsheets.workbook_decode(inputs, settings, context.parameters, context)


def json_decode(inputs, settings, context):
    return json.json_decode(inputs, settings, context.parameters, context)


def csv_decode(inputs, settings, context):
    return csv.csv_decode(inputs, settings, context.parameters, context)


def dbf_decode(inputs, settings, context):
    return dbf.dbf_decode(inputs, settings, context.parameters, context)


def document_decode(inputs, settings, context):
    return decoding.document_decode(inputs, settings, context.parameters, context)


def document_convert(inputs, settings, context):
    return decoding.document_convert(inputs, settings, context.parameters, context)
