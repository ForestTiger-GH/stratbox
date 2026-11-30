"""Bound adapters for pure exact observation calculations."""
import stratbox.shared.data.datasets.calculations as mechanisms


def observations_compare(inputs, settings, context):
    return mechanisms.observations_compare(inputs, settings, context.parameters)


def calculate_change(inputs, settings, context):
    return mechanisms.calculate_change(inputs, settings, context.parameters)


def calculate_index(inputs, settings, context):
    return mechanisms.calculate_index(inputs, settings, context.parameters)


def calculate_flow(inputs, settings, context):
    return mechanisms.calculate_flow(inputs, settings, context.parameters)


def calculate_ratio(inputs, settings, context):
    return mechanisms.calculate_ratio(inputs, settings, context.parameters)


def calculate_formula(inputs, settings, context):
    return mechanisms.calculate_formula(inputs, settings, context.parameters)
