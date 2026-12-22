"""Bound adapters for immutable semantic observation operations."""
from stratbox.shared.data.datasets import operations


def table_extract(inputs, settings, context):
    return operations.table_extract(inputs, settings, context.parameters,
        verify_certificate=getattr(context, "verify_validation_certificate", None))


def table_interpret(inputs, settings, context):
    return operations.table_interpret(inputs, settings, context.parameters,
        verify_certificate=getattr(context, "verify_validation_certificate", None))


def observations_validate(inputs, settings, context):
    return operations.observations_validate(inputs, settings, context.parameters,
        verify_certificate=getattr(context, "verify_validation_certificate", None))


def observations_select(inputs, settings, context):
    return operations.observations_select(inputs, settings, context.parameters,
        verify_certificate=getattr(context, "verify_validation_certificate", None))


def observations_resolve_revisions(inputs, settings, context):
    return operations.observations_resolve_revisions(inputs, settings, context.parameters,
        verify_certificate=getattr(context, "verify_validation_certificate", None))


def standardise(inputs, settings, context):
    from stratbox.shared.errors import StratboxValueError
    raise StratboxValueError('statistics.unknown_source')


def observations_align(inputs, settings, context):
    return operations.observations_align(inputs, settings, context.parameters,
        verify_certificate=getattr(context, "verify_validation_certificate", None))


def observations_merge(inputs, settings, context):
    return operations.observations_merge(inputs, settings, context.parameters,
        verify_certificate=getattr(context, "verify_validation_certificate", None))
