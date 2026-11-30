"""Bound adapters for datasets mechanisms."""
import stratbox.core.storage.datasets.operations as mechanisms


def dataset_ingest(inputs, settings, context):
    return mechanisms.dataset_ingest(inputs, settings, context.parameters, context)


def dataset_query(inputs, settings, context):
    return mechanisms.dataset_query(inputs, settings, context.parameters, context)
