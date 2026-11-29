"""Finite declarative rules for source and representation specialization."""
from stratbox.shared.errors import StratboxValueError
from dataclasses import dataclass


@dataclass(frozen=True, slots=True)
class SourceBindingPolicy:
    asserted_inputs: tuple[str, ...] = ()
    identified_inputs: tuple[str, ...] = ()
    identified_outputs: tuple[str, ...] = ()
    specialization_inputs: tuple[str, ...] = ()
    bind_target: bool = True

    def __post_init__(self):
        for name in ('asserted_inputs', 'identified_inputs', 'identified_outputs', 'specialization_inputs'):
            items = tuple(getattr(self, name))
            if len(set(items)) != len(items) or any(not isinstance(item, str) or not item for item in items):
                raise StratboxValueError('binding.invalid_ports')
            object.__setattr__(self, name, items)
        if set(self.asserted_inputs) & set(self.identified_inputs):
            raise StratboxValueError('binding.conflicting_attribution')


@dataclass(frozen=True, slots=True)
class CarrierOutputPolicy:
    port: str = 'material'
    placement_parameter: str = 'placement'
    retained_input: str = 'retained'
    buffered_value_types: tuple[type, ...] = ()

    def __post_init__(self):
        if not self.port or not self.placement_parameter or not self.buffered_value_types:
            raise StratboxValueError('binding.invalid_carrier_policy')
        object.__setattr__(self, 'buffered_value_types', tuple(self.buffered_value_types))
