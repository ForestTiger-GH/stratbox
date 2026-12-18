"""Authoring graphs; control structures carry no publisher implementation."""
from stratbox.shared.errors import StratboxValueError
from dataclasses import dataclass, field, replace
from decimal import Decimal
from math import isfinite
from collections.abc import Mapping
from stratbox.actions.model.contracts import SemanticPredicate
from stratbox.actions.model.references import projection_path as control_path
from stratbox.actions.model.immutable import freeze, freeze_bindings
from stratbox.shared.data.qualifications import QualificationRequirement
from stratbox.shared.execution import DEFAULT_PARALLELISM

@dataclass(frozen=True, slots=True)
class InputRef:
    name: str
    path: str = ''

@dataclass(frozen=True, slots=True)
class ParameterRef:
    name: str
    path: str = ''

@dataclass(frozen=True, slots=True)
class TargetRef:
    name: str = 'target'

@dataclass(frozen=True, slots=True)
class OutputRef:
    step: str
    port: str = 'value'
    path: str = ''

def control_scalar(value):
    kind = type(value)
    return (kind in {bool, int, str, type(None)} or kind is float and isfinite(value)
            or kind is Decimal and value.is_finite())


def control_qualifications(requirements):
    requirements = tuple(requirements)
    if any(not isinstance(requirement, QualificationRequirement)
           or set(requirement.allowed_outcomes) - {'pass', 'conditional'}
           for requirement in requirements):
        raise StratboxValueError('qualification.requirement_invalid')
    return requirements


def control_parts(value, path=''):
    """Split the authored binding from its qualification subject and projection."""
    explicit = isinstance(value, ControlInput)
    operand = value.value if explicit else value
    projection = value.path if explicit else ''
    qualifications = value.qualifications if explicit else ()
    basis_projection = ''
    if isinstance(operand, (InputRef, ParameterRef, OutputRef)):
        control_path(operand.path)
        if isinstance(operand, OutputRef):
            origin = f'output:{operand.step}:{operand.port}'
        elif isinstance(operand, InputRef):
            origin = f'input:{operand.name}'
        else:
            origin = f'parameter:{operand.name}'
        if explicit:
            basis_projection = operand.path
        else:
            projection = operand.path
        operand = replace(operand, path='')
    elif isinstance(operand, TargetRef):
        origin = f'target:{operand.name}'
    else:
        origin = 'literal'
    control_path(path)
    return operand, basis_projection, '.'.join(filter(None, (projection, path))), qualifications, origin


def repeat_predicate(predicate):
    if predicate is None:
        return SemanticPredicate('converged', 'equals', True)
    if type(predicate) is not SemanticPredicate:
        raise StratboxValueError('predicate.invalid_operator')
    control_path(predicate.path)
    expected = predicate.expected
    if predicate.operator in {'equals', 'contains'}:
        valid = control_scalar(expected)
    elif predicate.operator == 'one_of':
        valid = (type(expected) in {tuple, frozenset} and len(expected) <= 10000
                 and all(control_scalar(item) for item in expected))
    elif predicate.operator in {'minimum', 'maximum'}:
        valid = type(expected) in {int, float, Decimal} and control_scalar(expected)
    else:
        valid = predicate.operator == 'nonempty'
    if not valid:
        raise StratboxValueError('graph.control_invalid')
    return predicate


@dataclass(frozen=True, slots=True)
class ControlInput:
    """A graph operand and its optional positive canonical requirements."""
    value: object
    path: str = ''
    qualifications: tuple[QualificationRequirement, ...] = ()

    def __post_init__(self):
        control_path(self.path)
        object.__setattr__(self, 'value', freeze(self.value, _typed=True))
        object.__setattr__(self, 'qualifications', control_qualifications(self.qualifications))


@dataclass(frozen=True, slots=True)
class Condition:
    value: object
    equals: object = True
    path: str = ''

    def __post_init__(self):
        control_path(self.path)
        object.__setattr__(self, 'value', freeze(self.value, _typed=True))
        if not control_scalar(self.equals):
            raise StratboxValueError('graph.control_invalid')

@dataclass(frozen=True, slots=True)
class Call:
    step_id: str
    action_id: str
    inputs: Mapping[str, object] = field(default_factory=dict)
    parameters: Mapping[str, object] = field(default_factory=dict)
    target: object = field(default_factory=TargetRef)
    depends_on: tuple[str, ...] = ()
    condition: Condition | None = None
    required: bool = True

    def __post_init__(self):
        object.__setattr__(self, 'inputs', freeze_bindings(self.inputs))
        object.__setattr__(self, 'parameters', freeze(self.parameters))
        object.__setattr__(self, 'depends_on', tuple(self.depends_on))

@dataclass(frozen=True, slots=True)
class MapCall:
    step_id: str
    action_id: str
    items: object
    item_input: str = 'item'
    inputs: Mapping[str, object] = field(default_factory=dict)
    parameters: Mapping[str, object] = field(default_factory=dict)
    target: object = field(default_factory=TargetRef)
    max_items: int = 10000
    window: int = DEFAULT_PARALLELISM
    completion: str = 'all_selected'
    output_port: str = 'dataset'
    required: bool = True
    condition: Condition | None = None

    def __post_init__(self):
        if (type(self.max_items) is not int or self.max_items < 0
                or type(self.window) is not int or self.window < 1
                or self.completion not in {'all_selected', 'eligible_subset'}):
            raise StratboxValueError('graph.invalid_map')
        object.__setattr__(self, 'items', freeze(self.items, _typed=True))
        object.__setattr__(self, 'inputs', freeze_bindings(self.inputs))
        object.__setattr__(self, 'parameters', freeze(self.parameters))

@dataclass(frozen=True, slots=True)
class RepeatUntil:
    step_id: str
    body: object
    initial: object
    state_input: str = 'state'
    state_output: str = 'state'
    stop: object = None
    max_passes: int = 100
    required: bool = True
    inputs: Mapping[str, object] = field(default_factory=dict)
    condition: Condition | None = None
    state_qualifications: tuple[QualificationRequirement, ...] = field(default=(), kw_only=True)

    def __post_init__(self):
        if type(self.max_passes) is not int or self.max_passes < 1:
            raise StratboxValueError('graph.invalid_repeat_limit')
        object.__setattr__(self, 'initial', freeze(self.initial, _typed=True))
        object.__setattr__(self, 'stop', repeat_predicate(self.stop))
        object.__setattr__(self, 'state_qualifications', control_qualifications(self.state_qualifications))
        object.__setattr__(self, 'inputs', freeze_bindings(self.inputs))

@dataclass(frozen=True, slots=True)
class CollectCall:
    step_id: str
    items: tuple[object, ...]
    required: bool = True
    condition: Condition | None = None
    optional_items: frozenset[int] = frozenset()
    min_items: int = 0
    completion: str = 'all_selected'

    def __post_init__(self):
        object.__setattr__(self, 'items', freeze(tuple(self.items), _typed=True))
        object.__setattr__(self, 'optional_items', frozenset(self.optional_items))
        if type(self.min_items) is not int or not 0<=self.min_items<=len(self.items):
            raise StratboxValueError('graph.invalid_collection_minimum')
        if self.completion not in {'all_selected', 'eligible_subset', 'diagnostic'}:
            raise StratboxValueError('graph.invalid_collection_completion')
        if any(type(index) is not int or not 0<=index<len(self.items) for index in self.optional_items):
            raise StratboxValueError('graph.invalid_optional_member')

@dataclass(frozen=True, slots=True)
class GraphBody:
    steps: tuple[object, ...]
    outputs: Mapping[str, object] = field(default_factory=dict)
    required_checks: tuple[str, ...] = ()
    required_effects: tuple[str, ...] = ()
    required_completions: tuple[str, ...] = ()

    def __post_init__(self):
        object.__setattr__(self, 'steps', tuple(self.steps))
        object.__setattr__(self, 'outputs', freeze_bindings(self.outputs))
        for name in ('required_checks', 'required_effects', 'required_completions'):
            object.__setattr__(self, name, tuple(getattr(self, name)))
        names = tuple(step.step_id for step in self.steps)
        if len(names) != len(set(names)): raise StratboxValueError('graph.duplicate_step')
        for roots in (self.required_checks, self.required_effects, self.required_completions):
            if not set(roots) <= set(names): raise StratboxValueError('graph.unknown_obligation')


@dataclass(frozen=True, slots=True)
class DispatchCall:
    step_id: str
    selector: object
    alternatives: Mapping[str, str]
    inputs: Mapping[str, object] = field(default_factory=dict)
    parameters: Mapping[str, object] = field(default_factory=dict)
    target: object = field(default_factory=TargetRef)
    input_name: str = 'material'
    output_port: str = 'dataset'
    required: bool = True
    condition: Condition | None = None
    selector_kind: str = 'material_format'
    forwarded: object = None
    alternative_parameters: Mapping[str, Mapping[str, object]] = field(default_factory=dict, kw_only=True)
    omitted_inputs: Mapping[str, tuple[str, ...]] = field(default_factory=dict, kw_only=True)

    def __post_init__(self):
        object.__setattr__(self, 'selector', freeze(self.selector, _typed=True))
        object.__setattr__(self, 'alternatives', freeze(self.alternatives))
        object.__setattr__(self, 'inputs', freeze_bindings(self.inputs))
        object.__setattr__(self, 'parameters', freeze(self.parameters))
        object.__setattr__(self, 'forwarded', freeze(self.forwarded, _typed=True))
        if (set(self.alternative_parameters) | set(self.omitted_inputs)) - self.alternatives.keys():
            raise StratboxValueError('graph.unknown_dispatch_alternative')
        object.__setattr__(self, 'alternative_parameters', freeze(self.alternative_parameters))
        object.__setattr__(self, 'omitted_inputs', freeze(self.omitted_inputs))
