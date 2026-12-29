"""Static domain records with direct immutable command settings."""
from stratbox.shared.errors import StratboxTypeError, StratboxValueError
from stratbox.shared.data.space.routes import SourceCollection, validate_token
from stratbox.shared.data.datasets.statistical import RecordProfile
from stratbox.shared.data.harmonisation.specs import IndicatorSpec, MemberSpec, FieldBinding, ExtractionSpec, RuleSpec
from dataclasses import dataclass, field, replace
from datetime import date
from collections.abc import Mapping
from stratbox.actions.model.transitions import token, tokens
from stratbox.actions.model.immutable import freeze
from stratbox.actions.model.methods import MethodRef
from stratbox.actions.model.parameters import ParameterContract
from stratbox.actions.model.binding import SourceBindingPolicy
from stratbox.actions.model.reuse import ReuseContract


@dataclass(frozen=True, slots=True)
class DataLifecycleSpec:
    """Authored competence and limits; a declaration grants no data authority."""
    target_id: str
    responsibility: str
    status: str
    measurement: str
    expected_scope: str
    scientific_scope: str
    limitations: tuple[str, ...]
    calendar: object | None = None
    revision: object | None = None
    expected_members: tuple[str, ...] = ()
    qualification_rules: tuple = ()
    reference_dependencies: tuple[str, ...] = ()
    retained_entrances: tuple[str, ...] = ()
    quantity_kinds: tuple[str, ...] = ()
    unit_policy: str = 'published_per_measure'
    perimeter_policy: str = 'published_per_measure'
    applicability_mode: str = 'not_applicable'

    def __post_init__(self):
        from stratbox.shared.time.calendars import CalendarRule
        from stratbox.shared.data.history.policy import RevisionRule
        from stratbox.shared.data.qualifications import RuleRef
        if (not self.target_id or self.responsibility not in {'source', 'calculation', 'product'}
                or self.status not in {'qualified', 'partial_scope', 'observed_only', 'unknown'}
                or self.expected_scope not in {'closed_rule', 'selected_assets', 'observed_only', 'unknown', 'not_applicable'}
                or not self.measurement or not self.scientific_scope or not self.limitations
                or self.applicability_mode not in {'not_applicable', 'unqualified', 'scientific', 'native_proof', 'unsupported'}
                or self.responsibility != 'calculation' and self.applicability_mode != 'not_applicable'):
            raise StratboxValueError('domain.invalid_lifecycle')
        if self.responsibility == 'source':
            if not isinstance(self.calendar, CalendarRule) or not isinstance(self.revision, RevisionRule):
                raise StratboxTypeError('domain.lifecycle_rules_required')
            if self.calendar.source_id != self.target_id or self.revision.source_id != self.target_id:
                raise StratboxValueError('domain.lifecycle_rule_scope', context={'reason': 'calendar_scope'})
        elif self.calendar is not None or self.revision is not None:
            raise StratboxValueError('domain.lifecycle_rule_scope', context={'reason': 'non_source_calendar'})
        for name in ('limitations', 'expected_members', 'reference_dependencies', 'retained_entrances', 'quantity_kinds'):
            values = tuple(getattr(self, name))
            if any(not isinstance(value, str) or not value for value in values) or len(values) != len(set(values)):
                raise StratboxValueError('domain.invalid_lifecycle')
            object.__setattr__(self, name, values)
        rules = tuple(self.qualification_rules)
        if any(not isinstance(item, RuleRef) for item in rules):
            raise StratboxTypeError('domain.lifecycle_rules_required')
        object.__setattr__(self, 'qualification_rules', rules)

    @property
    def declaration_identity(self):
        """Identity of authored meaning, independent of generated method refs."""
        from stratbox.actions.model.immutable import fingerprint
        return fingerprint(tuple((name, getattr(self, name))
            for name in self.__dataclass_fields__ if name != 'qualification_rules'))

@dataclass(frozen=True, slots=True)
class Applicability:
    formats: frozenset[str] = frozenset()
    source_ids: frozenset[str] = frozenset()
    date_from: date | None = None
    date_until: date | None = None
    predicates: tuple = ()
    required_providers: frozenset[str] = frozenset()
    optional_providers: frozenset[str] = frozenset()

    def __post_init__(self):
        for name in ('formats', 'source_ids', 'required_providers', 'optional_providers'):
            object.__setattr__(self, name, frozenset(getattr(self, name)))
        object.__setattr__(self, 'predicates', tuple(self.predicates))
        if self.date_from and self.date_until and self.date_from > self.date_until:
            raise StratboxValueError('applicability.date_range')

    def assess(self, facts):
        for key, accepted in (('format', self.formats), ('source_id', self.source_ids)):
            if accepted and facts.get(key) is not None and facts[key] not in accepted:
                raise StratboxValueError('applicability.format' if key=='format' else 'applicability.source_id')
        period = facts.get('date')
        if period and (self.date_from and period < self.date_from or self.date_until and period > self.date_until):
            raise StratboxValueError('applicability.date')
        for predicate in self.predicates:
            if hasattr(predicate, 'accepts') and not predicate.accepts(facts):
                raise StratboxValueError('applicability.predicate')
        return self

@dataclass(frozen=True, slots=True)
class CommandSpec:
    method: MethodRef
    settings: object = None
    applicability: Applicability = field(default_factory=Applicability)
    parameters: Mapping[str, ParameterContract] = field(default_factory=dict, kw_only=True)
    direct_errors: tuple = field(default=(), kw_only=True)
    source_binding: SourceBindingPolicy | None = field(default=None, kw_only=True)
    semantic_rules: tuple = field(default=(), kw_only=True)
    reuse: ReuseContract | None = field(default=None, kw_only=True)

    def __post_init__(self):
        if not isinstance(self.method, MethodRef) or not isinstance(self.applicability, Applicability):
            raise StratboxTypeError('domain.invalid_command_spec')
        if self.reuse is not None and not isinstance(self.reuse, ReuseContract):
            raise StratboxTypeError('reuse.contract_required')
        object.__setattr__(self, 'settings', freeze(self.settings))
        if any(not isinstance(value, ParameterContract) for value in self.parameters.values()):
            raise StratboxTypeError('parameter.contract_required')
        object.__setattr__(self, 'parameters', freeze(self.parameters))
        object.__setattr__(self, 'direct_errors', tuple(self.direct_errors))
        if self.source_binding is not None and not isinstance(self.source_binding, SourceBindingPolicy):
            raise StratboxTypeError('binding.policy_required')
        from stratbox.shared.data.qualifications import RuleRef
        if any(not isinstance(item, RuleRef) for item in self.semantic_rules):
            raise StratboxTypeError('domain.lifecycle_rules_required')
        object.__setattr__(self, 'semantic_rules', tuple(self.semantic_rules))

@dataclass(frozen=True, slots=True)
class PublicationDescriptor:
    """Intrinsic catalog facts; caller selection is a separate value."""
    source_id: str
    publisher_id: str
    title: str = ''
    issue_model: str = 'publisher'
    delivery_mode: str = 'index'
    artifact_category: str = 'publication'
    formats: frozenset[str] = frozenset()
    family_ids: tuple[str, ...] = ()
    stage_support: tuple[str, ...] = ()
    calendar_rule_ref: str | None = None
    revision_rule_ref: str | None = None
    target_kind: str = 'series'
    purpose: str = 'data'

    def __post_init__(self):
        if (not self.source_id or not self.publisher_id
                or self.issue_model not in {'rolling', 'dated', 'publisher', 'capture'}
                or self.delivery_mode not in {'fixed_url', 'index', 'api', 'delivered_inventory'}
                or self.artifact_category not in {'workbook', 'archive', 'page', 'publication', 'structured_data', 'document'}
                or self.target_kind not in {'series', 'feed'}
                or self.purpose not in {'data', 'observation_only', 'readable_release'}
                or self.purpose != 'data' and self.target_kind != 'feed'):
            raise StratboxValueError('domain.invalid_publication_descriptor')
        object.__setattr__(self, 'formats', frozenset(self.formats))
        for name in ('family_ids', 'stage_support'):
            values = tuple(getattr(self, name))
            if len(values) != len(set(values)) or any(not isinstance(v, str) or not v for v in values):
                raise StratboxValueError('domain.invalid_publication_facets')
            object.__setattr__(self, name, values)


@dataclass(frozen=True, slots=True)
class TransitionBinding:
    """A domain's refinement of one admissible operation and method."""
    operation: str
    case: str
    method: str
    formats: tuple[str, ...] = ()
    uses: tuple[str, ...] = ()
    reader: str | None = None
    writer: str | None = None
    require_parent: bool = False
    date_from: date | None = None
    date_until: date | None = None
    require_layout: bool = False

    def __post_init__(self):
        for value in (self.operation, self.case, self.method):
            token(value)
        for value in (self.reader, self.writer):
            if value is not None:
                token(value)
        if (type(self.require_parent) is not bool or type(self.require_layout) is not bool
                or any(day is not None and type(day) is not date for day in (self.date_from, self.date_until))
                or self.date_from and self.date_until and self.date_until < self.date_from):
            raise StratboxValueError('definition.invalid_transition')
        object.__setattr__(self, 'formats', tokens(self.formats))
        object.__setattr__(self, 'uses', tokens(self.uses))


@dataclass(frozen=True, slots=True)
class PublicationSpec:
    id: str
    title: str = ''
    landing_url: str | None = None
    formats: frozenset[str] = frozenset()
    frequency: str | None = None
    issue_model: str = 'publisher'
    settings: object = None
    commands: Mapping[str, CommandSpec] = field(default_factory=dict)
    publisher_id: str = ''
    delivery_mode: str = 'index'
    artifact_category: str = 'publication'
    family_ids: tuple[str, ...] = ()
    calendar_rule_ref: str | None = None
    revision_rule_ref: str | None = None
    purpose: str = field(default='data', kw_only=True)
    index_url: str | None = field(default=None, kw_only=True)
    page_pattern: str | None = field(default=None, kw_only=True)
    article_pattern: str | None = field(default=None, kw_only=True)
    lifecycle: DataLifecycleSpec | None = field(default=None, kw_only=True)
    transition_bindings: tuple[TransitionBinding, ...] = field(default=(), kw_only=True)

    def __post_init__(self):
        if self.purpose not in {'data', 'observation_only', 'readable_release'}:
            raise StratboxValueError('domain.invalid_publication_descriptor')
        _commands(self)
        object.__setattr__(self, 'formats', frozenset(self.formats))
        object.__setattr__(self, 'settings', freeze(self.settings))
        object.__setattr__(self, 'family_ids', tuple(self.family_ids))
        _lifecycle(self)

    @property
    def descriptor(self):
        intrinsic = getattr(self.settings, 'descriptor', None)
        if isinstance(intrinsic, PublicationDescriptor):
            return replace(intrinsic, source_id=self.id, title=self.title or intrinsic.title,
                purpose=self.purpose, target_kind='feed',
                formats=self.formats or intrinsic.formats,
                calendar_rule_ref=self.lifecycle.calendar.identity if self.lifecycle else self.calendar_rule_ref,
                revision_rule_ref=self.lifecycle.revision.identity if self.lifecycle else self.revision_rule_ref,
                stage_support=tuple(sorted(set(intrinsic.stage_support) | set(self.commands))))
        return PublicationDescriptor(self.id, self.publisher_id or self.id.partition('.')[0], self.title,
            self.issue_model, self.delivery_mode, self.artifact_category, self.formats,
            self.family_ids, tuple(sorted(self.commands)),
            self.lifecycle.calendar.identity if self.lifecycle else self.calendar_rule_ref,
            self.lifecycle.revision.identity if self.lifecycle else self.revision_rule_ref,
            target_kind='feed', purpose=self.purpose)

@dataclass(frozen=True, slots=True)
class ObservationSemantics:
    grain: tuple[str, ...] = ()
    period_model: str = ''
    measure_kind: str | None = None
    units: object = None
    settings: object = None

    def __post_init__(self):
        object.__setattr__(self, 'grain', tuple(self.grain))
        object.__setattr__(self, 'units', freeze(self.units))
        object.__setattr__(self, 'settings', freeze(self.settings))


def _commands(record):
    bindings = tuple(record.transition_bindings)
    if any(not isinstance(item, TransitionBinding) for item in bindings):
        raise StratboxValueError('definition.invalid_transition')
    object.__setattr__(record, 'transition_bindings', bindings)
    commands = freeze(record.commands)
    if any(not key.startswith('command.') or not isinstance(value, CommandSpec) for key, value in commands.items()):
        raise StratboxTypeError('domain.invalid_commands')
    object.__setattr__(record, 'commands', commands)


def _lifecycle(record):
    value = record.lifecycle
    if value is not None and (not isinstance(value, DataLifecycleSpec) or value.target_id != record.id):
        raise StratboxValueError('domain.invalid_lifecycle')

@dataclass(frozen=True, slots=True)
class SeriesSpec:
    id: str
    publication: object
    semantics: object
    commands: Mapping[str, CommandSpec]
    lifecycle: DataLifecycleSpec | None = field(default=None, kw_only=True)
    transition_bindings: tuple[TransitionBinding, ...] = field(default=(), kw_only=True)

    statistical_service: str | None = field(default=None, kw_only=True)
    extractions: tuple[ExtractionSpec, ...] = field(default=(), kw_only=True)
    record_profile_ids: tuple[str, ...] = field(default=(), kw_only=True)

    def __post_init__(self):
        if not self.id:
            raise StratboxValueError('domain.id_required')
        _commands(self)
        from stratbox.shared.data.datasets.coverage import identifiers
        parts = tuple(self.extractions)
        if any(type(part) is not ExtractionSpec for part in parts) or len({p.part for p in parts}) != len(parts):
            raise StratboxValueError('statistics.invalid_selection')
        object.__setattr__(self, 'extractions', parts)
        object.__setattr__(self, 'record_profile_ids', identifiers(self.record_profile_ids))
        object.__setattr__(self, 'publication', freeze(self.publication))
        object.__setattr__(self, 'semantics', freeze(self.semantics))
        _lifecycle(self)

    @property
    def descriptor(self):
        intrinsic = getattr(self.publication, 'descriptor', None)
        if not isinstance(intrinsic, PublicationDescriptor):
            raise StratboxTypeError('domain.invalid_publication_descriptor')
        return replace(intrinsic, source_id=self.id, target_kind='series',
            calendar_rule_ref=self.lifecycle.calendar.identity if self.lifecycle else intrinsic.calendar_rule_ref,
            revision_rule_ref=self.lifecycle.revision.identity if self.lifecycle else intrinsic.revision_rule_ref,
            stage_support=tuple(sorted(set(intrinsic.stage_support) | set(self.commands))))

@dataclass(frozen=True, slots=True)
class CalculationSpec:
    id: str
    commands: Mapping[str, CommandSpec]
    inputs: Mapping[str, object] = field(default_factory=dict)
    semantics: object = None
    input_topology: str = 'independent_series'
    settings: object = None
    lifecycle: DataLifecycleSpec | None = field(default=None, kw_only=True)
    transition_bindings: tuple[TransitionBinding, ...] = field(default=(), kw_only=True)

    def __post_init__(self):
        _commands(self)
        if self.input_topology not in {'single_series', 'independent_series', 'coupled'}:
            raise StratboxValueError('calculation.input_topology')
        for name in ('inputs', 'semantics', 'settings'):
            object.__setattr__(self, name, freeze(getattr(self, name)))
        _lifecycle(self)

@dataclass(frozen=True, slots=True)
class ProductSpec:
    id: str
    commands: Mapping[str, CommandSpec]
    inputs: Mapping[str, object] = field(default_factory=dict)
    settings: object = None
    semantics: object = None
    lifecycle: DataLifecycleSpec | None = field(default=None, kw_only=True)
    transition_bindings: tuple[TransitionBinding, ...] = field(default=(), kw_only=True)
    product_contract: 'ProductContract' = field(kw_only=True)
    placement: str | None = field(default=None, kw_only=True)

    def __post_init__(self):
        from stratbox.shared.data.product_lifecycle import ProductContract
        if self.placement is not None:
            validate_token(self.placement)
        if (not isinstance(self.product_contract, ProductContract)
                or self.product_contract.product_id != self.id):
            raise StratboxValueError('product.definition_contract_required')
        _commands(self)
        for name in ('inputs', 'settings', 'semantics'):
            object.__setattr__(self, name, freeze(getattr(self, name)))
        _lifecycle(self)


@dataclass(frozen=True, slots=True)
class PayloadCodecSpec:
    """An exact trusted codec binding for a finite set of native value types.

    The selected catalog owns these method references. Retained bytes contain
    only the binding identity and never supply executable import locations.
    """

    codec_id: str
    schema: int
    native_type_ids: tuple[str, ...]
    encoder: MethodRef
    decoder: MethodRef

    def __post_init__(self):
        selectors = tuple(self.native_type_ids)
        if (not isinstance(self.codec_id, str) or not 1 <= len(self.codec_id) <= 256 or not self.codec_id.strip()
                or type(self.schema) is not int or self.schema < 1
                or not 1 <= len(selectors) <= 256
                or any(not isinstance(value, str) or not 1 <= len(value) <= 512 or not value.strip() for value in selectors)
                or len(selectors) != len(set(selectors))
                or not isinstance(self.encoder, MethodRef) or not isinstance(self.decoder, MethodRef)):
            raise StratboxValueError('domain.invalid_payload_codec')
        object.__setattr__(self, 'native_type_ids', tuple(sorted(selectors)))

    @property
    def identity(self):
        from stratbox.actions.model.immutable import fingerprint
        return fingerprint(self)


@dataclass(frozen=True, slots=True, kw_only=True)
class PublishedPayloadCodecSpec(PayloadCodecSpec):
    """Keep a published wire identity only for its explicitly reviewed binding.

    The catalog still fingerprints the complete executable declaration. A
    change to either method or the wire contract loses the approval, so the
    journal's exact descriptor check refuses to replay existing values.
    """

    format_identity: str
    approved_binding: str

    def __post_init__(self):
        PayloadCodecSpec.__post_init__(self)
        if any(type(value) is not str or len(value) != 64
               or any(ch not in '0123456789abcdef' for ch in value)
               for value in (self.format_identity, self.approved_binding)):
            raise StratboxValueError('domain.invalid_payload_codec')

    @property
    def identity(self):
        from stratbox.actions.model.immutable import fingerprint
        binding = fingerprint((self.format_identity, self.codec_id, self.schema,
                               self.native_type_ids, self.encoder, self.decoder))
        return self.format_identity if binding == self.approved_binding else fingerprint(self)


@dataclass(frozen=True, slots=True)
class DomainSpec:
    id: str
    common: Mapping[str, object]
    series: Mapping[str, SeriesSpec]
    calculations: Mapping[str, CalculationSpec] = field(default_factory=dict)
    products: Mapping[str, ProductSpec] = field(default_factory=dict)
    errors: tuple = field(default=(), kw_only=True)
    rules: Mapping[str, object] = field(default_factory=dict, kw_only=True)
    payload_codecs: tuple[PayloadCodecSpec, ...] = field(default=(), kw_only=True)
    collections: tuple[SourceCollection, ...] = field(default=(), kw_only=True)
    indicators: tuple[IndicatorSpec, ...] = field(default=(), kw_only=True)
    members: tuple[MemberSpec, ...] = field(default=(), kw_only=True)
    field_bindings: tuple[FieldBinding, ...] = field(default=(), kw_only=True)
    record_profiles: tuple[RecordProfile, ...] = field(default=(), kw_only=True)
    property_rules: tuple[RuleSpec, ...] = field(default=(), kw_only=True)

    def __post_init__(self):
        if not self.id:
            raise StratboxValueError('domain.id_required')
        for name, cls in (('series', SeriesSpec), ('calculations', CalculationSpec), ('products', ProductSpec)):
            values = freeze(getattr(self, name))
            if any(not isinstance(value, cls) or key != value.id for key, value in values.items()):
                raise StratboxValueError('domain.record_identity', context={"subject": name})
            object.__setattr__(self, name, values)
        object.__setattr__(self, 'common', freeze(self.common))
        object.__setattr__(self, 'errors', tuple(self.errors))
        from stratbox.shared.data.qualifications import RuleDefinition
        if any(not isinstance(value, RuleDefinition) or key != value.ref.rule_id for key, value in self.rules.items()):
            raise StratboxValueError('domain.lifecycle_rule_scope', context={'reason': 'rule_key'})
        object.__setattr__(self, 'rules', freeze(self.rules))
        collections = tuple(self.collections)
        if not all(isinstance(item, SourceCollection) for item in collections):
            raise StratboxTypeError('catalog.domain_identity')
        object.__setattr__(self, 'collections', tuple(sorted(collections, key=lambda item: item.prefix)))
        codecs = tuple(self.payload_codecs)
        if any(not isinstance(codec, PayloadCodecSpec) for codec in codecs):
            raise StratboxTypeError('domain.invalid_payload_codec')
        identifiers = tuple(codec.codec_id for codec in codecs)
        selectors = tuple(selector for codec in codecs for selector in codec.native_type_ids)
        if len(identifiers) != len(set(identifiers)) or len(selectors) != len(set(selectors)):
            raise StratboxValueError('domain.invalid_payload_codec')
        object.__setattr__(self, 'payload_codecs', codecs)
        for name, cls in (('indicators', IndicatorSpec), ('members', MemberSpec), ('field_bindings', FieldBinding),
                          ('record_profiles', RecordProfile), ('property_rules', RuleSpec)):
            values = tuple(getattr(self, name))
            if any(type(item) is not cls for item in values):
                raise StratboxValueError('domain.record_identity', context={'subject': name})
            object.__setattr__(self, name, values)
