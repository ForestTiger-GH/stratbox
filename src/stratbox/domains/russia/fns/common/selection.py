"""Resolve the finite input scope shared by decoding and native interpretation."""
from stratbox.domains.russia.fns.common.bindings import BINDINGS
from stratbox.domains.russia.fns.common.indicators import INDICATORS, SME
from stratbox.shared.errors import StratboxValueError


def selection(parameters, metadata=None):
    """The interpretation may narrow a supplied extraction, never silently widen it."""
    prior = metadata or {}
    fields = tuple(parameters.get('fields') or prior.get('fields') or ())
    scope = parameters.get('statistical_selection', prior.get('statistical_selection'))
    if (any(type(field) is not str for field in fields) or len(set(fields)) != len(fields)
            or prior.get('fields') and set(fields) - set(prior['fields'])):
        raise StratboxValueError('statistics.invalid_selection')
    if scope is not None and prior.get('statistical_selection') not in (None, scope):
        raise StratboxValueError('statistics.invalid_selection')
    return fields, scope


def native_roles(series, fields, scope, day=None):
    if scope is None:
        return fields
    if day is not None and scope.as_of is not None and scope.as_of != day:
        raise StratboxValueError('statistics.invalid_selection')
    actual = day or scope.as_of
    if ('level' in scope.dimensions and 'geographic_level' in scope.dimensions
            or series != SME and {'level', 'geographic_level'} & scope.dimensions.keys()):
        raise StratboxValueError('statistics.invalid_selection')
    admitted = {indicator.id for indicator in INDICATORS if scope.use in indicator.allowed_uses}
    matched = tuple(item for item in BINDINGS
        if item.series == series and item.indicator_id in admitted
        and (actual is None or item.applies(actual))
        and (not scope.indicators or item.indicator_id in scope.indicators)
        and (not scope.roles or item.native_role in scope.roles)
        and all(item.dimension_values.get(key) == value for key, value in scope.dimensions.items()
                if key not in ('geographic_level', 'level')))
    roles = tuple(dict.fromkeys(item.native_role for item in matched))
    if (not roles or set(scope.roles) - set(roles) or fields and set(fields) - set(roles)
            or set(scope.indicators) - {item.indicator_id for item in matched}):
        raise StratboxValueError('statistics.invalid_selection')
    return fields or roles
