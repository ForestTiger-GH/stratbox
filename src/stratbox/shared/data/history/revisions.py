"""History revisions semantic contracts."""
from __future__ import annotations
from stratbox.shared.errors import StratboxValueError
from datetime import date, datetime, time, timezone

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
    policy_identity = policy.identity
    revision_rule_identity = policy.rule.identity if policy.rule is not None else None
    pinned_revisions = frozenset(policy.pinned_revisions)
    def chronology(candidate):
        member = by_member[candidate.member_id]
        revision = member.revision
        if revision is None or revision.chronology is None:
            raise StratboxValueError('history.revision_chronology_required')
        if policy.rule is not None and (member.source_id != policy.rule.source_id
                or revision.chronology.rule_identity != revision_rule_identity):
            raise StratboxValueError('history.revision_rule_scope_mismatch')
        return revision.chronology
    def rank(candidate):
        member = by_member[candidate.member_id]
        if order:
            key = (None if member.revision is None else member.revision.identity) if policy.ordered_revisions else member.issue_id
            if key not in order:
                raise StratboxValueError("history.revision_order_incomplete")
            return order[key]
        if policy.mode == 'as_published_at':
            value = chronology(candidate).published_at
            if value is None:
                raise StratboxValueError('history.publication_time_unproven')
            return value if isinstance(value, datetime) else datetime.combine(value, time.max, tzinfo=timezone.utc)
        value = chronology(candidate).order
        if value is None:
            raise StratboxValueError('history.revision_order_unproven')
        return value
    def within_cut(candidate):
        if policy.mode == 'latest_qualified':
            chronology(candidate)
        if policy.as_of is not None and rank(candidate) > order[policy.as_of]:
            return False
        if policy.mode == 'pinned_exact':
            member = by_member[candidate.member_id]
            return member.revision is not None and member.revision.identity in pinned_revisions
        if policy.mode == 'as_known_at':
            known = chronology(candidate).known_at
            cut = policy.knowledge_cut
            if known is None or (known.stream_id, known.generation) != (cut.stream_id, cut.generation):
                raise StratboxValueError('history.knowledge_cut_mismatch')
            return known.sequence <= cut.sequence
        if policy.mode == 'as_published_at':
            published = chronology(candidate).published_at
            if published is None:
                raise StratboxValueError('history.publication_time_unproven')
            cutoff = policy.publication_cutoff
            if isinstance(cutoff, datetime):
                if type(published) is date:
                    # A day-only assertion cannot prove an intraday vintage.
                    if published == cutoff.date() and cutoff.time() != time.max:
                        raise StratboxValueError('history.publication_precision_insufficient')
                    published = datetime.combine(published, time.max, tzinfo=timezone.utc)
                return published <= cutoff
            return (published.date() if isinstance(published, datetime) else published) <= cutoff
        return True
    groups = {}
    for candidate in candidates:
        groups.setdefault(candidate.coordinate, []).append(candidate)
    eligible_by_id = {candidate.identity: candidate for candidate in candidates if within_cut(candidate)}
    if policy.rule is not None and policy.rule.scope == 'issue':
        by_issue = {}
        for candidate in eligible_by_id.values():
            member = by_member[candidate.member_id]
            revision = member.revision
            chronology(candidate)  # Verify competence and exact rule before scope use.
            by_issue.setdefault((member.source_id, member.issue_id), {}).setdefault(revision.revision_id, []).append(candidate)
        permitted = set()
        for revisions in by_issue.values():
            if len(revisions) == 1:
                permitted.update(candidate.identity for values in revisions.values() for candidate in values)
                continue
            if policy.mode in {'explicit_order', 'pinned_exact'} and policy.conflicts == 'reject':
                raise StratboxValueError('history.issue_revision_conflict')
            ranks = {key: {rank(candidate) for candidate in values} for key, values in revisions.items()}
            if any(len(values) != 1 for values in ranks.values()):
                raise StratboxValueError('history.issue_revision_order_conflict')
            scores = {key: next(iter(values)) for key, values in ranks.items()}
            latest = policy.conflicts == 'latest' or policy.mode in {'latest_qualified', 'as_known_at', 'as_published_at'}
            best = (max if latest else min)(scores.values())
            chosen = tuple(key for key, score in scores.items() if score == best)
            if len(chosen) != 1:
                raise StratboxValueError('history.issue_revision_order_conflict')
            permitted.update(candidate.identity for candidate in revisions[chosen[0]])
        eligible_by_id = {key: value for key, value in eligible_by_id.items() if key in permitted}
    decisions, eligible_ids = [], []
    for coordinate in active:
        all_candidates = groups.get(coordinate, ())
        eligible = tuple(candidate for candidate in all_candidates if candidate.identity in eligible_by_id)
        eligible_ids.extend(item.identity for item in eligible)
        if not eligible:
            selected, rule = (), "unavailable"
        elif len(eligible) == 1:
            selected, rule = eligible, "unique"
        elif policy.mode in {'latest_qualified', 'as_known_at', 'as_published_at'}:
            if not order and policy.mode != 'as_published_at' and len({chronology(item).rule_identity for item in eligible}) != 1:
                raise StratboxValueError('history.incomparable_revision_rules')
            best = max(rank(item) for item in eligible)
            selected = tuple(item for item in eligible if rank(item) == best)
            revision_keys = {(by_member[item.member_id].source_id,
                by_member[item.member_id].revision.revision_id) for item in selected}
            if len(revision_keys) != 1 or len({_observation_payload(by_row[item.row_identity], policy) for item in selected}) != 1:
                raise StratboxValueError('history.ambiguous_same_revision')
            rule = 'latest'
        elif len({_observation_payload(by_row[item.row_identity], policy) for item in eligible}) == 1:
            if policy.equal_duplicates == "reject":
                raise StratboxValueError("history.equal_duplicate_rejected")
            selected, rule = eligible, "equal"
        else:
            if policy.conflicts == "reject" and policy.mode not in {'latest_qualified', 'as_known_at', 'as_published_at'}:
                raise StratboxValueError("history.ambiguous_revision")
            if not order and policy.mode != 'as_published_at' and len({chronology(item).rule_identity for item in eligible}) != 1:
                raise StratboxValueError('history.incomparable_revision_rules')
            latest = policy.conflicts == 'latest' or policy.mode in {'latest_qualified', 'as_known_at', 'as_published_at'}
            best = (max if latest else min)(rank(item) for item in eligible)
            selected = tuple(item for item in eligible if rank(item) == best)
            if len({_observation_payload(by_row[item.row_identity], policy) for item in selected}) != 1:
                raise StratboxValueError("history.ambiguous_same_revision")
            rule = 'latest' if latest else 'earliest'
        selected_ids = tuple(sorted(item.identity for item in selected))
        selected_set = set(selected_ids)
        # A stable representative makes input permutation irrelevant while the
        # decision still names every equal candidate's exact source evidence.
        decisions.append(RevisionDecision(coordinate, selected_ids,
            tuple(sorted(item.identity for item in all_candidates if item.identity not in selected_set)),
            rule, selected_ids[0] if selected_ids else None, policy_identity))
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
        eligible_candidates=tuple(sorted(eligible_ids)), policy_identity=policy_identity,
        selection_identity=selection.selector_identity if selection is not None else None,
        selection_coverage=selection,
        selection_scopes=tuple(selection_scopes[key] for key in sorted(selection_scopes)), limits=policy.limits)
    result = _result(datasets, membership, qualification="explicit_revision_policy")
    return result, membership.revisions
