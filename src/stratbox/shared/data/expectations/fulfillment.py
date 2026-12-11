"""Portable observations, assessed obligations and bounded projections."""
from dataclasses import dataclass
from itertools import islice
import json

from stratbox.shared.data.codecs.canonical import canonical_tree
from stratbox.shared.data.expectations.models import (
    MAX_MEMBERS, PHASES, CoverageEvaluation, MemberKey, _token,
)
from stratbox.shared.errors import StratboxValueError


POLICIES = frozenset({'report', 'require_complete', 'allow_known_partial'})


@dataclass(frozen=True, slots=True)
class CoverageObservation:
    """Membership attested by the producer of a bound witness port."""
    __semantic_type_id__ = 'data.fulfillment_observation'
    members: tuple[MemberKey, ...]
    closed: bool = False

    def __post_init__(self):
        if (type(self.closed) is not bool or not isinstance(self.members, tuple)
                or len(self.members) > MAX_MEMBERS
                or any(not isinstance(member, MemberKey) for member in self.members)):
            raise StratboxValueError('expectation.invalid_evaluation_request')


@dataclass(frozen=True, slots=True)
class FulfillmentRecord:
    """One scope decision rooted in exact accepted witness occurrences."""
    __semantic_type_id__ = 'data.fulfillment_record'
    run_id: str
    scope_id: str
    action_id: str
    rule_id: str
    phase: str
    basis_identity: str
    expectation_identity: str
    policy: str
    applicability: str
    reason_code: str
    admission: str
    coverage: CoverageEvaluation | None = None
    witnesses: tuple = ()
    execution_outcome: str | None = None
    decision_ids: tuple[str, ...] = ()

    def __post_init__(self):
        from stratbox.shared.data.state_evidence import AcceptedUseRef

        for value in (self.run_id, self.scope_id, self.action_id, self.rule_id,
                      self.basis_identity, self.expectation_identity, self.reason_code):
            _token(value)
        if (self.phase not in PHASES or self.policy not in POLICIES
                or self.applicability not in {'pending', 'assessed', 'not_applicable'}
                or self.admission not in {'pending', 'allowed', 'blocked', 'not_applicable'}
                or not isinstance(self.witnesses, tuple) or len(self.witnesses) > 16
                or any(not isinstance(ref, AcceptedUseRef) for ref in self.witnesses)
                or not isinstance(self.decision_ids, tuple) or len(self.decision_ids) > 64):
            raise StratboxValueError('expectation.invalid_evaluation')
        for decision in self.decision_ids:
            _token(decision)
        if self.coverage is not None and (not isinstance(self.coverage, CoverageEvaluation)
                or self.coverage.phase != self.phase or self.coverage.basis_identity != self.basis_identity
                or self.coverage.expectation_identity != self.expectation_identity):
            raise StratboxValueError('expectation.invalid_evaluation')

    @property
    def status(self):
        if self.applicability != 'assessed':
            return self.applicability
        return self.coverage.status if self.coverage else 'unknown'


@dataclass(frozen=True, slots=True)
class FulfillmentPage:
    records: tuple[FulfillmentRecord, ...]
    version: int
    next_offset: int | None = None
    next_cursor: str | None = None
    availability: str = 'recorded'
    publication_refs: tuple = ()


def validate_fulfillment_page(scope_id, offset, limit, max_bytes):
    if (scope_id is not None and (not isinstance(scope_id, str) or not scope_id)
            or type(offset) is not int or offset < 0
            or type(limit) is not int or not 1 <= limit <= 1000
            or type(max_bytes) is not int or not 1 <= max_bytes <= 4 * 1024**2):
        raise StratboxValueError('evidence.query_invalid')


def fulfillment_page(records, *, scope_id, offset, limit, max_bytes, version, availability):
    validate_fulfillment_page(scope_id, offset, limit, max_bytes)
    selection = (record for record in records if scope_id is None or record.scope_id == scope_id)
    rows, size, next_offset = [], 0, None
    for record in islice(selection, offset, offset + limit + 1):
        amount = len(json.dumps(canonical_tree(record), ensure_ascii=False).encode())
        if len(rows) == limit or size + amount > max_bytes:
            if not rows:
                raise StratboxValueError('evidence.page_limit')
            next_offset = offset + len(rows)
            break
        rows.append(record)
        size += amount
    return FulfillmentPage(tuple(rows), version, next_offset=next_offset, availability=availability)
