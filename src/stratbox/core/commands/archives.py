"""Bound adapters for archives mechanisms."""
import stratbox.core.formats.archives.operations as mechanisms


def archive_inspect(inputs, settings, context):
    return mechanisms.archive_inspect(inputs, settings, context.parameters, context)


def archive_unpack(inputs, settings, context):
    return mechanisms.archive_unpack(inputs, settings, context.parameters, context)


def archive_pack(inputs, settings, context):
    return mechanisms.archive_pack(inputs, settings, context.parameters, context)
