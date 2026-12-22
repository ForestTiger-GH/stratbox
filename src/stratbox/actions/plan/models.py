"""Pure physical plan and retained logical acceptance scopes."""
from stratbox.shared.errors import StratboxTypeError, StratboxValueError
from dataclasses import dataclass, field
from collections.abc import Mapping
from stratbox.actions.model import Condition, ControlInput, PortContract, AcceptanceContract, SourceRequirement, MethodRef, ReuseContract
from stratbox.actions.model.graph import control_qualifications, control_scalar, repeat_predicate
from stratbox.actions.model.references import projection_path as control_path
from stratbox.shared.data.qualifications import QualificationRequirement
from stratbox.actions.model.immutable import freeze, freeze_bindings, WeaklyReferencable
from stratbox.actions.model.invocation import ExecutionConstraints
from stratbox.shared.errors import DiagnosticContract
from stratbox.actions.model.binding import LogicalOutputPolicy
from stratbox.actions.model.access import AccessRequirement, EvidenceRequirement, normalize_access_requirements, normalize_evidence_requirements
from stratbox.actions.model.transitions import Function, Need, Produces, Obligation
from stratbox.actions.model.fulfillment import FulfillmentRule, validate_fulfillment
from stratbox.shared.data.expectations import ExpectationSet
from stratbox.actions.model.reuse import validate_command_reuse
from stratbox.shared.execution import DEFAULT_PARALLELISM


PLAN_SCHEMA_EPOCH = 7


def _freeze_controls(task):
    """Detach authored collections without traversing a shared plan template."""
    for name in ('deps', 'guards', 'input_guards'):
        object.__setattr__(task, name, tuple(getattr(task, name)))
    object.__setattr__(task, 'condition', prepared_conditions(task.condition, task.task_id))

@dataclass(frozen=True, slots=True)
class OutputGuard:
    scope_id: str
    port: str

@dataclass(frozen=True, slots=True)
class InputGuard:
    value: object
    contract: PortContract
    owner: str | None = field(default=None, kw_only=True)
    port: str | None = field(default=None, kw_only=True)

@dataclass(frozen=True, slots=True)
class ValueRef:
    task_id: str
    port: str = 'value'
    path: str = ''

@dataclass(frozen=True, slots=True)
class TemplateInput:
    name: str

@dataclass(frozen=True, slots=True)
class ControlSource:
    reference: object
    projection: str = ''
    guards: tuple[OutputGuard, ...] = ()
    qualifications: tuple[QualificationRequirement, ...] = ()
    origin: str = ''
    basis_projection: str = field(default='', kw_only=True)
    scope_use: OutputGuard | None = field(default=None, kw_only=True)

    def __post_init__(self):
        control_path(self.projection)
        control_path(self.basis_projection)
        if isinstance(self.reference, ValueRef):
            control_path(self.reference.path)
        guards = tuple(self.guards)
        if (not isinstance(self.origin, str) or any(type(guard) is not OutputGuard for guard in guards)
                or self.scope_use is not None and self.scope_use not in guards):
            raise StratboxValueError('graph.control_invalid')
        object.__setattr__(self, 'reference', freeze(self.reference, _typed=True))
        object.__setattr__(self, 'guards', guards)
        object.__setattr__(self, 'qualifications', control_qualifications(self.qualifications))


@dataclass(frozen=True, slots=True)
class PreparedCondition:
    site_id: str
    source: ControlSource
    expected: object = True

    def __post_init__(self):
        if (not isinstance(self.site_id, str) or not self.site_id or not isinstance(self.source, ControlSource)
                or not control_scalar(self.expected)):
            raise StratboxValueError('graph.control_invalid')
        object.__setattr__(self, 'expected', freeze(self.expected, _typed=True))


def control_source(value, path=''):
    """Normalize direct plan declarations before they can be sealed."""
    if isinstance(value, ControlSource):
        return value
    if isinstance(value, ControlInput):
        return ControlSource(value.value, '.'.join(filter(None, (value.path, path))),
                             qualifications=value.qualifications)
    return ControlSource(value, path)


def prepared_conditions(value, site_id):
    conditions = () if value is None else value if isinstance(value, tuple) else (value,)
    result = []
    for index, condition in enumerate(conditions):
        if isinstance(condition, PreparedCondition):
            result.append(condition)
        elif isinstance(condition, Condition):
            name = site_id if len(conditions) == 1 else f'{site_id}:condition:{index}'
            result.append(PreparedCondition(name, control_source(condition.value, condition.path), condition.equals))
        else:
            raise StratboxValueError('graph.control_invalid')
    return tuple(result)


@dataclass(frozen=True, slots=True)
class BoundCommand:
    id: str
    method: MethodRef
    settings: object
    inputs: Mapping[str, PortContract]
    outputs: Mapping[str, PortContract]
    parameters: Mapping[str, object] = field(default_factory=dict)
    resources: Mapping[str, int] = field(default_factory=dict)
    effects: frozenset[str] = frozenset()
    required_providers: frozenset[str] = frozenset()
    reuse: ReuseContract = field(default_factory=ReuseContract)
    source_requirements: tuple[SourceRequirement, ...] = ()
    acceptance: AcceptanceContract = field(default_factory=AcceptanceContract)
    optional_providers: frozenset[str] = frozenset()
    target: object = None
    scientific_limitations: tuple[str, ...] = ()
    diagnostic_contract: DiagnosticContract = field(default_factory=DiagnosticContract, kw_only=True)
    parameter_contracts: Mapping[str, object] = field(default_factory=dict, kw_only=True)
    action_stage: str | None = field(default=None, kw_only=True)
    data_stages: Mapping[str, str] = field(default_factory=dict, kw_only=True)
    applicability: object = field(default=None, kw_only=True)
    logical_output: LogicalOutputPolicy = field(default_factory=LogicalOutputPolicy, kw_only=True)
    qualified_method: bool = field(default=False, kw_only=True)
    settlement_only: bool = field(default=False, kw_only=True)
    semantic_rules: tuple = field(default=(), kw_only=True)
    qualification_producers: frozenset[str] = field(default=frozenset(), kw_only=True)
    fulfillment: tuple[FulfillmentRule, ...] = field(default=(), kw_only=True)
    access_requirements: tuple[AccessRequirement, ...] = field(default=(), kw_only=True)
    evidence_requirements: tuple[EvidenceRequirement, ...] = field(default=(), kw_only=True)

    def __post_init__(self):
        if not isinstance(self.logical_output, LogicalOutputPolicy) or type(self.qualified_method) is not bool:
            raise StratboxTypeError('binding.policy_required')
        self.logical_output.validate_ports(self.inputs, self.outputs)
        for name in ('settings','inputs','outputs','parameters','resources','parameter_contracts','data_stages'):
            object.__setattr__(self, name, freeze(getattr(self, name)))
        for name in ('effects', 'required_providers', 'optional_providers'):
            object.__setattr__(self, name, frozenset(getattr(self, name)))
        object.__setattr__(self, 'access_requirements', normalize_access_requirements(
            self.access_requirements, self.required_providers | self.optional_providers,
            self.inputs, self.parameter_contracts))
        object.__setattr__(self, 'evidence_requirements', normalize_evidence_requirements(
            self.evidence_requirements, self.inputs))
        if type(self.settlement_only) is not bool or self.settlement_only and not self.effects:
            raise StratboxValueError('binding.policy_required', context={'subject': 'settlement_only'})
        validate_command_reuse(self.reuse, self.effects, settlement_only=self.settlement_only)
        producers = frozenset(self.qualification_producers)
        if producers - {'expected_coverage', 'coverage_evaluated', 'artifact_representation', 'valid_observations',
                'product_composition', 'product_publication_eligibility', 'product_content_suitability',
                'product_member_binding', 'product_representation_binding'}:
            raise StratboxTypeError('qualification.producer_not_competent')
        object.__setattr__(self, 'qualification_producers', producers)
        from stratbox.shared.data.qualifications import RuleDefinition
        if any(not isinstance(rule, RuleDefinition) for rule in self.semantic_rules):
            raise StratboxTypeError('qualification.rule_unresolved')
        object.__setattr__(self, 'semantic_rules', tuple(self.semantic_rules))
        object.__setattr__(self, 'source_requirements', tuple(self.source_requirements))
        object.__setattr__(self, 'scientific_limitations', tuple(self.scientific_limitations))
        if any(not isinstance(code, str) or not code for code in self.scientific_limitations):
            raise StratboxValueError('plan.invalid_scientific_limitation')

    @property
    def command_id(self): return self.id

@dataclass(frozen=True, slots=True)
class CommandTask:
    task_id: str
    command: BoundCommand
    inputs: Mapping[str, object]
    deps: tuple[str, ...] = ()
    scope_id: str = ''
    condition: object = None
    required: bool = True
    guards: tuple[OutputGuard, ...] = ()
    input_guards: tuple[InputGuard, ...] = ()
    kind = 'command'

    def __post_init__(self):
        object.__setattr__(self, 'inputs', freeze_bindings(self.inputs))
        _freeze_controls(self)
    @property
    def dependencies(self): return self.deps

@dataclass(frozen=True, slots=True)
class MapTask:
    task_id: str
    template: object
    items: object
    item_input: str = 'item'
    item_output: str = 'dataset'
    window: int = DEFAULT_PARALLELISM
    max_items: int = 10000
    completion: str = 'all_selected'
    deps: tuple[str, ...] = ()
    scope_id: str = ''
    required: bool = True
    condition: object = None
    guards: tuple[OutputGuard, ...] = ()
    input_guards: tuple[InputGuard, ...] = ()
    kind = 'map'

    def __post_init__(self):
        if (type(self.window) is not int or self.window < 1
                or type(self.max_items) is not int or self.max_items < 0
                or self.completion not in {'all_selected', 'eligible_subset'}):
            raise StratboxValueError('plan.invalid_map_limits')
        object.__setattr__(self, 'items', control_source(self.items))
        _freeze_controls(self)
    @property
    def dependencies(self): return self.deps

@dataclass(frozen=True, slots=True)
class RepeatTask:
    task_id: str
    template: object
    initial: object
    state_input: str = 'state'
    state_output: str = 'state'
    stop: object = None
    max_passes: int = 100
    deps: tuple[str, ...] = ()
    scope_id: str = ''
    required: bool = True
    condition: object = None
    guards: tuple[OutputGuard, ...] = ()
    input_guards: tuple[InputGuard, ...] = ()
    state_qualifications: tuple[QualificationRequirement, ...] = field(default=(), kw_only=True)
    kind = 'repeat'

    def __post_init__(self):
        if type(self.max_passes) is not int or self.max_passes < 1:
            raise StratboxValueError('plan.invalid_repeat_limit')
        object.__setattr__(self, 'initial', control_source(self.initial))
        object.__setattr__(self, 'stop', repeat_predicate(self.stop))
        object.__setattr__(self, 'state_qualifications', control_qualifications(self.state_qualifications))
        _freeze_controls(self)
    @property
    def dependencies(self): return self.deps

@dataclass(frozen=True, slots=True)
class CollectTask:
    task_id: str
    items: tuple[object, ...]
    deps: tuple[str, ...] = ()
    scope_id: str = ''
    required: bool = True
    condition: object = None
    guards: tuple[OutputGuard, ...] = ()
    input_guards: tuple[InputGuard, ...] = ()
    optional_items: frozenset[int] = frozenset()
    min_items: int = 0
    item_guards: Mapping[int, tuple[OutputGuard, ...]] = field(default_factory=dict)
    completion: str = 'all_selected'
    kind = 'collect'

    def __post_init__(self):
        object.__setattr__(self, 'items', freeze(tuple(self.items), _typed=True))
        object.__setattr__(self, 'optional_items', frozenset(self.optional_items))
        # Index-keyed control metadata is intentionally not a string-keyed map.
        object.__setattr__(self, 'item_guards', freeze(self.item_guards, _typed=True))
        if type(self.min_items) is not int or not 0 <= self.min_items <= len(self.items):
            raise StratboxValueError('plan.invalid_collection_minimum')
        if self.completion not in {'all_selected', 'eligible_subset', 'diagnostic'}:
            raise StratboxValueError('plan.invalid_collection_completion')
        if any(type(i) is not int or not 0 <= i < len(self.items) for i in self.optional_items):
            raise StratboxValueError('plan.invalid_optional_member')
        _freeze_controls(self)
    @property
    def dependencies(self): return self.deps

@dataclass(frozen=True, slots=True)
class PreparedFulfillmentRule:
    rule: FulfillmentRule
    expectation: ExpectationSet | TemplateInput | ValueRef

    def __post_init__(self):
        if (not isinstance(self.rule, FulfillmentRule)
                or not isinstance(self.expectation, (ExpectationSet, TemplateInput, ValueRef))
                or isinstance(self.rule.expectation, ExpectationSet) and self.expectation != self.rule.expectation):
            raise StratboxValueError('expectation.invalid_evaluation_request')


@dataclass(frozen=True, slots=True)
class PreparedTransition:
    """Selected port claims. Values remain in the sealed task and guard bindings."""
    case: str
    digest: str
    function: Function
    target: str | None
    method: str | None
    inputs: tuple[Need, ...]
    outputs: tuple[Produces, ...]
    obligations: tuple[Obligation, ...]
    requested: tuple[str, ...]
    asset_id: str | None = None
    asset_aliases: tuple[str, ...] = ()
    source_profile: str | None = None
    profile: str | None = None
    profile_identity: str | None = None
    format: str | None = None
    period: object = None
    purpose: str | None = None
    binding_digest: str = ''

    def __post_init__(self):
        for key in ('inputs', 'outputs', 'obligations', 'requested', 'asset_aliases'):
            object.__setattr__(self, key, tuple(getattr(self, key)))
        if (not self.case or len(self.digest) != 64 or not isinstance(self.function, Function)
                or len(self.binding_digest) != 64
                or any(not isinstance(need, Need) for need in self.inputs)
                or any(not isinstance(output, Produces) for output in self.outputs)
                or any(not isinstance(item, Obligation) for item in self.obligations)):
            raise StratboxValueError('plan.catalog_mismatch')

    def position(self, name):
        return next((output.position for output in self.outputs if output.port == name), None)


@dataclass(frozen=True, slots=True)
class PreparedScope:
    scope_id: str
    action_id: str
    kind: str
    parent_id: str | None
    outputs: Mapping[str, object]
    output_contracts: Mapping[str, PortContract]
    acceptance: AcceptanceContract = field(default_factory=AcceptanceContract)
    required_tasks: tuple[str, ...] = ()
    required_scopes: tuple[str, ...] = ()
    required: bool = True
    required_checks: tuple[str, ...] = ()
    required_effects: tuple[str, ...] = ()
    condition: object = None
    diagnostic_contract: DiagnosticContract = field(default_factory=DiagnosticContract, kw_only=True)
    action_stage: str | None = field(default=None, kw_only=True)
    data_stages: Mapping[str, str] = field(default_factory=dict, kw_only=True)
    target: object = field(default=None, kw_only=True)
    fulfillment: tuple[PreparedFulfillmentRule, ...] = field(default=(), kw_only=True)
    transition: PreparedTransition | None = field(default=None, kw_only=True)
    fulfillment_guards: Mapping[str, tuple[OutputGuard, ...]] = field(default_factory=dict, kw_only=True)

    def fulfillment_ports(self, rule):
        if rule.policy == 'report':
            return frozenset()
        ports = set(rule.controlled_ports or self.outputs)
        coherent = set(self.acceptance.coherent_outputs)
        if ports & coherent:
            ports.update(coherent)
        return frozenset(ports)

    def __post_init__(self):
        if any(not isinstance(rule, PreparedFulfillmentRule) for rule in self.fulfillment):
            raise StratboxValueError('expectation.invalid_evaluation_request')
        validate_fulfillment(self.fulfillment, {}, self.outputs, bound=True)
        if (self.fulfillment_guards.keys() - self.outputs.keys()
                or any(not isinstance(guard, OutputGuard) or guard.scope_id == self.scope_id
                       for guards in self.fulfillment_guards.values() for guard in guards)):
            raise StratboxValueError('plan.unknown_guard_scope')
        object.__setattr__(self, 'fulfillment_guards', freeze(self.fulfillment_guards))

        object.__setattr__(self, 'outputs', freeze_bindings(self.outputs))
        object.__setattr__(self, 'output_contracts', freeze(self.output_contracts))
        object.__setattr__(self, 'data_stages', freeze(self.data_stages))
        for name in ('required_tasks', 'required_scopes', 'required_checks', 'required_effects'):
            object.__setattr__(self, name, tuple(getattr(self, name)))
        object.__setattr__(self, 'condition', prepared_conditions(self.condition, self.scope_id))

@dataclass(frozen=True, slots=True)
class PreparedPlan(WeaklyReferencable):
    action_id: str
    tasks: tuple[object, ...]
    scopes: tuple[PreparedScope, ...]
    outputs: Mapping[str, object]
    fingerprint: str
    build_identity: str
    target: object = None
    intent_id: str | None = field(default=None, kw_only=True)
    catalog_identity: str | None = field(default=None, kw_only=True)
    schema_epoch: int = field(default=PLAN_SCHEMA_EPOCH, kw_only=True)
    effect_constraints: ExecutionConstraints = field(default_factory=ExecutionConstraints, kw_only=True)
    input_persistence: str = field(default='ephemeral', kw_only=True)
    selection_anchor: str | None = field(default=None, kw_only=True)
    deferred_selection: bool = field(default=False, kw_only=True)

    def __post_init__(self):
        if not isinstance(self.effect_constraints, ExecutionConstraints):
            raise StratboxTypeError('plan.effect_constraints_invalid')
        object.__setattr__(self, 'outputs', freeze_bindings(self.outputs))
        object.__setattr__(self, 'tasks', tuple(self.tasks))
        object.__setattr__(self, 'scopes', tuple(self.scopes))


@dataclass(frozen=True, slots=True)
class DispatchTask:
    task_id: str
    selector: object
    alternatives: Mapping[str, PreparedPlan]
    input_name: str = 'material'
    output_port: str = 'dataset'
    selector_kind: str = 'material_format'
    deps: tuple[str, ...] = ()
    scope_id: str = ''
    required: bool = True
    condition: object = None
    guards: tuple[OutputGuard, ...] = ()
    input_guards: tuple[InputGuard, ...] = ()
    forwarded: object = None
    kind = 'dispatch'

    def __post_init__(self):
        from types import MappingProxyType
        # Prepared alternatives are immutable plans and remain shared templates.
        object.__setattr__(self, 'alternatives', MappingProxyType(dict(self.alternatives)))
        object.__setattr__(self, 'selector', control_source(self.selector))
        forwarded = (control_source(self.forwarded) if self.selector_kind == 'material_format'
                     else freeze(self.forwarded, _typed=True))
        object.__setattr__(self, 'forwarded', forwarded)
        _freeze_controls(self)
    @property
    def dependencies(self): return self.deps
