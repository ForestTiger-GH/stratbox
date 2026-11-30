"""Bound adapters for serialization mechanisms."""
import stratbox.core.formats.serialization as mechanisms


def value_encode(inputs, settings, context):
    return mechanisms.value_encode(inputs, settings, context.parameters, context)


def value_decode(inputs, settings, context):
    return mechanisms.value_decode(inputs, settings, context.parameters, context)
