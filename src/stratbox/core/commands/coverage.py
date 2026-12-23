"""Observation requires an authored domain method."""
from stratbox.shared.errors import StratboxValueError


def observe(inputs, settings, context):
    raise StratboxValueError('statistics.unknown_source')
