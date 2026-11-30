"""Bound adapters for qualified release assembly and publication."""
import stratbox.core.publication.releases as mechanisms


def release_assemble(inputs, settings, context):
    return mechanisms.release_assemble(inputs, settings, context.parameters, context)


def release_publish(inputs, settings, context):
    return mechanisms.release_publish(inputs, settings, context.parameters, context)
