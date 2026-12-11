"""Finite product declarations and independent scope-specific requirements.

These values declare competence and obligations. They never assert accepted
authority, observed source completeness, publication or delivery.
"""
from __future__ import annotations

from dataclasses import dataclass, field, replace
from datetime import datetime

from stratbox.shared.data.codecs.identity import fingerprint
from stratbox.shared.data.expectations import AlternativeGroup, ExpectationSet, MemberKey
from stratbox.shared.data.lifecycle import KnowledgeCut
from stratbox.shared.data.observations import PeriodRef
from stratbox.shared.data.qualifications import QUALIFICATION_KINDS, QualificationRequirement, ScopeRef
from stratbox.shared.errors import StratboxValueError
from ._validation import Identity, axes, boolean, limit, text, texts, utc, values

_SLOT_POLICIES = frozenset({'fixed_period', 'fixed_scope', 'rolling_window'})


@dataclass(frozen=True, slots=True)
class ProductLimits(Identity):
    __semantic_type_id__ = 'data.product_limits'
    max_members: int = 1000
    max_proof_bytes: int = 4 * 1024**2
    max_scan: int = 10000
    max_bytes: int = 64 * 1024**2

    def __post_init__(self):
        limit(self.max_members, 'product.contract_invalid', 10000)
        limit(self.max_proof_bytes, 'product.contract_invalid', 64 * 1024**2)
        limit(self.max_scan, 'product.contract_invalid')
        limit(self.max_bytes, 'product.contract_invalid', 1024**3)


@dataclass(frozen=True, slots=True)
class RepresentationProfile(Identity):
    __semantic_type_id__ = 'data.product_representation_profile'
    profile_id: str
    format: str
    media_type: str
    renderer_id: str
    intended_use: str = 'machine'
    schema: int = 1
    required_metrics: tuple[str, ...] = ()
    required_sheets: tuple[str, ...] = ()
    limitations: tuple[str, ...] = ()

    def __post_init__(self):
        for value in (self.profile_id, self.format, self.media_type, self.renderer_id):
            text(value, 'product.contract_invalid')
        if self.intended_use not in {'machine', 'human', 'interchange', 'originals'}:
            raise StratboxValueError('product.contract_invalid')
        limit(self.schema, 'product.contract_invalid', 1000)
        for name in ('required_metrics', 'required_sheets', 'limitations'):
            texts(getattr(self, name), 'product.contract_invalid')


@dataclass(frozen=True, slots=True)
class ProductPublicationPolicy(Identity):
    __semantic_type_id__ = 'data.product_publication_policy'
    allow_known_partial: bool = False
    allow_empty: bool = False
    allow_conditional: bool = False
    permitted_assumptions: tuple[str, ...] = ()
    allow_partial_replacement: bool = False
    require_current: bool = True
    require_available: bool = True
    required_profiles: tuple[str, ...] = ()

    def __post_init__(self):
        for name in ('allow_known_partial', 'allow_empty', 'allow_conditional',
                     'allow_partial_replacement', 'require_current', 'require_available'):
            boolean(getattr(self, name), 'product.contract_invalid')
        texts(self.permitted_assumptions, 'product.contract_invalid', 100)
        texts(self.required_profiles, 'product.contract_invalid', 100)
        if (self.permitted_assumptions and not self.allow_conditional
                or self.allow_partial_replacement and not self.allow_known_partial):
            raise StratboxValueError('product.contract_invalid')


@dataclass(frozen=True, slots=True)
class ProductDefinitionRef(Identity):
    __semantic_type_id__ = 'data.product_definition_ref'
    product_id: str
    definition_identity: str
    catalog_snapshot_identity: str

    def __post_init__(self):
        for value in (self.product_id, self.definition_identity, self.catalog_snapshot_identity):
            text(value, 'product.definition_mismatch')


@dataclass(frozen=True, slots=True)
class ProductSlotKey(Identity):
    """Stable logical publication cell; contains no run, path or data edition."""
    __semantic_type_id__ = 'data.product_slot_key'
    product_id: str
    slot_axes: tuple[tuple[str, str], ...] = ()
    logical_period_key: str = 'fixed'
    variant_id: str = 'default'
    slot_policy: str = 'fixed_scope'

    def __post_init__(self):
        for value in (self.product_id, self.logical_period_key, self.variant_id):
            text(value, 'product.scope_invalid')
        if self.slot_policy not in _SLOT_POLICIES:
            raise StratboxValueError('product.scope_invalid')
        object.__setattr__(self, 'slot_axes', axes(self.slot_axes, 'product.scope_invalid'))


@dataclass(frozen=True, slots=True)
class ProductScope(Identity):
    __semantic_type_id__ = 'data.product_scope'
    product_id: str
    slot_policy: str
    slot_axes: tuple[tuple[str, str], ...]
    logical_period_key: str
    coverage_scope: ScopeRef
    measurement_window: PeriodRef | None = None
    knowledge_policy: str = 'latest'
    knowledge_cut: KnowledgeCut | None = None
    evaluated_at: datetime | None = None
    variant_id: str = 'default'

    def __post_init__(self):
        slot = ProductSlotKey(self.product_id, self.slot_axes, self.logical_period_key,
                              self.variant_id, self.slot_policy)
        object.__setattr__(self, 'slot_axes', slot.slot_axes)
        if (not isinstance(self.coverage_scope, ScopeRef)
                or self.measurement_window is not None and not isinstance(self.measurement_window, PeriodRef)
                or self.knowledge_policy not in {'latest', 'pinned', 'as_of'}
                or self.knowledge_cut is not None and not isinstance(self.knowledge_cut, KnowledgeCut)):
            raise StratboxValueError('product.scope_invalid')
        if self.evaluated_at is not None:
            object.__setattr__(self, 'evaluated_at', utc(self.evaluated_at, 'product.scope_invalid'))
        if self.slot_policy == 'fixed_period' and self.measurement_window is None:
            raise StratboxValueError('product.scope_invalid')

    @property
    def slot(self):
        return ProductSlotKey(self.product_id, self.slot_axes, self.logical_period_key,
                              self.variant_id, self.slot_policy)


@dataclass(frozen=True, slots=True)
class ProductMemberRule(Identity):
    __semantic_type_id__ = 'data.product_member_rule'
    key: MemberKey
    role: str
    allowed_types: tuple[str, ...]
    producer_ids: tuple[str, ...] = ()
    target_ids: tuple[str, ...] = ()
    qualifications: tuple[QualificationRequirement, ...] = ()
    completeness: str = 'complete'
    representation_profile_id: str | None = None
    hard_required: bool = True
    required_metrics: tuple[str, ...] = ()
    required_perimeter: str | None = None
    required_qualification_kinds: tuple[str, ...] = ()
    required_semantics: tuple[tuple[str, str], ...] = ()
    native_type_id: str | None = None

    def __post_init__(self):
        if not isinstance(self.key, MemberKey):
            raise StratboxValueError('product.contract_invalid')
        text(self.role, 'product.contract_invalid')
        texts(self.allowed_types, 'product.contract_invalid', 100)
        if not self.allowed_types or self.completeness not in {'complete', 'known_partial', 'selected_scope'}:
            raise StratboxValueError('product.contract_invalid')
        for name in ('producer_ids', 'target_ids', 'required_metrics', 'required_qualification_kinds'):
            texts(getattr(self, name), 'product.contract_invalid')
        if set(self.required_qualification_kinds) - QUALIFICATION_KINDS:
            raise StratboxValueError('product.contract_invalid')
        object.__setattr__(self, 'required_semantics', axes(self.required_semantics, 'product.contract_invalid'))
        values(self.qualifications, QualificationRequirement, 'product.contract_invalid', 100, distinct=True)
        for value in (self.representation_profile_id, self.required_perimeter, self.native_type_id):
            if value is not None:
                text(value, 'product.contract_invalid')
        boolean(self.hard_required, 'product.contract_invalid')


@dataclass(frozen=True, slots=True)
class ProductCrossMemberRule(Identity):
    __semantic_type_id__ = 'data.product_cross_member_rule'
    kind: str
    roles: tuple[str, ...]

    def __post_init__(self):
        if self.kind not in {'same_period', 'same_unit', 'same_perimeter', 'same_content', 'distinct_content'}:
            raise StratboxValueError('product.contract_invalid')
        texts(self.roles, 'product.contract_invalid', 1000)
        if len(self.roles) < 2:
            raise StratboxValueError('product.contract_invalid')


@dataclass(frozen=True, slots=True)
class ProductRequirements(Identity):
    __semantic_type_id__ = 'data.product_requirements'
    definition: ProductDefinitionRef
    scope: ProductScope
    expectation: ExpectationSet
    member_rules: tuple[ProductMemberRule, ...]
    profiles: tuple[RepresentationProfile, ...]
    policy: ProductPublicationPolicy
    cross_member_rules: tuple[ProductCrossMemberRule, ...] = ()
    limits: ProductLimits = field(default_factory=ProductLimits)
    adhoc_contract: ProductContract | None = None

    def __post_init__(self):
        if (not isinstance(self.definition, ProductDefinitionRef) or not isinstance(self.scope, ProductScope)
                or self.definition.product_id != self.scope.product_id
                or not isinstance(self.expectation, ExpectationSet)
                or self.expectation.scope != self.scope.slot.identity
                or not isinstance(self.policy, ProductPublicationPolicy)
                or not isinstance(self.limits, ProductLimits)):
            raise StratboxValueError('product.requirements_invalid')
        values(self.member_rules, ProductMemberRule, 'product.requirements_invalid', self.limits.max_members)
        values(self.profiles, RepresentationProfile, 'product.requirements_invalid', 100)
        values(self.cross_member_rules, ProductCrossMemberRule, 'product.requirements_invalid', 100)
        keys = tuple(rule.key for rule in self.member_rules)
        expected = (*self.expectation.required, *self.expectation.optional,
                    *(key for group in self.expectation.alternatives for key in group.members))
        if (len(set(keys)) != len(keys) or set(keys) != set(expected)
                or any(key.scope != self.expectation.scope for key in keys)
                or len({rule.role for rule in self.member_rules}) != len(self.member_rules)
                or len({profile.profile_id for profile in self.profiles}) != len(self.profiles)):
            raise StratboxValueError('product.requirements_invalid')
        profiles = {profile.profile_id for profile in self.profiles}
        roles = {rule.role for rule in self.member_rules}
        if (set(self.policy.required_profiles) - profiles
                or any(rule.representation_profile_id not in profiles for rule in self.member_rules
                       if rule.representation_profile_id is not None)
                or any(set(rule.roles) - roles for rule in self.cross_member_rules)):
            raise StratboxValueError('product.requirements_invalid')
        if self.adhoc_contract is not None and (not isinstance(self.adhoc_contract, ProductContract)
                or not self.definition.product_id.startswith('adhoc:')
                or self.adhoc_contract.product_id != self.definition.product_id
                or self.adhoc_contract.identity != self.definition.definition_identity):
            raise StratboxValueError('product.requirements_invalid')
        object.__setattr__(self, 'member_rules', tuple(sorted(self.member_rules, key=lambda rule: rule.key.identity)))
        object.__setattr__(self, 'profiles', tuple(sorted(self.profiles, key=lambda profile: profile.profile_id)))

    @property
    def slot(self):
        return self.scope.slot


@dataclass(frozen=True, slots=True)
class ProductContract(Identity):
    """Authored finite obligations attached to the sole ProductSpec record."""
    __semantic_type_id__ = 'data.product_contract'
    product_id: str
    version: str
    slot_policy: str
    member_rules: tuple[ProductMemberRule, ...]
    profiles: tuple[RepresentationProfile, ...]
    policy: ProductPublicationPolicy = field(default_factory=ProductPublicationPolicy)
    required_roles: tuple[str, ...] = ()
    optional_roles: tuple[str, ...] = ()
    alternatives: tuple[AlternativeGroup, ...] = ()
    allowed_axes: tuple[str, ...] = ()
    required_axes: tuple[str, ...] = ()
    cross_member_rules: tuple[ProductCrossMemberRule, ...] = ()
    limits: ProductLimits = field(default_factory=ProductLimits)
    closed: bool = True
    limitations: tuple[str, ...] = ()

    def __post_init__(self):
        text(self.product_id, 'product.contract_invalid')
        text(self.version, 'product.contract_invalid')
        if (self.slot_policy not in _SLOT_POLICIES or not isinstance(self.policy, ProductPublicationPolicy)
                or not isinstance(self.limits, ProductLimits)):
            raise StratboxValueError('product.contract_invalid')
        boolean(self.closed, 'product.contract_invalid')
        values(self.member_rules, ProductMemberRule, 'product.contract_invalid', self.limits.max_members)
        values(self.profiles, RepresentationProfile, 'product.contract_invalid', 100)
        values(self.alternatives, AlternativeGroup, 'product.contract_invalid', 1000)
        values(self.cross_member_rules, ProductCrossMemberRule, 'product.contract_invalid', 100)
        for name in ('required_roles', 'optional_roles', 'allowed_axes', 'required_axes', 'limitations'):
            texts(getattr(self, name), 'product.contract_invalid')
        roles = {rule.role: rule for rule in self.member_rules}
        expected = set(self.required_roles) | set(self.optional_roles)
        group_keys = {key for group in self.alternatives for key in group.members}
        group_roles = {rule.role for rule in self.member_rules if rule.key in group_keys}
        if (len(roles) != len(self.member_rules) or len({rule.key for rule in self.member_rules}) != len(roles)
                or set(self.required_roles) & set(self.optional_roles) or expected & group_roles
                or expected | group_roles != set(roles)
                or any(rule.key.scope != self.product_id for rule in self.member_rules)
                or group_keys - {rule.key for rule in self.member_rules}
                or set(self.required_axes) - set(self.allowed_axes)
                or any(set(rule.roles) - set(roles) for rule in self.cross_member_rules)):
            raise StratboxValueError('product.contract_invalid')
        profiles = {profile.profile_id for profile in self.profiles}
        if (len(profiles) != len(self.profiles) or set(self.policy.required_profiles) - profiles
                or any(rule.representation_profile_id not in profiles for rule in self.member_rules
                       if rule.representation_profile_id is not None)):
            raise StratboxValueError('product.contract_invalid')
        # Validate overlap/minimum semantics through the existing common owner.
        ExpectationSet(self.product_id, 'declaration', tuple(roles[role].key for role in self.required_roles),
                       tuple(roles[role].key for role in self.optional_roles), self.alternatives,
                       self.closed, self.limitations)
        object.__setattr__(self, 'member_rules', tuple(sorted(self.member_rules, key=lambda rule: rule.role)))
        object.__setattr__(self, 'profiles', tuple(sorted(self.profiles, key=lambda profile: profile.profile_id)))

    def definition_ref(self, snapshot_identity):
        return ProductDefinitionRef(self.product_id, self.identity, snapshot_identity)

    def requirements(self, scope, snapshot_identity):
        """Expand obligations without looking at received or successful outputs."""
        if (not isinstance(scope, ProductScope) or scope.product_id != self.product_id
                or scope.slot_policy != self.slot_policy
                or set(dict(scope.slot_axes)) - set(self.allowed_axes)
                or set(self.required_axes) - set(dict(scope.slot_axes))):
            raise StratboxValueError('product.scope_invalid')
        rebound = {rule.key: replace(rule.key, scope=scope.slot.identity) for rule in self.member_rules}
        rules = tuple(replace(rule, key=rebound[rule.key]) for rule in self.member_rules)
        roles = {rule.role: rule.key for rule in rules}
        expectation = ExpectationSet(scope.slot.identity, fingerprint((self.identity, scope)),
            tuple(roles[role] for role in self.required_roles), tuple(roles[role] for role in self.optional_roles),
            tuple(replace(group, members=tuple(rebound[key] for key in group.members)) for group in self.alternatives),
            self.closed, self.limitations)
        return ProductRequirements(self.definition_ref(snapshot_identity), scope, expectation, rules,
            self.profiles, self.policy, self.cross_member_rules, self.limits,
            self if self.product_id.startswith('adhoc:') else None)


@dataclass(frozen=True, slots=True)
class ProductBuildRequest(Identity):
    __semantic_type_id__ = 'data.product_build_request'
    requirements: ProductRequirements
    target_mode: str = 'managed'
    requested_profiles: tuple[str, ...] = ()
    permitted_assumptions: tuple[str, ...] = ()

    def __post_init__(self):
        if (not isinstance(self.requirements, ProductRequirements)
                or self.target_mode not in {'analytical', 'one_shot', 'managed'}):
            raise StratboxValueError('product.requirements_invalid')
        texts(self.requested_profiles, 'product.requirements_invalid', 100)
        texts(self.permitted_assumptions, 'product.requirements_invalid', 100)
        if (set(self.requested_profiles) - {profile.profile_id for profile in self.requirements.profiles}
                or set(self.permitted_assumptions) - set(self.requirements.policy.permitted_assumptions)):
            raise StratboxValueError('product.requirements_invalid')
