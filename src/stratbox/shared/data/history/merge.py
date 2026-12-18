"""History merge semantic contracts."""
from __future__ import annotations
from stratbox.shared.errors import StratboxValueError

from dataclasses import dataclass, field, fields, is_dataclass, replace
from stratbox.shared.data.codecs.identity import fingerprint
from stratbox.shared.data.history.ledger import _compatible
from stratbox.shared.data.history.ledger import _result
from stratbox.shared.data.history.ledger import _union_ledgers
from stratbox.shared.data.history.ledger import history_grain
from stratbox.shared.data.history.view import stable_semantics
from stratbox.shared.data.history.membership import HistoryMembership
from stratbox.shared.data.history.models import HistoryLimits
from stratbox.shared.data.history.membership import HISTORY_SCHEMA
from stratbox.shared.data.observation_identity import observation_key


def merge_histories(datasets, *, allow_cross_source=False, grain=(), limits=HistoryLimits()):
    """Strictly append disjoint displayed coordinates with complete evidence."""
    datasets = tuple(datasets)
    _compatible(datasets, allow_cross_source)
    visible = set()
    for dataset in datasets:
        for row in dataset.rows:
            coordinate = observation_key(row, history_grain(dataset, grain) or None)
            if coordinate in visible:
                raise StratboxValueError("observations.duplicate_grain")
            visible.add(coordinate)
    members, rows, candidates, active, expectations, actual_grain, ledgers = _union_ledgers(datasets, grain=grain, limits=limits)
    decisions, eligible = {}, set()
    for ledger in ledgers:
        eligible.update(ledger.eligible_candidates)
        for decision in ledger.revisions:
            previous = decisions.get(decision.coordinate)
            if previous is not None and previous.selected_candidates and decision.selected_candidates:
                raise StratboxValueError("observations.duplicate_grain")
            if previous is None or decision.selected_candidates:
                decisions[decision.coordinate] = decision
    grouped = {}
    for candidate in candidates:
        grouped.setdefault(candidate.coordinate, set()).add(candidate.identity)
    combined = tuple(replace(decisions[coordinate],
        alternative_candidates=tuple(sorted(grouped.get(coordinate, set()) - set(decisions[coordinate].selected_candidates))))
        for coordinate in active)
    view_expectations = {value.identity: value for ledger in ledgers for value in ledger.view_expectations}
    selection_scopes = {fingerprint(value): value for ledger in ledgers for value in ledger.selection_scopes}
    membership = HistoryMembership(HISTORY_SCHEMA, members, rows, candidates, active, combined,
        fingerprint(stable_semantics(datasets[0])), grain=actual_grain, expectations=expectations,
        view_expectations=tuple(view_expectations[key] for key in sorted(view_expectations)),
        eligible_candidates=tuple(sorted(eligible)),
        selection_scopes=tuple(selection_scopes[key] for key in sorted(selection_scopes)), limits=limits)
    return _result(datasets, membership, qualification="partitioned_input_coverage",
        rows=tuple(row for dataset in datasets for row in dataset.rows))
