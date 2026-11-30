"""Prepare numerical histories and qualify typed seasonal adjustment results."""
from __future__ import annotations
from stratbox.shared.errors.failures import ExecutionFailure
from stratbox.shared.data.codecs.identity import fingerprint
from stratbox.shared.data.timeseries_operations import timeseries_validate, validate_adjustment


def timeseries_adjust(inputs, settings, parameters, context):
    timeseries_validate(inputs, settings, parameters)
    provider = context.provider("seasonal_adjustment")
    original = inputs["series"]
    result = provider.adjust(original, settings=settings, checkpoint=context.checkpoint)
    validate_adjustment(result, settings)
    if result.input_identity != fingerprint(original): raise ExecutionFailure("timeseries.adjustment_input_mismatch")
    return {"adjustment": result}
