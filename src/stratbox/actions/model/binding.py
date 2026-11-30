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


@dataclass(frozen=True, slots=True)
class LogicalOutputPolicy:
    """Finite, sealed rules for attribution and accepted evidence authority."""
    kind: str = 'preserve'
    input_name: str | None = None
    output_names: tuple[str, ...] = ()
    request_output: str | None = None
    authority: str = 'none'
    ignore_settings: bool = False
    ignore_target: bool = False
    neutral_parameters: tuple[str, ...] = ()

    def __post_init__(self):
        if type(self.ignore_settings) is not bool or self.ignore_settings and self.kind != 'acquisition':
            raise StratboxValueError('binding.invalid_ports')
        neutral = tuple(self.neutral_parameters)
        if (type(self.ignore_target) is not bool
                or len(set(neutral)) != len(neutral)
                or any(not isinstance(name, str) or not name for name in neutral)
                or self.kind == 'preserve' and (self.ignore_target or neutral)):
            raise StratboxValueError('binding.invalid_ports')
        if self.kind not in {'preserve', 'acquisition', 'material_binding'}:
            raise StratboxValueError('binding.invalid_ports')
        if self.authority not in {'none', 'acquisition', 'delivered_acquisition',
                                  'identification', 'inspection', 'validation', 'retention'}:
            raise StratboxValueError('binding.invalid_ports')
        names = tuple(self.output_names)
        if len(names) != len(set(names)) or any(not isinstance(name, str) or not name for name in names):
            raise StratboxValueError('binding.invalid_ports')
        if self.kind != 'preserve' and (not isinstance(self.input_name, str) or not self.input_name or not names):
            raise StratboxValueError('binding.invalid_ports')
        if self.request_output is not None and (self.kind != 'acquisition' or not isinstance(self.request_output, str) or not self.request_output):
            raise StratboxValueError('binding.invalid_ports')
        object.__setattr__(self, 'output_names', names)
        object.__setattr__(self, 'neutral_parameters', neutral)

    def validate_ports(self, inputs, outputs):
        if (self.input_name is not None and self.input_name not in inputs
                or set(self.output_names) - outputs.keys()
                or self.request_output is not None and self.request_output not in outputs):
            raise StratboxValueError('binding.invalid_ports')
