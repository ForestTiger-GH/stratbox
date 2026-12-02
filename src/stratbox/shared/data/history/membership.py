"""History membership semantic contracts."""
from __future__ import annotations
from stratbox.shared.errors import StratboxValueError

from dataclasses import dataclass, field, fields, is_dataclass, replace
from stratbox.shared.data.codecs.identity import fingerprint
from stratbox.shared.data.history.models import HistoryCandidate
from stratbox.shared.data.history.models import HistoryExpectation
from stratbox.shared.data.history.models import HistoryLimits
from stratbox.shared.data.history.models import HistoryMember
from stratbox.shared.data.history.models import HistoryRow
from stratbox.shared.data.history.models import RevisionDecision
from stratbox.shared.data.history.models import _bounded_size
from stratbox.shared.data.history.models import _tokens
from stratbox.shared.data.selection import observation_key

HISTORY_SCHEMA = "stratbox.history.candidates.v2"

@dataclass(frozen=True, slots=True)
class HistoryMembership:
    # Required schema and normalized tables make old lossy envelopes fail closed.
    __semantic_type_id__ = 'data.history_membership'
    schema: str
    members: tuple[HistoryMember, ...]
    rows: tuple[HistoryRow, ...]
    candidates: tuple[HistoryCandidate, ...]
    active_scope: tuple[str, ...]
    revisions: tuple[RevisionDecision, ...]
    semantics_identity: str
    grain: tuple[str, ...] = ()
    expectations: tuple[HistoryExpectation, ...] = ()
    view_expectations: tuple[HistoryExpectation, ...] = ()
    eligible_candidates: tuple[str, ...] = ()
    policy_identity: str | None = None
    selection_identity: str | None = None
    selection_coverage: object | None = None
    selection_scopes: tuple[object, ...] = ()
    limits: HistoryLimits = HistoryLimits()

    def __post_init__(self):
        if self.schema != HISTORY_SCHEMA or not isinstance(self.semantics_identity, str) or not self.semantics_identity:
            raise StratboxValueError("history.unsupported_schema")
        if not isinstance(self.limits, HistoryLimits):
            raise StratboxValueError("history.typed_limits_required")
        for name, kind in (("members", HistoryMember), ("rows", HistoryRow), ("candidates", HistoryCandidate),
                           ("revisions", RevisionDecision), ("expectations", HistoryExpectation),
                           ("view_expectations", HistoryExpectation)):
            values = tuple(getattr(self, name))
            if any(not isinstance(value, kind) for value in values):
                raise StratboxValueError("history.typed_ledger_required")
            object.__setattr__(self, name, values)
        for name in ("active_scope", "grain", "eligible_candidates"):
            object.__setattr__(self, name, _tokens(getattr(self, name), "history.scope_invalid", limit=10000000))
        limits = self.limits
        if not self.members:
            raise StratboxValueError("history.member_required")
        if len(self.members) > limits.max_members:
            raise StratboxValueError("history.member_limit")
        if len(self.candidates) > limits.max_candidates:
            raise StratboxValueError("history.candidate_limit")
        if len(self.active_scope) > limits.max_coordinates:
            raise StratboxValueError("history.coordinate_limit")
        if sum(len(member.certificate_ids) for member in self.members) > limits.max_witnesses:
            raise StratboxValueError("history.witness_limit")
        members, rows, candidates = ({value.identity: value for value in values}
                                    for values in (self.members, self.rows, self.candidates))
        if any(fingerprint(row.value) != row.identity for row in self.rows):
            raise StratboxValueError("history.row_identity_mismatch")
        if any(len(index) != len(values) for index, values in
               ((members, self.members), (rows, self.rows), (candidates, self.candidates))):
            raise StratboxValueError("history.duplicate_identity")
        active = set(self.active_scope)
        member_coordinates = {key: set(member.coordinates) for key, member in members.items()}
        ordinals = set()
        grouped = {}
        for candidate in self.candidates:
            member, row = members.get(candidate.member_id), rows.get(candidate.row_identity)
            if (member is None or row is None or candidate.coordinate not in active
                    or candidate.coordinate != observation_key(row.value, self.grain or None)
                    or observation_key(row.value) not in member_coordinates[candidate.member_id]):
                raise StratboxValueError("history.candidate_binding_invalid")
            ordinal = candidate.member_id, candidate.ordinal
            if ordinal in ordinals:
                raise StratboxValueError("history.candidate_ordinal_conflict")
            ordinals.add(ordinal)
            grouped.setdefault(candidate.coordinate, set()).add(candidate.identity)
        if set(rows) != {candidate.row_identity for candidate in self.candidates}:
            raise StratboxValueError("history.unbound_row_payload")
        eligible = set(self.eligible_candidates)
        if not eligible <= set(candidates):
            raise StratboxValueError("history.eligible_candidate_invalid")
        decisions = {decision.coordinate: decision for decision in self.revisions}
        if len(decisions) != len(self.revisions) or set(decisions) != active:
            raise StratboxValueError("history.decision_scope_invalid")
        for coordinate, decision in decisions.items():
            if (set(decision.selected_candidates) | set(decision.alternative_candidates)) != grouped.get(coordinate, set()):
                raise StratboxValueError("history.decision_evidence_incomplete")
            if not set(decision.selected_candidates) <= eligible:
                raise StratboxValueError("history.selected_candidate_ineligible")
        for expectations in (self.expectations, self.view_expectations):
            if len({expectation.identity for expectation in expectations}) != len(expectations):
                raise StratboxValueError("history.duplicate_expectation")
        from stratbox.shared.data.coverage import SelectedScopeCoverage
        scopes = tuple(self.selection_scopes)
        if (self.selection_coverage is not None and not isinstance(self.selection_coverage, SelectedScopeCoverage)
                or any(not isinstance(value, SelectedScopeCoverage) for value in scopes)):
            raise StratboxValueError("history.selection_coverage_invalid")
        object.__setattr__(self, "selection_scopes", scopes)
        _bounded_size(self.rows, limits.max_payload_bytes, "history.payload_limit")
        _bounded_size((self.members, self.rows, self.candidates, self.active_scope, self.revisions,
            self.semantics_identity, self.grain, self.expectations, self.view_expectations,
            self.eligible_candidates, self.policy_identity, self.selection_identity,
            self.selection_coverage, self.selection_scopes, self.limits), limits.max_encoded_bytes, "history.encoded_limit")

    @property
    def all_expectations(self):
        return tuple({value.identity: value for value in (*self.expectations, *self.view_expectations)}.values())

    @property
    def expected_issues(self):
        return tuple(dict.fromkeys(item.issue_id for item in self.all_expectations))

    @property
    def missing_expectations(self):
        members = {member.identity: member for member in self.members}
        eligible = set(self.eligible_candidates)
        observed = {}
        for member in self.members:
            if not member.coordinates:
                observed[member.identity] = set()
        for candidate in self.candidates:
            if candidate.identity in eligible:
                observed.setdefault(candidate.member_id, set()).add(candidate.coordinate)
        scoped = {}
        coordinates_index = {}
        for key in observed:
            member = members[key]
            revision = member.revision.revision_id if member.revision is not None else None
            scopes = {(member.source_id, member.issue_id, None, None)}
            if revision is not None:
                scopes.add((member.source_id, member.issue_id, None, revision))
            for asset in member.asset_ids:
                scopes.add((member.source_id, member.issue_id, asset, None))
                if revision is not None:
                    scopes.add((member.source_id, member.issue_id, asset, revision))
            for scope in scopes:
                scoped.setdefault(scope, set()).add(key)
            for coordinate in observed[key]:
                coordinates_index.setdefault((member.source_id, member.issue_id, coordinate), set()).add(key)
        missing = []
        for item in self.all_expectations:
            candidates = scoped.get((item.source_id, item.issue_id, item.asset_id or None, item.revision_id), set())
            if item.coordinates:
                matching_sets = (candidates, *(coordinates_index.get((item.source_id, item.issue_id, coordinate), set())
                    for coordinate in item.coordinates))
                shortest = min(matching_sets, key=len)
                satisfied = any(all(key in values for values in matching_sets) for key in shortest)
            else:
                satisfied = bool(candidates)
            if not satisfied:
                missing.append(item)
        return tuple(missing)

    @property
    def missing_issues(self):
        return tuple(dict.fromkeys(item.issue_id for item in self.missing_expectations))

    @property
    def missing_coordinates(self):
        return tuple(decision.coordinate for decision in self.revisions if not decision.selected_candidates)

    @property
    def complete(self):
        from stratbox.shared.data.expectations import membership_status
        expected = tuple(value.identity for value in self.all_expectations)
        missing = {value.identity for value in self.missing_expectations}
        return membership_status(expected, (value for value in expected if value not in missing),
            expectation_closed=True, observation_closed=True) == 'complete' and not self.missing_coordinates
