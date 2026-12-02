"""Bound adapters for products mechanisms."""
import stratbox.core.rendering.products as mechanisms


def view_prepare(inputs, settings, context):
    return mechanisms.view_prepare(inputs, settings, context.parameters, context)


def product_render(inputs, settings, context):
    return mechanisms.product_render(inputs, settings, context.parameters, context)


def product_qualify(inputs, settings, context):
    from stratbox.core.publication.qualification import product_qualify as qualify
    return qualify(inputs, settings, context.parameters, context)


def product_seal(inputs, settings, context):
    from stratbox.core.publication.qualification import product_seal as seal
    return seal(inputs, settings, context.parameters, context)


def product_bind(inputs, settings, context):
    from stratbox.core.publication.assembly import product_bind as bind
    return bind(inputs, settings, context.parameters, context)
