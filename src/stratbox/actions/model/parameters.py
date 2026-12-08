"""Typed caller parameters, distinct from domain-owned method settings."""
from stratbox.shared.errors import StratboxTypeError, StratboxValueError
from collections.abc import Mapping
from dataclasses import dataclass, replace
from enum import Enum
from math import isfinite

from stratbox.actions.model.immutable import freeze


class _Absent(Enum):
    VALUE = 'absent'


ABSENT = _Absent.VALUE


@dataclass(frozen=True, slots=True)
class ParameterContract:
    """One named parameter's accepted values and semantic default."""
    value_type: object = object
    default: object = ABSENT
    required: bool = False
    choices: tuple = ()
    minimum: int | float | None = None
    maximum: int | float | None = None
    nullable: bool = False
    sensitivity: str = 'public'
    role: str = 'option'
    description: str = ''

    def __post_init__(self):
        types = self.value_type if isinstance(self.value_type, tuple) else (self.value_type,)
        if not types or any(not isinstance(value, type) for value in types):
            raise StratboxTypeError('parameter.invalid_type')
        if self.required and self.default is not ABSENT:
            raise StratboxValueError('parameter.required_default')
        if self.sensitivity not in {'public', 'sensitive', 'secret'} or not self.role:
            raise StratboxValueError('parameter.invalid_metadata')
        if self.minimum is not None and self.maximum is not None and self.minimum > self.maximum:
            raise StratboxValueError('parameter.invalid_range')
        object.__setattr__(self, 'choices', tuple(freeze(self.choices)))
        object.__setattr__(self, 'default', freeze(self.default))
        if self.default is not ABSENT:
            self.validate(self.default)

    def validate(self, value):
        if value is None:
            if self.nullable:
                return value
            raise StratboxTypeError('parameter.type_mismatch')
        types = self.value_type if isinstance(self.value_type, tuple) else (self.value_type,)
        if not isinstance(value, types) or (isinstance(value, bool) and bool not in types and object not in types):
            raise StratboxTypeError('parameter.type_mismatch')
        if type(value) is float and not isfinite(value):
            raise StratboxValueError('parameter.nonfinite')
        if self.choices and value not in self.choices:
            raise StratboxValueError('parameter.choice')
        if self.minimum is not None and value < self.minimum:
            raise StratboxValueError('parameter.minimum')
        if self.maximum is not None and value > self.maximum:
            raise StratboxValueError('parameter.maximum')
        return value


def merge_parameter_contracts(left, right):
    """Intersect accepted values so every consumer keeps its restrictions."""
    if left == right:
        return left
    left_types = left.value_type if isinstance(left.value_type, tuple) else (left.value_type,)
    right_types = right.value_type if isinstance(right.value_type, tuple) else (right.value_type,)
    types = []
    for first in left_types:
        for second in right_types:
            if first is bool and second not in (bool, object) or second is bool and first not in (bool, object):
                continue
            narrower = first if issubclass(first, second) else second if issubclass(second, first) else None
            if narrower is not None and narrower not in types:
                types.append(narrower)
    if not types:
        raise StratboxValueError('parameter.conflicting_contract')
    required = left.required or right.required
    if left.default is not ABSENT and right.default is not ABSENT and left.default != right.default:
        raise StratboxValueError('parameter.conflicting_contract')
    default = ABSENT if required else right.default if left.default is ABSENT else left.default
    choices = tuple(value for value in left.choices if value in right.choices) if left.choices and right.choices else left.choices or right.choices
    if left.choices and right.choices and not choices:
        raise StratboxValueError('parameter.conflicting_contract')
    minima = tuple(value for value in (left.minimum, right.minimum) if value is not None)
    maxima = tuple(value for value in (left.maximum, right.maximum) if value is not None)
    rank = {'public': 0, 'sensitive': 1, 'secret': 2}
    return replace(left, value_type=types[0] if len(types) == 1 else tuple(types),
        default=default, required=required, nullable=left.nullable and right.nullable,
        choices=choices, minimum=max(minima) if minima else None, maximum=min(maxima) if maxima else None,
        sensitivity=max((left.sensitivity, right.sensitivity), key=rank.get),
        description=left.description or right.description)


def normalize_parameters(contracts, values=None, *, reject_unknown=True):
    """Validate explicit caller values; absence and an explicit None stay distinct."""
    return freeze(effective_parameters(contracts, values, reject_unknown=reject_unknown))


def effective_parameters(contracts, values=None, *, reject_unknown=True):
    """Select validated values and defaults while preserving their ownership."""
    values = {} if values is None else values
    if not isinstance(values, Mapping):
        raise StratboxTypeError('parameter.mapping_required')
    if reject_unknown and set(values) - contracts.keys():
        raise StratboxValueError('parameter.unknown')
    result = {}
    for name, contract in contracts.items():
        if not isinstance(contract, ParameterContract):
            raise StratboxTypeError('parameter.contract_required')
        if name in values:
            value = values[name]
            # References are checked by the compiler and again at execution.
            if type(value).__module__.startswith('stratbox.actions.') and type(value).__name__ in {
                    'ValueRef', 'TemplateInput', 'ParameterRef', 'OutputRef', 'InputRef', 'GuardedValue'}:
                result[name] = value
            else:
                result[name] = contract.validate(value)
        elif contract.default is not ABSENT:
            result[name] = contract.default
        elif contract.required:
            raise StratboxValueError('parameter.required')
    return result
