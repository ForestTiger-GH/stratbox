"""One closed input alternative and its promises. No executable callbacks."""
from __future__ import annotations

from dataclasses import dataclass, field, replace
from enum import Enum
import re

from stratbox.shared.data.qualifications import RuleRef
from stratbox.shared.data.space.positions import MATRIX, Position, Relation
from stratbox.shared.errors import StratboxValueError


class Function(str, Enum):
    DISCOVERY = 'discovery'
    ACQUISITION = 'acquisition'
    CONVERSION = 'conversion'
    EXTRACTION = 'extraction'
    HARMONISATION = 'harmonisation'
    INTEGRATION = 'integration'
    CALCULATION = 'calculation'
    PROJECTION = 'projection'
    VALIDATION = 'validation'
    PERSISTENCE = 'persistence'
    PUBLICATION = 'publication'
    DELIVERY = 'delivery'
    COORDINATION = 'coordination'


class TargetRelation(str, Enum):
    SAME = 'same'
    RELATED = 'related'
    OPERAND = 'operand'
    MODEL = 'model'
    PRODUCT = 'product'


class Trigger(str, Enum):
    ALWAYS = 'always'
    MANAGED = 'managed'
    REQUESTED = 'requested'
    DELIVERY = 'delivery'
    PUBLICATION = 'publication'


class Disposition(str, Enum):
    RETURN = 'return'
    RETAIN = 'retain'
    OPTIONAL = 'optional_retention'
    PUBLISH = 'publish'
    EFFECT = 'effect'


def invalid():
    raise StratboxValueError('definition.invalid_transition')


def token(value):
    if type(value) is not str or not re.fullmatch(r'[A-Za-z0-9_][A-Za-z0-9_.:-]{0,191}', value):
        invalid()
    return value


def tokens(values):
    if not isinstance(values, (tuple, list, frozenset)) or len(values) > 256:
        invalid()
    result = tuple(sorted(token(value) for value in values))
    if len(set(result)) != len(result):
        invalid()
    return result


def entries(values, cls, key):
    if (not isinstance(values, (tuple, list)) or len(values) > 256
            or any(not isinstance(value, cls) for value in values)):
        invalid()
    result = tuple(sorted(values, key=key))
    if len({key(value) for value in result}) != len(result):
        invalid()
    return result


def _rules(values):
    return entries(values, RuleRef, lambda rule: rule.rule_id)


def _position(value, kind=None):
    if value == Position.READABLES and kind in {
            'physical', 'tables', 'csv', 'companion', 'technical_pair', 'csv_reference'}:
        invalid()  # Readables are admitted transcriptions, never decoder evidence.
    if value is None:
        return None
    try:
        return Position(value)
    except (TypeError, ValueError):
        invalid()


@dataclass(frozen=True, slots=True)
class Bounds:
    minimum: int = 1
    maximum: int = 1

    def __post_init__(self):
        if (type(self.minimum) is not int or type(self.maximum) is not int
                or not 0 <= self.minimum <= self.maximum <= 1_000_000 or not self.maximum):
            invalid()


@dataclass(frozen=True, slots=True)
class Need:
    port: str
    kind: str
    position: Position | None = None
    target_relation: TargetRelation = TargetRelation.SAME
    use: str = 'input'
    cardinality: Bounds = field(default_factory=Bounds)
    evidence: tuple[RuleRef, ...] = ()
    required: bool = True
    targets: tuple[str, ...] = ()
    selection_positions: tuple[Position, ...] = ()
    properties: tuple[str, ...] = ()
    representations: tuple[str, ...] = ()

    def __post_init__(self):
        token(self.port)
        token(self.kind)
        token(self.use)
        object.__setattr__(self, 'properties', tokens(self.properties))
        object.__setattr__(self, 'representations', tokens(self.representations))
        if not isinstance(self.cardinality, Bounds) or type(self.required) is not bool:
            invalid()
        object.__setattr__(self, 'position', _position(self.position, self.kind))
        object.__setattr__(self, 'target_relation', TargetRelation(self.target_relation))
        object.__setattr__(self, 'evidence', _rules(self.evidence))
        object.__setattr__(self, 'targets', tokens(self.targets))
        positions = tuple(_position(item) for item in self.selection_positions)
        if (len(set(positions)) != len(positions) or None in positions or Position.EXTERNAL in positions
                or positions and (self.position is not None or self.use != 'delivery')):
            invalid()
        object.__setattr__(self, 'selection_positions', tuple(sorted(positions)))


@dataclass(frozen=True, slots=True)
class Produces:
    port: str
    kind: str
    position: Position | None = None
    member: str | None = None
    uses: tuple[str, ...] = ('return',)
    checks: tuple[RuleRef, ...] = ()
    required: bool = True
    properties: tuple[str, ...] = ()
    representation: str | None = None

    def __post_init__(self):
        token(self.port)
        token(self.kind)
        object.__setattr__(self, 'properties', tokens(self.properties))
        if self.representation is not None:
            token(self.representation)
        if self.member is not None:
            token(self.member)
        if not self.uses or type(self.required) is not bool:
            invalid()
        object.__setattr__(self, 'position', _position(self.position, self.kind))
        object.__setattr__(self, 'uses', tokens(self.uses))
        object.__setattr__(self, 'checks', _rules(self.checks))


@dataclass(frozen=True, slots=True)
class Obligation:
    port: str
    trigger: Trigger
    disposition: Disposition
    proof: str
    dependencies: tuple[str, ...] = ()

    def __post_init__(self):
        token(self.port)
        token(self.proof)
        object.__setattr__(self, 'trigger', Trigger(self.trigger))
        object.__setattr__(self, 'disposition', Disposition(self.disposition))
        object.__setattr__(self, 'dependencies', tokens(self.dependencies))


@dataclass(frozen=True, slots=True)
class TargetSelector:
    """Static match against declared owners. None means a direct, target-neutral value."""
    owners: tuple[str, ...]
    family: str | None = None
    method: str | None = None
    specialized: bool = False
    remote: bool = False
    needs_reader: bool = False
    require_parent: bool = False
    target: str | None = None

    def __post_init__(self):
        owners = tokens(self.owners)
        if not owners or set(owners) - {'source', 'feed', 'calculation', 'product'}:
            invalid()
        object.__setattr__(self, 'owners', owners)
        for value in (self.family, self.method, self.target):
            if value is not None:
                token(value)
        if any(type(value) is not bool for value in (
                self.specialized, self.remote, self.needs_reader, self.require_parent)):
            invalid()


@dataclass(frozen=True, slots=True)
class Transition:
    id: str
    needs: tuple[Need, ...]
    produces: tuple[Produces, ...]
    together: tuple[tuple[str, ...], ...] = ()
    guards: tuple[RuleRef, ...] = ()
    obligations: tuple[Obligation, ...] = ()
    body_case: str = 'graph'
    required_calls: tuple[str, ...] = ()
    formats: tuple[str, ...] = ()
    selector: TargetSelector | None = None
    profiles: tuple[str, ...] = ()
    required_checks: tuple[str, ...] = ()
    allowed_effects: tuple[str, ...] | None = None

    def __post_init__(self):
        if self.selector is not None and not isinstance(self.selector, TargetSelector):
            invalid()
        token(self.id)
        token(self.body_case)
        object.__setattr__(self, 'profiles', tokens(self.profiles))
        object.__setattr__(self, 'required_checks', tokens(self.required_checks))
        if self.allowed_effects is not None:
            object.__setattr__(self, 'allowed_effects', tokens(self.allowed_effects))
        object.__setattr__(self, 'needs', entries(self.needs, Need, lambda value: value.port))
        object.__setattr__(self, 'produces', entries(self.produces, Produces, lambda value: value.port))
        object.__setattr__(self, 'guards', _rules(self.guards))
        object.__setattr__(self, 'formats', tokens(self.formats))
        object.__setattr__(self, 'required_calls', tokens(self.required_calls))
        object.__setattr__(self, 'obligations', entries(self.obligations, Obligation,
            lambda value: (value.port, value.trigger.value, value.disposition.value)))
        if not self.produces or not isinstance(self.together, (tuple, list)) or len(self.together) > 1:
            invalid()  # Independent production groups belong to independent child scopes.
        groups = tuple(tokens(group) for group in self.together)
        object.__setattr__(self, 'together', groups)
        outputs = {item.port for item in self.produces}
        required = {item.port for item in self.produces if item.required}
        if any(len(group) < 2 or not set(group) <= required for group in groups):
            invalid()
        for item in self.obligations:
            if item.port not in outputs or set(item.dependencies) - outputs:
                invalid()
        for source in self.needs:
            for position in source.selection_positions or (source.position,):
                for output in self.produces:
                    if position and output.position and MATRIX[position, output.position] in {
                            Relation.FORBIDDEN, Relation.COMPOSED}:
                        invalid()

    def fits(self, supplied):
        return ({need.port for need in self.needs if need.required} <= supplied
                and supplied <= {need.port for need in self.needs})

    def closure(self, requested):
        names = set(requested)
        while True:
            size = len(names)
            for group in self.together:
                if names.intersection(group):
                    names.update(group)
            for item in self.obligations:
                if item.trigger == Trigger.ALWAYS or item.trigger == Trigger.REQUESTED and item.port in names:
                    names.add(item.port)
                    names.update(item.dependencies)
            if len(names) == size:
                return frozenset(names)


def validate_declarations(definition):
    alternatives = entries(definition.transitions, Transition, lambda variant: variant.id)
    if not alternatives:
        if definition.function is not None:
            invalid()
        return  # Unclassified external extensions never enter automatic planning.
    try:
        function = Function(definition.function)
    except (TypeError, ValueError):
        invalid()
    object.__setattr__(definition, 'function', function)
    object.__setattr__(definition, 'transitions', alternatives)
    groups = {item.together for item in alternatives}
    if len(groups) > 1 and definition.acceptance.coherent_outputs:
        invalid()
    together = alternatives[0].together if len(groups) == 1 else ()
    if together:
        current = definition.acceptance.coherent_outputs
        if current and set(current) != set(together[0]):
            invalid()
        if not current:
            object.__setattr__(definition, 'acceptance',
                               replace(definition.acceptance, coherent_outputs=together[0]))
    if definition.recipe is None:
        validate_ports(definition)


def check_representation(declaration, value):
    """Use a competent statistical type for kind and property promises."""
    if isinstance(declaration, Need):
        kinds = declaration.representations
    else:
        kinds = (declaration.representation,) if declaration.representation else ()
    if kinds or declaration.properties:
        from stratbox.shared.data.datasets.models import dataset_kind
        kind = dataset_kind(value)
        if (kind is None or kinds and kind not in kinds or
                set(declaration.properties) - set(getattr(value, 'properties', ()))):
            raise StratboxValueError('acceptance.qualification_missing')


def record_profile_port(port):
    """Keep record inversion separate from product representation choices."""
    if port is None:
        return False
    from stratbox.shared.data.datasets.statistical import RecordProfile
    types = port.value_type if isinstance(port.value_type, tuple) else (port.value_type,)
    return RecordProfile in types or port.type_id == 'record_profile'


def material_asset(name, value):
    """A decoded archive member inherits the container's asset coordinate."""
    if name not in {'material', 'tables', 'physical'} or value is None:
        return None
    from stratbox.shared.data.materials.attribution import resolve_material_semantics
    semantic = resolve_material_semantics(value, required=False)
    if semantic is None:
        return None
    metadata = semantic.metadata
    return metadata.get('container_asset_id') or metadata.get('asset_id')


def check_value(need, port, value, claim):
    """Recheck substituted values after dispatch and canonical restoration."""
    items = value if port.collection and isinstance(value, (tuple, list)) else (value,)
    if port.collection and not need.cardinality.minimum <= len(items) <= need.cardinality.maximum:
        raise StratboxValueError('acceptance.coverage_missing')
    for item in items:
        if need.targets and getattr(item, 'source_id', None) not in need.targets:
            raise StratboxValueError('source.context_conflict')
        check_representation(need, item)
        if claim is None:
            continue
        if need.port == 'profile' and claim.profile and (
                getattr(item, 'id', item) != claim.profile or
                getattr(item, 'identity', claim.profile_identity) != claim.profile_identity):
            raise StratboxValueError('acceptance.qualification_missing')
        if claim.asset_id and need.target_relation == TargetRelation.SAME:
            asset = item if need.port == 'asset_id' else getattr(item, 'asset_id', None)
            if claim.source_profile:
                asset = material_asset(need.port, item) or asset
            if asset and asset not in (claim.asset_id, *claim.asset_aliases):
                raise StratboxValueError('source.context_conflict')


def case_acceptance(definition, case):
    """Apply case-local atomicity after resolving alternative output shapes."""
    if case and case.together:
        return replace(definition.acceptance, coherent_outputs=case.together[0])
    return definition.acceptance


def validate_ports(definition):
    for alternative in definition.transitions:
        for ports, declarations in ((definition.inputs, alternative.needs),
                                    (definition.outputs, alternative.produces)):
            for item in declarations:
                port = ports.get(item.port)
                if port is None or item.kind not in {port.type_id, *port.alternatives}:
                    invalid()
        wanted = {name for name, port in definition.inputs.items() if port.required}
        if not wanted <= {item.port for item in alternative.needs if item.required}:
            invalid()
        if definition.recipe is None and set(item.port for item in alternative.produces) - definition.body.outputs.keys():
            invalid()
