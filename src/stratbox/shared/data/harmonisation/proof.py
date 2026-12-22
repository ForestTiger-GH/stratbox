"""Property-level provenance. An identity is evidence, never runtime authority."""
from dataclasses import dataclass, field
from decimal import Decimal
from collections.abc import Mapping
from types import MappingProxyType

from stratbox.shared.data.codecs.identity import fingerprint
from stratbox.shared.data.datasets.coverage import identifiers
from stratbox.shared.errors import StratboxValueError


def exact(value):
    return type(value) is int or (type(value) is Decimal and value.is_finite())


def positive_scale(value):
    if not exact(value) or value <= 0:
        raise StratboxValueError('statistics.invalid_quantity')
    return value


def reference_map(values):
    """Dependency name to exact edition identity, only for editions actually used."""
    if not isinstance(values, Mapping):
        raise StratboxValueError('statistics.invalid_reference')
    result = {}
    for key, value in values.items():
        identifiers((key,))
        identifiers((value,))
        result[key] = value
    return MappingProxyType(dict(sorted(result.items())))


@dataclass(frozen=True, slots=True)
class PropertyReceipt:
    """One applied property and the subset, input evidence and output it covers."""
    __semantic_type_id__ = 'statistics.property_receipt'
    native_identity: str
    subset: str
    property_id: str
    method_digest: str
    definition: str
    coverage_identity: str
    output_identity: str
    references: Mapping[str, str] = field(default_factory=dict)
    prerequisites: Mapping[str, str] = field(default_factory=dict)
    input_basis: str = 'native'
    output_basis: str = 'native'
    input_unit: str = ''
    output_unit: str = ''
    input_scale: int | Decimal = 1
    output_scale: int | Decimal = 1

    def __post_init__(self):
        for name in ('native_identity', 'subset', 'property_id', 'method_digest', 'definition',
                     'coverage_identity', 'output_identity', 'input_basis', 'output_basis'):
            identifiers((getattr(self, name),))
        for name in ('references', 'prerequisites'):
            object.__setattr__(self, name, reference_map(getattr(self, name)))
        if self.property_id in self.prerequisites or self.output_identity == self.native_identity:
            raise StratboxValueError('statistics.receipt_mismatch')
        positive_scale(self.input_scale)
        positive_scale(self.output_scale)
        if (type(self.input_unit) is not str or type(self.output_unit) is not str
                or bool(self.input_unit) != bool(self.output_unit)
                or self.property_id == 'quantity' and not self.input_unit):
            raise StratboxValueError('statistics.invalid_quantity')

    @property
    def identity(self):
        return fingerprint(self)
