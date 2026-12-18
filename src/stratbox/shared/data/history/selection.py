"""History selection semantic contracts."""
from __future__ import annotations
from stratbox.shared.errors import StratboxValueError

from dataclasses import dataclass, field, fields, is_dataclass, replace
from stratbox.shared.data.codecs.identity import fingerprint
from stratbox.shared.data.history.ledger import _expectations
from stratbox.shared.data.history.ledger import _result
from stratbox.shared.data.history.ledger import history_for
from stratbox.shared.data.history.models import RevisionDecision
from stratbox.shared.data.observation_identity import observation_key



def project_history(dataset, rows, *, query_identity=None, expected_coordinates=()):
    """Freeze a selected view's coordinates and retain only their candidates."""
    original = history_for(dataset)
    rows = tuple(rows)
    # history_for validates a pre-existing view against its representatives,
    # or computes the exact rows for an original. Never admit a non-selected
    # historical alternative just because it is present in the ledger.
    visible = {decision.representative for decision in original.revisions
               if decision.representative is not None}
    current = {item.row_identity for item in original.candidates if item.identity in visible}
    if any(fingerprint(row) not in current for row in rows):
        raise StratboxValueError("history.projection_not_subset")
    active = tuple(dict.fromkeys((*expected_coordinates,
        *(observation_key(row, original.grain or None) for row in rows))))
    selected = set(active)
    candidates = tuple(item for item in original.candidates if item.coordinate in selected)
    candidate_ids = {item.identity for item in candidates}
    row_ids = {item.row_identity for item in candidates}
    decisions = {item.coordinate: item for item in original.revisions}
    membership = replace(original, rows=tuple(item for item in original.rows if item.identity in row_ids),
        candidates=candidates, active_scope=active,
        revisions=tuple(decisions.get(coordinate, RevisionDecision(coordinate, (), rule="unavailable")) for coordinate in active),
        eligible_candidates=tuple(key for key in original.eligible_candidates if key in candidate_ids),
        selection_identity=query_identity)
    return membership


def set_history_expectations(dataset, expected_issues=(), expected_members=()):
    membership = history_for(dataset)
    additions = (*_expectations(membership.members, expected_issues), *tuple(expected_members))
    expected = {value.identity: value for value in (*membership.expectations, *additions)}
    membership = replace(membership, expectations=tuple(expected[key] for key in sorted(expected)))
    result = _result((dataset,), membership, qualification="explicit_issue_coverage", rows=dataset.rows)
    return result
