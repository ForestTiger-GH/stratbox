"""Independent public issue expectations, calendar bounds and time precision."""
from dataclasses import replace
from datetime import date, datetime, timezone

import pytest

from stratbox.shared.time.calendars import (
    CalendarException, CalendarRule, CalendarSegment, enumerate_expectations,
)
from stratbox.shared.data.expectations import evaluate_coverage
from stratbox.shared.data.codecs.canonical import canonical_tree
from stratbox.shared.data.codecs.portable import restore_tree

NOW = datetime(2026, 12, 1, tzinfo=timezone.utc)


def rule(*segments, exceptions=()):
    return CalendarRule('public.release.rule', 'source', tuple(segments), 'partial_scope',
                        'reviewed.public.calendar', exceptions)


def segment(start, end, cadence='month', **kw):
    return CalendarSegment(start, end, cadence, evidence_ref='reviewed.segment', **kw)


def test_historical_quarters_and_months_are_independent_of_observed_files():
    calendar = rule(segment(date(2024, 1, 1), date(2025, 1, 1), 'quarter'),
                    segment(date(2025, 1, 1), date(2026, 12, 1)))
    expectation = enumerate_expectations(calendar, date(2024, 1, 1), date(2025, 3, 1), evaluated_at=NOW)
    assert tuple(value.issue_key for value in expectation.issues) == (
        '2024-01-01', '2024-04-01', '2024-07-01', '2024-10-01',
        '2025-01-01', '2025-02-01', '2025-03-01')
    assert expectation.closed and all(value.state == 'unknown' for value in expectation.issues)
    assert not expectation.membership(due_only=True).closed
    assert evaluate_coverage(expectation.membership(), (), observation_closed=False).status == 'unknown'
    assert restore_tree(canonical_tree(expectation)) == expectation


def test_due_window_and_leap_month_end_preserve_the_evaluation_instant():
    calendar = rule(segment(date(2024, 1, 1), date(2024, 4, 1), anchor='end', due_after_days=2))
    result = enumerate_expectations(calendar, date(2024, 2, 1), date(2024, 3, 1),
        evaluated_at=datetime(2024, 3, 2, 12, tzinfo=timezone.utc))
    assert len(result.issues) == 1 and result.issues[0].issue_date == date(2024, 2, 29)
    assert result.issues[0].state == 'scheduled'
    later = enumerate_expectations(calendar, date(2024, 2, 1), date(2024, 3, 1),
        evaluated_at=datetime(2024, 3, 3, tzinfo=timezone.utc))
    assert later.issues[0].state == 'due' and later.membership(due_only=True).closed


def test_step_is_anchored_to_the_rule_and_calendar_exceptions_are_exact():
    calendar = rule(segment(date(2024, 1, 1), date(2025, 1, 1), step=2), exceptions=(
        CalendarException(date(2024, 3, 1), 'exclude', 'skip.rule'),
        CalendarException(date(2024, 4, 15), 'include', 'special.rule'),))
    result = enumerate_expectations(calendar, date(2024, 2, 1), date(2024, 6, 1), evaluated_at=NOW)
    assert tuple(value.issue_date for value in result.issues) == (date(2024, 4, 15), date(2024, 5, 1))


def test_unknown_intervals_and_irregular_scopes_cannot_close_history():
    calendar = rule(segment(date(2025, 1, 1), date(2026, 1, 1)))
    result = enumerate_expectations(calendar, date(2024, 12, 1), date(2025, 2, 1), evaluated_at=NOW)
    assert not result.closed and 'calendar.scope_not_closed' in result.limitations
    irregular = rule(segment(date(2025, 1, 1), date(2026, 1, 1), 'irregular'))
    result = enumerate_expectations(irregular, date(2025, 1, 1), date(2025, 2, 1), evaluated_at=NOW)
    assert not result.closed and not result.issues
    unknown = CalendarRule('unknown', 'source')
    assert not enumerate_expectations(unknown, date(2025, 1, 1), date(2025, 2, 1), evaluated_at=NOW).closed


def test_closed_explicit_empty_scope_is_the_only_empty_complete_calendar():
    calendar = rule(segment(date(2025, 1, 1), date(2026, 1, 1), 'explicit'))
    result = enumerate_expectations(calendar, date(2025, 1, 1), date(2025, 2, 1), evaluated_at=NOW)
    assert result.closed and not result.issues
    assert evaluate_coverage(result.membership(), (), observation_closed=True).status == 'complete'


def test_calendar_refuses_overlap_naive_time_and_output_overflow():
    with pytest.raises(ValueError, match='overlapping_segments'):
        rule(segment(date(2025, 1, 1), date(2025, 7, 1)), segment(date(2025, 6, 1), date(2026, 1, 1)))
    calendar = rule(segment(date(1, 1, 1), date(9999, 12, 31), 'day'))
    with pytest.raises(ValueError, match='issue_limit|enumeration_limit'):
        enumerate_expectations(calendar, date(1, 1, 1), date(9999, 12, 30), evaluated_at=NOW, max_items=100)
    with pytest.raises(ValueError, match='aware_time_required'):
        enumerate_expectations(calendar, date(2025, 1, 1), date(2025, 1, 2), evaluated_at=datetime(2026, 1, 1))


def test_large_sparse_step_does_not_scan_each_day():
    calendar = rule(segment(date(1, 1, 1), date(9999, 12, 31), 'day', step=10000))
    result = enumerate_expectations(calendar, date(1, 1, 1), date(9999, 12, 30), evaluated_at=NOW, max_items=1000)
    assert len(result.issues) == 366
