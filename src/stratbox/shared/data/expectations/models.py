"""Finite expected membership and exact, phase-specific coverage evidence.

An expectation is declared independently of an observation. Neither this model
nor a successful comparison grants accepted-result authority.
"""
from __future__ import annotations

from dataclasses import dataclass

from stratbox.shared.data.codecs.identity import fingerprint
from stratbox.shared.errors import StratboxValueError

MAX_MEMBERS = 1000000
MEMBER_KINDS = frozenset({"issue", "asset", "archive_member", "table", "coordinate", "operand", "scope_output",
                          "product_content", "product_representation", "product_delivery"})
PHASES = frozenset({"observed", "acquired", "retained", "interpreted", "validated", "accepted", "published", "selected",
                    "composed", "qualified", "delivered"})


def _token(value, code="expectation.invalid_identity"):
    if type(value) is not str or not value or len(value) > 4096:
        raise StratboxValueError(code)
    return value


def _members(values, *, limit=MAX_MEMBERS):
    if not isinstance(values, tuple) or len(values) > limit or any(not isinstance(v, MemberKey) for v in values):
        raise StratboxValueError("expectation.invalid_members")
    if len(set(values)) != len(values):
        raise StratboxValueError("expectation.duplicate_member")
    return values


def _ordered(values):
    return tuple(sorted(values, key=lambda member: (member.kind, member.scope, member.coordinate)))


@dataclass(frozen=True, slots=True)
class MemberKey:
    """A semantic coordinate within one explicit scope; tuple encoding is exact."""
    __semantic_type_id__ = "data.expectation_member_key"
    kind: str
    scope: str
    coordinate: tuple[tuple[str, str], ...]

    def __post_init__(self):
        if type(self.kind) is not str or self.kind not in MEMBER_KINDS:
            raise StratboxValueError("expectation.invalid_member_kind")
        _token(self.scope)
        if (not isinstance(self.coordinate, tuple) or not self.coordinate or len(self.coordinate) > 64
                or any(not isinstance(pair, tuple) or len(pair) != 2 for pair in self.coordinate)):
            raise StratboxValueError("expectation.invalid_coordinate")
        for key, value in self.coordinate:
            _token(key, "expectation.invalid_coordinate")
            if type(value) is not str or len(value) > 4096:
                raise StratboxValueError("expectation.invalid_coordinate")
        if len({key for key, _ in self.coordinate}) != len(self.coordinate):
            raise StratboxValueError("expectation.duplicate_axis")
        object.__setattr__(self, "coordinate", tuple(sorted(self.coordinate)))

    @property
    def identity(self):
        return fingerprint(self)


@dataclass(frozen=True, slots=True)
class AlternativeGroup:
    """A minimum number of alternatives satisfy one logical obligation."""
    __semantic_type_id__ = "data.expectation_alternative_group"
    id: str
    members: tuple[MemberKey, ...]
    minimum: int = 1

    def __post_init__(self):
        _token(self.id)
        _members(self.members)
        if type(self.minimum) is not int or not 1 <= self.minimum <= len(self.members):
            raise StratboxValueError("expectation.invalid_alternative_minimum")
        object.__setattr__(self, 'members', _ordered(self.members))


@dataclass(frozen=True, slots=True)
class ExpectationSet:
    """The independent finite universe required by a particular evaluation."""
    __semantic_type_id__ = "data.expectation_set"
    scope: str
    basis_identity: str
    required: tuple[MemberKey, ...] = ()
    optional: tuple[MemberKey, ...] = ()
    alternatives: tuple[AlternativeGroup, ...] = ()
    closed: bool = False
    limitations: tuple[str, ...] = ()

    def __post_init__(self):
        _token(self.scope)
        _token(self.basis_identity)
        _members(self.required)
        _members(self.optional)
        if type(self.closed) is not bool:
            raise StratboxValueError("expectation.invalid_closure")
        if (not isinstance(self.alternatives, tuple) or len(self.alternatives) > MAX_MEMBERS
                or any(not isinstance(v, AlternativeGroup) for v in self.alternatives)
                or len({v.id for v in self.alternatives}) != len(self.alternatives)):
            raise StratboxValueError("expectation.invalid_alternatives")
        all_members = (*self.required, *self.optional, *(v for group in self.alternatives for v in group.members))
        if len(all_members) > MAX_MEMBERS:
            raise StratboxValueError("expectation.member_limit")
        if len(set(all_members)) != len(all_members):
            raise StratboxValueError("expectation.overlapping_obligations")
        if any(v.scope != self.scope for v in all_members):
            raise StratboxValueError("expectation.scope_mismatch")
        if (not isinstance(self.limitations, tuple) or len(self.limitations) > 64
                or len(set(self.limitations)) != len(self.limitations)):
            raise StratboxValueError("expectation.invalid_limitations")
        for value in self.limitations:
            _token(value)
        object.__setattr__(self, 'required', _ordered(self.required))
        object.__setattr__(self, 'optional', _ordered(self.optional))
        object.__setattr__(self, 'alternatives', tuple(sorted(self.alternatives, key=lambda group: group.id)))

    @property
    def identity(self):
        return fingerprint(self)


@dataclass(frozen=True, slots=True)
class CoverageCounts:
    __semantic_type_id__ = "data.coverage_counts"
    required: int
    observed: int
    satisfied: int
    missing: int
    not_observed: int
    unexpected: int
    conflicted: int
    unsatisfied_groups: int

    def __post_init__(self):
        for name in self.__dataclass_fields__:
            if type(getattr(self, name)) is not int or not 0 <= getattr(self, name) <= MAX_MEMBERS:
                raise StratboxValueError("expectation.invalid_counts")
        if self.satisfied + self.missing + self.not_observed != self.required:
            raise StratboxValueError("expectation.conflicting_counts")
        if max(self.satisfied, self.unexpected, self.conflicted) > self.observed:
            raise StratboxValueError("expectation.conflicting_counts")


@dataclass(frozen=True, slots=True)
class CoverageEvaluation:
    """Compact comparison summary; proof identity binds the complete membership."""
    __semantic_type_id__ = "data.coverage_evaluation"
    scope: str
    basis_identity: str
    expectation_identity: str
    observation_identity: str
    phase: str
    counts: CoverageCounts
    status: str
    observation_closed: bool
    missing_examples: tuple[MemberKey, ...] = ()
    not_observed_examples: tuple[MemberKey, ...] = ()
    unexpected_examples: tuple[MemberKey, ...] = ()
    conflicted_examples: tuple[MemberKey, ...] = ()
    examples_truncated: bool = False
    limitations: tuple[str, ...] = ()

    def __post_init__(self):
        for value in (self.scope, self.basis_identity, self.expectation_identity, self.observation_identity):
            _token(value)
        if (type(self.phase) is not str or self.phase not in PHASES or type(self.status) is not str
                or self.status not in {"complete", "partial", "unknown", "conflicted", "not_applicable"}):
            raise StratboxValueError("expectation.invalid_evaluation")
        if (not isinstance(self.counts, CoverageCounts) or type(self.observation_closed) is not bool
                or type(self.examples_truncated) is not bool):
            raise StratboxValueError("expectation.invalid_evaluation")
        if self.status == "complete" and (not self.observation_closed or self.counts.missing
                or self.counts.not_observed or self.counts.conflicted or self.counts.unsatisfied_groups or self.counts.unexpected):
            raise StratboxValueError("expectation.unproved_complete")
        for name in ("missing_examples", "not_observed_examples", "unexpected_examples", "conflicted_examples"):
            values = _members(getattr(self, name), limit=64)
            if any(value.scope != self.scope for value in values):
                raise StratboxValueError("expectation.scope_mismatch")
        detail_counts = ((self.missing_examples, self.counts.missing),
            (self.not_observed_examples, self.counts.not_observed),
            (self.unexpected_examples, self.counts.unexpected),
            (self.conflicted_examples, self.counts.conflicted))
        if (any(len(values) > count for values, count in detail_counts)
                or self.examples_truncated != any(len(values) < count for values, count in detail_counts)
                or self.observation_closed and self.counts.not_observed
                or not self.observation_closed and self.counts.missing):
            raise StratboxValueError('expectation.conflicting_counts')
        if not isinstance(self.limitations, tuple) or len(self.limitations) > 64:
            raise StratboxValueError("expectation.invalid_limitations")
        for value in self.limitations:
            _token(value)

    @property
    def identity(self):
        return fingerprint(self)


def member_key(kind, scope, identity):
    """Bind an existing exact coordinate without delimiter concatenation."""
    return MemberKey(kind, scope, (("identity", identity),))
