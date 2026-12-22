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
    from stratbox.shared.data.datasets.statistical import StatisticalTable
    from stratbox.shared.errors import StratboxValueError
    if isinstance(inputs['dataset'], StatisticalTable):
        # Only an explicitly bound domain method may interpret native statistical roles.
        raise StratboxValueError('formula.expression_not_admitted')
    return mechanisms.calculate_formula(inputs, settings, context.parameters)
