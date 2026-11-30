"""Bound adapters for products mechanisms."""
import stratbox.core.rendering.products as mechanisms


def view_prepare(inputs, settings, context):
    return mechanisms.view_prepare(inputs, settings, context.parameters, context)


def product_render(inputs, settings, context):
    return mechanisms.product_render(inputs, settings, context.parameters, context)
