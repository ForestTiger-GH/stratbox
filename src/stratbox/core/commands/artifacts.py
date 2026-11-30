"""Bound adapters for immutable retention and conditional materialization."""
import stratbox.core.publication.artifacts as mechanisms


def artifact_commit(inputs, settings, context):
    return mechanisms.artifact_commit(inputs, settings, context.parameters, context)


def artifact_materialize(inputs, settings, context):
    return mechanisms.artifact_materialize(inputs, settings, context.parameters, context)


def artifact_reconcile(inputs, settings, context):
    return mechanisms.artifact_reconcile(inputs, settings, context.parameters, context)
