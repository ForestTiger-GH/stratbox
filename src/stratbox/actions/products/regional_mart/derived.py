"""Build the two lower-frequency series from a single, revision-resolved monthly ledger."""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from itertools import groupby
import json

from stratbox.shared.time.aggregation import Frequency, PeriodRule, aggregate_period


def _groups(matrix, metric):
    cursor = matrix.db.execute(
        'SELECT territory, day, number, status FROM cells WHERE metric=? ORDER BY territory, day',
        (metric,))
    for row_id, rows in groupby(cursor, key=lambda row: row[0]):
        matrix.checkpoint()
        values, states = {}, {}
        for _, stamp, value, state in rows:
            day = date.fromisoformat(stamp)
            values[day] = Decimal(value) if value is not None else None
            states[day] = state
        yield row_id, values, states


def _records(matrix, role, spec):
    frequency = Frequency(role)
    metric = spec.metric_id
    for row, values, states in _groups(matrix, metric):
        for day in matrix.axes[role]:
            if spec.rule != PeriodRule.SUM and day not in states:
                continue
            result = aggregate_period(values, end=day, frequency=frequency, rule=spec.rule)
            if spec.rule == PeriodRule.SUM:
                if not any(d in states for d in result.inputs):
                    continue
                if all(states.get(d) == 'not_applicable' for d in result.inputs):
                    state = 'not_applicable'
                elif result.missing:
                    state = 'incomplete'
                else:
                    state = 'calculated'
            else:
                state = states[day]
            yield (role, metric, row, result.start.isoformat(), day.isoformat(),
                   str(result.value) if result.value is not None else None, state, spec.rule.value,
                   json.dumps([d.isoformat() for d in result.inputs], separators=(',', ':')),
                   json.dumps([d.isoformat() for d in result.missing], separators=(',', ':')))


def derive(matrix):
    """Only store populated or partially observed periods. The axes retain every gap."""
    with matrix.db:
        matrix.db.execute('DELETE FROM periods')
        for role in ('quarterly', 'annual'):
            for spec in matrix.plans[role]:
                matrix.checkpoint()
                matrix.db.executemany('INSERT INTO periods VALUES (?,?,?,?,?,?,?,?,?,?)',
                                      _records(matrix, role, spec))
