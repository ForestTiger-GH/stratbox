"""One bounded set evaluator for every phase and specialized coverage view."""
from __future__ import annotations

from stratbox.shared.data.codecs.identity import fingerprint
from stratbox.shared.data.expectations.models import (
    MAX_MEMBERS, PHASES, CoverageCounts, CoverageEvaluation, ExpectationSet, MemberKey,
)
from stratbox.shared.errors import StratboxValueError


def membership_status(expected, actual, *, expectation_closed, observation_closed, conflicted=False):
    """The common set truth used by specialized coverage representations."""
    if conflicted:
        return 'conflicted'
    if not expectation_closed or not observation_closed or expected is None:
        return 'unknown'
    return 'complete' if set(expected) <= set(actual) else 'partial'


def evaluate_coverage(expectation, actual, *, phase="observed", observation_closed=False,
                      examples_limit=16, max_members=MAX_MEMBERS, duplicate_policy="conflict"):
    """Compare a finite declared universe with a bounded observation stream.

    Open observations establish positive membership only. A missing member is
    classified as not observed until the relevant observation is closed. An
    open expectation remains unknown even if every enumerated member is found.
    Details are hashed once and examples are explicitly bounded.
    """
    if not isinstance(expectation, ExpectationSet) or type(phase) is not str or phase not in PHASES or type(observation_closed) is not bool:
        raise StratboxValueError("expectation.invalid_evaluation_request")
    if (type(max_members) is not int or not 1 <= max_members <= MAX_MEMBERS
            or type(examples_limit) is not int or not 0 <= examples_limit <= 64
            or type(duplicate_policy) is not str or duplicate_policy not in {"conflict", "coalesce"}):
        raise StratboxValueError("expectation.invalid_budget")
    total_expected = len(expectation.required) + len(expectation.optional) + sum(len(v.members) for v in expectation.alternatives)
    if total_expected > max_members:
        raise StratboxValueError("expectation.member_limit")
    observed, conflicts, scanned = set(), set(), 0
    for member in actual:
        scanned += 1
        if scanned > max_members:
            raise StratboxValueError("expectation.observation_limit")
        if not isinstance(member, MemberKey) or member.scope != expectation.scope:
            raise StratboxValueError("expectation.scope_mismatch")
        if member in observed and duplicate_policy == "conflict":
            conflicts.add(member)
        observed.add(member)
    required = set(expectation.required)
    allowed = required | set(expectation.optional)
    unsatisfied = 0
    for group in expectation.alternatives:
        members = set(group.members)
        allowed.update(members)
        if len((observed - conflicts) & members) < group.minimum:
            unsatisfied += 1
    absent = required - observed
    missing = absent if observation_closed else set()
    not_observed = set() if observation_closed else absent
    unexpected = observed - allowed
    status = membership_status(required, observed, expectation_closed=expectation.closed,
        observation_closed=observation_closed, conflicted=bool(conflicts))
    if status == 'complete' and (unsatisfied or unexpected):
        status = 'partial'
    def ordered(values):
        return tuple(sorted(values, key=lambda member: (member.kind, member.scope, member.coordinate)))
    # Proof binds exact typed membership, not only count/example projections.
    observed_ordered = ordered(observed)
    observation_identity = fingerprint((expectation.scope, phase, observation_closed,
        observed_ordered, ordered(conflicts), scanned, duplicate_policy))
    details = (missing, not_observed, unexpected, conflicts)
    examples = tuple(ordered(values)[:examples_limit] for values in details)
    counts = CoverageCounts(len(required), len(observed), len(required & observed), len(missing),
        len(not_observed), len(unexpected), len(conflicts), unsatisfied)
    limitations = tuple(dict.fromkeys((*expectation.limitations,
        *(("expectation.membership_open",) if not expectation.closed else ()),
        *(("expectation.observation_open",) if not observation_closed else ()))))
    return CoverageEvaluation(expectation.scope, expectation.basis_identity, expectation.identity,
        observation_identity, phase, counts, status, observation_closed, *examples,
        any(len(values) > examples_limit for values in details), limitations)
