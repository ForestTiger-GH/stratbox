"""Bound adapters for finite product delivery using the common effect owner."""
from stratbox.core.publication import delivery as mechanisms


def delivery_prepare(inputs, settings, context):
    return mechanisms.delivery_prepare(inputs, settings, context.parameters, context)


def delivery_apply(inputs, settings, context):
    return mechanisms.delivery_apply(inputs, settings, context.parameters, context)


def delivery_reconcile(inputs, settings, context):
    return mechanisms.delivery_reconcile(inputs, settings, context.parameters, context)


def delivery_aggregate(inputs, settings, context):
    return mechanisms.delivery_aggregate(inputs, settings, context.parameters, context)
