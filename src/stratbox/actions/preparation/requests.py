"""Immutable received arguments for one preparation path."""
from stratbox.shared.errors import StratboxTypeError, StratboxValueError
from dataclasses import dataclass, field
from collections.abc import Mapping
from stratbox.actions.model.immutable import freeze, freeze_bindings
from stratbox.actions.model.invocation import ExecutionConstraints


@dataclass(frozen=True, slots=True)
class InvocationRequest:
    action_id: str
    inputs: Mapping[str, object] = field(default_factory=dict)
    parameters: Mapping[str, object] = field(default_factory=dict)
    target: object = None
    outputs: tuple[str, ...] | None = None
    constraints: ExecutionConstraints = field(default_factory=ExecutionConstraints)
    anchor: str | None = None

    def __post_init__(self):
        if not isinstance(self.action_id, str) or not self.action_id:
            raise StratboxTypeError('invocation.action_required')
        if (not isinstance(self.inputs, Mapping) or not isinstance(self.parameters, Mapping)
                or any(not isinstance(name, str) or not name for name in (*self.inputs, *self.parameters))):
            raise StratboxTypeError('metadata.string_keys_required')
        from stratbox.actions.model.targets import SeriesTarget, FeedTarget, CalculationTarget, ProductTarget
        if self.target is not None:
            if not isinstance(self.target, (str, SeriesTarget, FeedTarget, CalculationTarget, ProductTarget)):
                raise StratboxTypeError('invocation.target_invalid')
            identifier = self.target if isinstance(self.target, str) else self.target.id
            if not isinstance(identifier, str) or not identifier:
                raise StratboxValueError('invocation.target_invalid')
        object.__setattr__(self, 'inputs', freeze_bindings(self.inputs))
        object.__setattr__(self, 'parameters', freeze(self.parameters))
        object.__setattr__(self, 'target', freeze(self.target, _typed=True))
        if self.outputs is not None:
            if not isinstance(self.outputs, (tuple, list)):
                raise StratboxTypeError('invocation.outputs_invalid')
            outputs = tuple(self.outputs)
            if any(not isinstance(name, str) or not name for name in outputs) or len(outputs) != len(set(outputs)):
                raise StratboxValueError('invocation.outputs_invalid')
            object.__setattr__(self, 'outputs', outputs)
        if isinstance(self.constraints, Mapping):
            if self.constraints.keys() - ExecutionConstraints.__dataclass_fields__.keys():
                raise StratboxValueError('invocation.constraints_invalid')
            object.__setattr__(self, 'constraints', ExecutionConstraints(**self.constraints))
        if not isinstance(self.constraints, ExecutionConstraints):
            raise StratboxTypeError('invocation.constraints_invalid')
        if self.anchor is not None and (not isinstance(self.anchor, str) or not self.anchor or len(self.anchor) > 128):
            raise StratboxValueError('intent.anchor_invalid')
