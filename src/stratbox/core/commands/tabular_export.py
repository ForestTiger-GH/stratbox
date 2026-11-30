"""Bound adapters for tabular export mechanisms."""
import stratbox.core.formats.tabular_export as mechanisms


def dbf_export_csv(inputs, settings, context):
    return mechanisms.dbf_export_csv(inputs, settings, context.parameters, context)
