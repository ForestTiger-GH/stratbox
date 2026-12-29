"""Expected escrow observations on the selected publication and territory axes."""

from collections import Counter
from datetime import date

from stratbox.shared.errors import StratboxValueError

from stratbox.domains.russia.cbr.common.escrow import (
    CUMULATIVE_BASIS, INDICATORS, MONTHLY_BASIS, REVEALED_INDICATORS,
    escrow_comparable, source_indicators,
)


def observations(rows):
    for row in rows:
        dims = dict(row["dimensions"])
        yield (row["subject"], row["reporting_date"], row["metric"], row["value"],
               dims["row_kind"], row["value_status"], dims["source_period_basis"])


def _applicable(metric, kind):
    if INDICATORS[metric].unit != "percent":
        return True
    # The weighted series also includes a published national observation.
    return kind == "federal_district" or (kind == "rf_total" and metric.startswith("weighted_"))


def _state(cells, metric, day, kind):
    if metric not in cells:
        return "absent"
    value, status, basis = cells[metric]
    if metric in REVEALED_INDICATORS:
        expected = MONTHLY_BASIS if escrow_comparable(metric, day) else CUMULATIVE_BASIS
        if basis != expected:
            return "basis_conflict"
    if status == "reported" and value is not None:
        return "reported"
    # The survey withholds regional debt below ten active contracts. An
    # absent column or an unknown contract count cannot establish suppression.
    if metric == "debt_mln_rub" and kind == "region" and status in {"blank", "withheld"}:
        count, state, _ = cells.get("active_credit_contracts_count", (None, None, None))
        if state == "reported" and count is not None and 0 <= count < 10 and count == int(count):
            return "withheld"
    return status if status in {"blank", "dash", "unparsed"} else "missing"


def coverage(rows, issues, regions):
    """Count numbers only at their own coordinates, after the territorial selection."""
    selected = set(regions)
    panel, kinds, selected_kinds = {}, {}, {}
    for subject, issue, metric, value, kind, status, basis in rows:
        if subject in selected:
            cells = panel.setdefault((issue, subject), {})
            if metric in cells or kinds.get((issue, subject), kind) != kind:
                raise StratboxValueError('cbr.observation_duplicate')
            cells[metric] = value, status, basis
            kinds[issue, subject] = kind
            selected_kinds[subject] = kind
    summary, expected, incomplete = {}, set(), set()
    for issue in issues:
        day = date.fromisoformat(issue)
        applicable = source_indicators(day)
        counts, examples = {}, []
        for metric in INDICATORS:
            if metric not in applicable:
                continue
            states = Counter()
            for subject in regions:
                key = issue, subject
                kind = kinds.get(key, selected_kinds.get(subject))
                if not _applicable(metric, kind):
                    states["not_applicable"] += 1
                    continue
                state = _state(panel.get(key, {}), metric, day, kind)
                states[state] += 1
                if state not in {"reported", "withheld"} and len(examples) < 12:
                    examples.append(dict(subject=subject, metric=metric, status=state))
            required = len(regions) - states["not_applicable"] - states["withheld"]
            missing = required - states["reported"]
            if required:
                expected.add(metric)
            if missing:
                incomplete.add(metric)
            counts[metric] = dict(required=required, reported=states["reported"], missing=missing,
                                  statuses=dict(states))
        summary[issue] = dict(metrics=counts, missing_examples=examples,
                              not_applicable=tuple(m for m in INDICATORS if m not in applicable))
    return summary, tuple(m for m in INDICATORS if m in expected), tuple(m for m in INDICATORS if m in incomplete)
