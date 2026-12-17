"""Bound numerical history and adjustment adapters."""
import stratbox.shared.data.timeseries_operations as mechanisms


def timeseries_prepare(inputs, settings, context):
    return mechanisms.timeseries_prepare(inputs, settings, context.parameters)


def timeseries_partition(inputs, settings, context):
    return mechanisms.timeseries_partition(inputs, settings, context.parameters)


def timeseries_validate(inputs, settings, context):
    return mechanisms.timeseries_validate(inputs, settings, context.parameters)


def timeseries_diagnose(inputs, settings, context):
    return mechanisms.timeseries_diagnose(inputs, settings, context.parameters)


def timeseries_adjust(inputs, settings, context):
    from stratbox.core.processing.adjustment import timeseries_adjust as adjust
    return adjust(inputs, settings, context.parameters, context)


def timeseries_aggregate(inputs, settings, context):
    from stratbox.shared.data.period_conversion import convert_series
    series, evidence = convert_series(inputs['series'], inputs['conversion'],
                                      checkpoint=context.checkpoint)
    return {'series': series, 'periods': evidence, 'assessment': series.assessment}
