"""Pure access to immutable definition settings and explicit caller parameters."""
from collections.abc import Mapping


def field_value(value, name, default=None):
    return value.get(name, default) if isinstance(value, Mapping) else getattr(value, name, default)


def parameter(parameters, settings, name, default=None):
    return parameters.get(name, field_value(settings, name, default))
