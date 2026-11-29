"""History revisions semantic contracts."""
from __future__ import annotations
from stratbox.shared.errors import StratboxValueError

from stratbox.shared.data.codecs.identity import fingerprint
from stratbox.shared.data.history.ledger import _compatible
from stratbox.shared.data.history.ledger import _expectations
from stratbox.shared.data.history.ledger import _observation_payload
from stratbox.shared.data.history.ledger import _result
from stratbox.shared.data.history.ledger import _union_ledgers
from stratbox.shared.data.history.ledger import stable_semantics
from stratbox.shared.data.history.membership import HistoryMembership
from stratbox.shared.data.history.models import RevisionDecision
from stratbox.shared.data.history.policy import revision_policy
from stratbox.shared.data.history.membership import HISTORY_SCHEMA



def resolve_revisions(datasets, policy):
    """Resolve a view from exact retained candidates without discarding vintages."""
    policy = revision_policy(policy)
    datasets = tuple(datasets)
    _compatible(datasets, policy.allow_cross_source)
    members, rows, candidates, active, inherited, grain, ledgers = _union_ledgers(datasets,
        grain=policy.grain, limits=policy.limits)
    by_member = {member.identity: member for member in members}
    by_row = {row.identity: row.value for row in rows}
    order = {key: index for index, key in enumerate(policy.ordered_revisions or policy.ordered_issues)}
    def rank(candidate):
        member = by_member[candidate.member_id]
        key = (None if member.revision is None else member.revision.identity) if policy.ordered_revisions else member.issue_id
        if key not in order:
            raise StratboxValueError("history.revision_order_incomplete")
        return order[key]
    groups = {}
    for candidate in candidates:
        groups.setdefault(candidate.coordinate, []).append(candidate)
    decisions, eligible_ids = [], []
    for coordinate in active:
        all_candidates = groups.get(coordinate, ())
        eligible = tuple(candidate for candidate in all_candidates
            if policy.as_of is None or rank(candidate) <= order[policy.as_of])
        eligible_ids.extend(item.identity for item in eligible)
        if not eligible:
            selected, rule = (), "unavailable"
        elif len(eligible) == 1:
            selected, rule = eligible, "unique"
        elif len({_observation_payload(by_row[item.row_identity], policy) for item in eligible}) == 1:
            if policy.equal_duplicates == "reject":
                raise StratboxValueError("history.equal_duplicate_rejected")
            selected, rule = eligible, "equal"
        else:
            if policy.conflicts == "reject":
                raise StratboxValueError("history.ambiguous_revision")
            best = (max if policy.conflicts == "latest" else min)(rank(item) for item in eligible)
            selected = tuple(item for item in eligible if rank(item) == best)
            if len({_observation_payload(by_row[item.row_identity], policy) for item in selected}) != 1:
                raise StratboxValueError("history.ambiguous_same_revision")
            rule = policy.conflicts
        selected_ids = tuple(sorted(item.identity for item in selected))
        # A stable representative makes input permutation irrelevant while the
        # decision still names every equal candidate's exact source evidence.
        decisions.append(RevisionDecision(coordinate, selected_ids,
            tuple(sorted(item.identity for item in all_candidates if item.identity not in set(selected_ids))),
            rule, selected_ids[0] if selected_ids else None, policy.identity))
    if sum(bool(decision.selected_candidates) for decision in decisions) > policy.max_rows:
        raise StratboxValueError("history.row_limit")
    expected = {item.identity: item for item in (*policy.expected_members, *_expectations(members, policy.expected_issues))}
    previous_selections = tuple(dataset.history_membership.selection_coverage for dataset in datasets
        if isinstance(dataset.history_membership, HistoryMembership) and dataset.history_membership.selection_coverage is not None)
    selection = previous_selections[0] if len(datasets) == 1 and previous_selections else None
    selection_scopes = {fingerprint(value): value for ledger in ledgers for value in ledger.selection_scopes}
    membership = HistoryMembership(HISTORY_SCHEMA, members, rows, candidates, active, tuple(decisions),
        fingerprint(stable_semantics(datasets[0])), grain=grain, expectations=inherited,
        view_expectations=tuple(expected[key] for key in sorted(expected)),
        eligible_candidates=tuple(sorted(eligible_ids)), policy_identity=policy.identity,
        selection_identity=selection.selector_identity if selection is not None else None,
        selection_coverage=selection,
        selection_scopes=tuple(selection_scopes[key] for key in sorted(selection_scopes)), limits=policy.limits)
    result = _result(datasets, membership, qualification="explicit_revision_policy")
    return result, membership.revisions
