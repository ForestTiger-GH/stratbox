"""Four explicit callable kinds with one standard execution contract."""
from stratbox.shared.errors import StratboxTypeError, StratboxValueError
from dataclasses import dataclass, field
from collections.abc import Mapping
from stratbox.actions.model.transitions import Function, Transition, validate_declarations
from stratbox.actions.model.contracts import PortContract, AcceptanceContract, SemanticPredicate, SourceRequirement
from stratbox.actions.model.graph import GraphBody, control_qualifications
from stratbox.shared.data.qualifications import QualificationRequirement
from stratbox.actions.model.methods import MethodRef
from stratbox.actions.model.immutable import freeze, fingerprint
from stratbox.actions.model.reuse import ReuseContract, validate_command_reuse
from stratbox.actions.model.parameters import ParameterContract
from stratbox.actions.model.binding import SourceBindingPolicy, CarrierOutputPolicy, LogicalOutputPolicy
from stratbox.actions.model.fulfillment import FulfillmentRule, validate_fulfillment
from stratbox.actions.model.access import AccessRequirement, EvidenceRequirement, normalize_access_requirements, normalize_evidence_requirements

@dataclass(frozen=True, slots=True)
class ActionDefinition:
    __authored_definition__ = True
    id: str
    inputs: Mapping[str, PortContract] = field(default_factory=dict)
    outputs: Mapping[str, PortContract] = field(default_factory=dict)
    parameters: Mapping[str, ParameterContract] = field(default_factory=dict)
    acceptance: AcceptanceContract = field(default_factory=AcceptanceContract)
    summary: str = ''
    entrances: Mapping[str, object] = field(default_factory=dict)
    recipe: MethodRef | None = field(default=None, kw_only=True)
    description: str = field(default='', kw_only=True)
    direct_errors: tuple = field(default=(), kw_only=True)
    possible_calls: frozenset[str] = field(default=frozenset(), kw_only=True)
    source_binding: SourceBindingPolicy = field(default_factory=SourceBindingPolicy, kw_only=True)
    carrier_output: CarrierOutputPolicy | None = field(default=None, kw_only=True)
    logical_output: LogicalOutputPolicy = field(default_factory=LogicalOutputPolicy, kw_only=True)
    action_stage: str | None = field(default=None, kw_only=True)
    data_stages: Mapping[str, str] = field(default_factory=dict, kw_only=True)
    recipe_bounds: Mapping[str, int] = field(default_factory=dict, kw_only=True)
    qualification_producers: frozenset[str] = field(default=frozenset(), kw_only=True)
    fulfillment: tuple[FulfillmentRule, ...] = field(default=(), kw_only=True)
    recipe_control_requirements: Mapping[str, tuple[QualificationRequirement, ...]] = field(default_factory=dict, kw_only=True)

    def __post_init__(self):
        producers = frozenset(self.qualification_producers)
        if producers - {'expected_coverage', 'coverage_evaluated', 'artifact_representation', 'valid_observations',
                'product_composition', 'product_publication_eligibility', 'product_content_suitability',
                'product_member_binding', 'product_representation_binding'}:
            raise StratboxTypeError('qualification.producer_not_competent')
        object.__setattr__(self, 'qualification_producers', producers)
        if not self.id: raise StratboxValueError('definition.id_required')
        if not self.id.startswith(self.kind + '.'):
            raise StratboxValueError('definition.kind_namespace')
        if any(not isinstance(p, ParameterContract) for p in self.parameters.values()):
            raise StratboxTypeError('parameter.contract_required')
        if not isinstance(self.source_binding, SourceBindingPolicy):
            raise StratboxTypeError('binding.policy_required')
        if self.carrier_output is not None and not isinstance(self.carrier_output, CarrierOutputPolicy):
            raise StratboxTypeError('binding.invalid_carrier_policy')
        if not isinstance(self.logical_output, LogicalOutputPolicy):
            raise StratboxTypeError('binding.policy_required')
        self.logical_output.validate_ports(self.inputs, self.outputs)
        if set(self.data_stages) - self.outputs.keys():
            raise StratboxValueError('definition.unknown_stage_output')
        from stratbox.actions.model.stages import ACTION_STAGES
        from stratbox.shared.data.processing.stages import STAGES as DATA_STAGES
        if self.action_stage is not None and self.action_stage not in ACTION_STAGES:
            raise StratboxValueError('definition.invalid_action_stage')
        if any(stage not in DATA_STAGES for stage in self.data_stages.values()):
            raise StratboxValueError('definition.invalid_data_stage')
        object.__setattr__(self, 'direct_errors', tuple(self.direct_errors))
        object.__setattr__(self, 'possible_calls', frozenset(self.possible_calls))
        for name in ('data_stages', 'recipe_bounds'):
            object.__setattr__(self, name, freeze(getattr(self, name)))
        if any(type(value) is not int or value < 1 for value in self.recipe_bounds.values()):
            raise StratboxValueError('recipe.invalid_bound')
        if self.recipe is not None and not isinstance(self.recipe, MethodRef):
            raise StratboxTypeError('definition.invalid_recipe')
        rules = {}
        for place, requirements in self.recipe_control_requirements.items():
            site, _, role = place.rpartition(':') if isinstance(place, str) else ('', '', '')
            if (self.recipe is None or not all(site.split('/')) or ':' in site
                    or role not in {'condition', 'items', 'selector', 'forwarded', 'initial', 'state'}):
                raise StratboxValueError('recipe.contract_conflict')
            requirements = control_qualifications(requirements)
            if not requirements:
                raise StratboxValueError('recipe.contract_conflict')
            rules[place] = requirements
        object.__setattr__(self, 'recipe_control_requirements', freeze(rules))
        for name in ('inputs', 'outputs', 'parameters', 'entrances'): object.__setattr__(self, name, freeze(getattr(self, name)))
        if any(not isinstance(p, PortContract) for p in (*self.inputs.values(), *self.outputs.values())):
            raise StratboxTypeError('definition.invalid_ports')
        validate_fulfillment(self.fulfillment, self.inputs, self.outputs)
        if not set(self.acceptance.coherent_outputs) <= self.outputs.keys(): raise StratboxValueError('definition.unknown_acceptance_output')

    @property
    def fingerprint(self): return fingerprint(self)

@dataclass(frozen=True, slots=True)
class CommandDefinition(ActionDefinition):
    method: MethodRef | None = None
    specification_required: bool = False
    resources: Mapping[str, int] = field(default_factory=lambda: {'cpu': 1})
    effects: frozenset[str] = frozenset()
    required_providers: frozenset[str] = frozenset()
    reuse: ReuseContract = field(default_factory=ReuseContract)
    optional_providers: frozenset[str] = frozenset()
    settlement_only: bool = field(default=False, kw_only=True)
    access_requirements: tuple[AccessRequirement, ...] = field(default=(), kw_only=True)
    evidence_requirements: tuple[EvidenceRequirement, ...] = field(default=(), kw_only=True)
    kind = 'command'

    def __post_init__(self):
        ActionDefinition.__post_init__(self)
        if self.method is None and not self.specification_required: raise StratboxValueError('command.method_required')
        object.__setattr__(self, 'resources', freeze(self.resources))
        for name in ('effects','required_providers','optional_providers'):
            object.__setattr__(self,name,frozenset(getattr(self,name)))
        object.__setattr__(self, 'access_requirements', normalize_access_requirements(
            self.access_requirements, self.required_providers | self.optional_providers,
            self.inputs, self.parameters))
        object.__setattr__(self, 'evidence_requirements', normalize_evidence_requirements(
            self.evidence_requirements, self.inputs))
        if type(self.settlement_only) is not bool or self.settlement_only and not self.effects:
            raise StratboxValueError('binding.policy_required', context={'subject': 'settlement_only'})
        validate_command_reuse(self.reuse, self.effects, settlement_only=self.settlement_only)
        if any(type(n) is not int or n < 1 for n in self.resources.values()): raise StratboxValueError('command.invalid_resources')

@dataclass(frozen=True, slots=True)
class OperationDefinition(ActionDefinition):
    body: GraphBody = field(default_factory=lambda: GraphBody(()))
    kind = 'operation'
    function: Function | None = field(default=None, kw_only=True)
    transitions: tuple[Transition, ...] = field(default=(), kw_only=True)

    def __post_init__(self):
        ActionDefinition.__post_init__(self)
        validate_declarations(self)

@dataclass(frozen=True, slots=True)
class ScenarioDefinition(ActionDefinition):
    body: GraphBody = field(default_factory=lambda: GraphBody(()))
    kind = 'scenario'

@dataclass(frozen=True, slots=True)
class CascadeDefinition(ActionDefinition):
    body: GraphBody = field(default_factory=lambda: GraphBody(()))
    kind = 'cascade'
