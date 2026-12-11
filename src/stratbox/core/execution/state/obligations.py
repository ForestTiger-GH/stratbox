"""Finite operational inventory of declared subject obligations."""

from __future__ import annotations

from dataclasses import dataclass, replace

from stratbox.shared.data.expectations import CoverageCounts, ExpectationSet


@dataclass(frozen=True, slots=True)
class ObligationProgress:
    scope_id: str
    action_id: str
    rule_id: str
    phase: str
    status: str
    inventory_scope: str | None = None
    basis_identity: str | None = None
    expectation_identity: str | None = None
    known_required: int | None = None
    expected: int | None = None
    alternative_groups: int | None = None
    reason: str | None = None
    applicability: str | None = None
    admission: str | None = None
    coverage_status: str | None = None
    counts: CoverageCounts | None = None
    publication_ref: tuple | None = None


class ObligationIndex:
    """Track only small observations; accepted records remain with their owner."""

    def __init__(self):
        self._rows = {}
        self._keys = []
        self._scopes = {}

    def register(self, scope):
        for item in getattr(scope, 'fulfillment', ()):
            key = scope.scope_id, item.rule.id, item.rule.phase
            row = ObligationProgress(scope.scope_id, scope.action_id, item.rule.id, item.rule.phase,
                                     'expectation_pending')
            if isinstance(item.expectation, ExpectationSet):
                row = self._expectation(row, item.expectation, identity=None)
            self._rows[key] = row
            self._keys.append(key)
            self._scopes.setdefault(scope.scope_id, []).append(key)

    @staticmethod
    def _expectation(row, expectation, *, identity):
        required, alternatives = len(expectation.required), len(expectation.alternatives)
        return replace(row, inventory_scope=expectation.scope, basis_identity=expectation.basis_identity,
                       expectation_identity=identity, known_required=required,
                       expected=required + alternatives if expectation.closed else None,
                       alternative_groups=alternatives, status='witness_pending')

    def observe(self, record, expectation):
        key = record.scope_id, record.rule_id, record.phase
        old = self._rows.get(key)
        if old is None or old.publication_ref is not None:
            return False
        row = self._expectation(old, expectation, identity=record.expectation_identity) if expectation is not None else old
        # The evaluation is provisional until the canonical commit is acknowledged.
        status = 'awaiting_publication' if record.coverage is not None else record.reason_code
        if status == 'expectation_unavailable' and record.applicability == 'pending':
            status = 'expectation_pending'
        if expectation is None and record.reason_code == 'witness_pending':
            status = 'expectation_pending'
        reason = 'publication_pending' if record.coverage is not None else record.reason_code
        row = replace(row, status=status, applicability=record.applicability, reason=reason)
        if row == old:
            return False
        self._rows[key] = row
        return True

    def publish(self, records, reference):
        for record in records:
            key = record.scope_id, record.rule_id, record.phase
            row = self._rows.get(key)
            if row is not None:
                coverage = record.coverage
                self._rows[key] = replace(row, status='recorded', reason=record.reason_code,
                    applicability=record.applicability, admission=record.admission, coverage_status=record.status,
                    counts=coverage.counts if coverage is not None else None, publication_ref=reference)

    def capture(self, scope_id, offset, limit):
        ordered = self._keys if scope_id is None else self._scopes.get(scope_id, ())
        keys = ordered[offset:offset + limit]
        stop = offset + len(keys)
        return tuple(self._rows[key] for key in keys), stop if stop < len(ordered) else None
