"""Qualified public-release calendars with finite enumeration and explicit cuts.

Effective intervals are half-open; query windows are inclusive. Calendars model
public issues rather than organizations' reporting submission obligations.
"""
from __future__ import annotations

from dataclasses import dataclass
from datetime import date, datetime, time, timedelta, timezone

from stratbox.shared.data.codecs.identity import fingerprint
from stratbox.shared.data.expectations import ExpectationSet, MemberKey
from stratbox.shared.errors import StratboxValueError
from stratbox.shared.time.periods import _start, _end

MAX_ISSUES = 100000
_FREQUENCIES = {"day": "D", "week": "W", "month": "M", "quarter": "Q", "year": "Y"}


def _token(value):
    if type(value) is not str or not value or len(value) > 4096:
        raise StratboxValueError("calendar.identity_required")


def _day(value):
    if type(value) is not date:
        raise StratboxValueError("calendar.date_required")


def _utc(value):
    if not isinstance(value, datetime) or value.tzinfo is None or value.utcoffset() is None:
        raise StratboxValueError("calendar.aware_time_required")
    return value.astimezone(timezone.utc)


@dataclass(frozen=True, slots=True)
class CalendarSegment:
    __semantic_type_id__ = "time.calendar_segment"
    date_from: date
    date_until: date
    cadence: str
    anchor: str = "start"
    step: int = 1
    due_after_days: int | None = None
    evidence_ref: str | None = None
    effective_axis: str = "reporting_date"
    explicit_dates: tuple[date, ...] = ()

    def __post_init__(self):
        _day(self.date_from)
        _day(self.date_until)
        if self.date_from >= self.date_until:
            raise StratboxValueError("calendar.invalid_effective_interval")
        if (type(self.cadence) is not str or self.cadence not in {*_FREQUENCIES, "explicit", "irregular", "rolling"}
                or type(self.anchor) is not str or self.anchor not in {"start", "end"}
                or type(self.step) is not int or not 1 <= self.step <= 10000
                or type(self.effective_axis) is not str or self.effective_axis not in {"issue_id", "reporting_date", "publication_date", "measurement_date"}):
            raise StratboxValueError("calendar.invalid_segment")
        if self.due_after_days is not None and (type(self.due_after_days) is not int or not 0 <= self.due_after_days <= 3660):
            raise StratboxValueError("calendar.invalid_due_window")
        if self.evidence_ref is not None:
            _token(self.evidence_ref)
        if (not isinstance(self.explicit_dates, tuple) or len(self.explicit_dates) > MAX_ISSUES
                or any(type(v) is not date or not self.date_from <= v < self.date_until for v in self.explicit_dates)
                or len(set(self.explicit_dates)) != len(self.explicit_dates)
                or self.cadence != "explicit" and self.explicit_dates):
            raise StratboxValueError("calendar.invalid_explicit_dates")
        object.__setattr__(self, "explicit_dates", tuple(sorted(self.explicit_dates)))


@dataclass(frozen=True, slots=True)
class CalendarException:
    __semantic_type_id__ = "time.calendar_exception"
    issue_date: date
    operation: str
    evidence_ref: str

    def __post_init__(self):
        _day(self.issue_date)
        _token(self.evidence_ref)
        if type(self.operation) is not str or self.operation not in {"include", "exclude"}:
            raise StratboxValueError("calendar.invalid_exception")


@dataclass(frozen=True, slots=True)
class CalendarRule:
    __semantic_type_id__ = "time.calendar_rule"
    id: str
    source_id: str
    segments: tuple[CalendarSegment, ...] = ()
    status: str = "unknown"
    evidence_ref: str | None = None
    exceptions: tuple[CalendarException, ...] = ()

    def __post_init__(self):
        _token(self.id)
        _token(self.source_id)
        if type(self.status) is not str or self.status not in {"unknown", "observed_only", "partial_scope", "qualified"}:
            raise StratboxValueError("calendar.invalid_rule_status")
        if (not isinstance(self.segments, tuple) or len(self.segments) > 256
                or any(not isinstance(v, CalendarSegment) for v in self.segments)):
            raise StratboxValueError("calendar.invalid_segments")
        ordered = tuple(sorted(self.segments, key=lambda value: (value.effective_axis, value.date_from)))
        for first, second in zip(ordered, ordered[1:]):
            if first.effective_axis == second.effective_axis and first.date_until > second.date_from:
                raise StratboxValueError("calendar.overlapping_segments")
        if len({v.effective_axis for v in ordered}) > 1:
            raise StratboxValueError("calendar.single_issue_axis_required")
        if self.evidence_ref is not None:
            _token(self.evidence_ref)
        if self.status in {"qualified", "partial_scope"} and (not ordered or not self.evidence_ref
                or any(not v.evidence_ref for v in ordered)):
            raise StratboxValueError("calendar.qualified_evidence_required")
        if (not isinstance(self.exceptions, tuple) or len(self.exceptions) > 10000
                or any(not isinstance(v, CalendarException) for v in self.exceptions)
                or len({v.issue_date for v in self.exceptions}) != len(self.exceptions)):
            raise StratboxValueError("calendar.invalid_exceptions")
        object.__setattr__(self, "segments", ordered)
        object.__setattr__(self, "exceptions", tuple(sorted(self.exceptions, key=lambda v: v.issue_date)))

    @property
    def identity(self):
        return fingerprint(self)


@dataclass(frozen=True, slots=True)
class ExpectedIssue:
    __semantic_type_id__ = "time.expected_issue"
    issue_key: str
    issue_date: date
    axis: str
    rule_identity: str
    due_at: datetime | None
    state: str

    def __post_init__(self):
        _token(self.issue_key)
        _day(self.issue_date)
        _token(self.axis)
        _token(self.rule_identity)
        if type(self.state) is not str or self.state not in {"scheduled", "due", "unknown"}:
            raise StratboxValueError("calendar.invalid_issue_state")
        if self.due_at is not None:
            object.__setattr__(self, "due_at", _utc(self.due_at))
        if (self.due_at is None) != (self.state == "unknown"):
            raise StratboxValueError("calendar.invalid_due_evidence")


@dataclass(frozen=True, slots=True)
class CalendarExpectation:
    __semantic_type_id__ = "time.calendar_expectation"
    rule_identity: str
    source_id: str
    date_from: date
    date_to: date
    axis: str
    evaluated_at: datetime
    issues: tuple[ExpectedIssue, ...]
    closed: bool
    limitations: tuple[str, ...] = ()

    def __post_init__(self):
        _token(self.rule_identity)
        _token(self.source_id)
        _day(self.date_from)
        _day(self.date_to)
        if self.date_from > self.date_to or type(self.closed) is not bool:
            raise StratboxValueError("calendar.invalid_expectation")
        object.__setattr__(self, "evaluated_at", _utc(self.evaluated_at))
        if (not isinstance(self.issues, tuple) or len(self.issues) > MAX_ISSUES
                or any(not isinstance(v, ExpectedIssue) or v.rule_identity != self.rule_identity
                       or v.axis != self.axis or not self.date_from <= v.issue_date <= self.date_to for v in self.issues)
                or len({v.issue_key for v in self.issues}) != len(self.issues)):
            raise StratboxValueError("calendar.invalid_expected_issues")
        if any(v.due_at is not None and ((v.state == 'due') != (self.evaluated_at > v.due_at)) for v in self.issues):
            raise StratboxValueError('calendar.invalid_due_evidence')
        if not isinstance(self.limitations, tuple) or len(self.limitations) > 64:
            raise StratboxValueError("calendar.invalid_limitations")
        for value in self.limitations:
            _token(value)

    @property
    def identity(self):
        return fingerprint(self)

    def membership(self, *, due_only=False):
        """Return independent logical issues, preserving unknown due knowledge."""
        if type(due_only) is not bool:
            raise StratboxValueError("calendar.invalid_due_selection")
        selected = tuple(v for v in self.issues if not due_only or v.state == "due")
        known_due = not due_only or all(v.state != "unknown" for v in self.issues)
        return ExpectationSet(self.source_id, self.identity,
            tuple(MemberKey("issue", self.source_id, (("issue_id", v.issue_key),)) for v in selected),
            closed=self.closed and known_due,
            limitations=tuple(dict.fromkeys((*self.limitations,
                *(("calendar.due_window_unknown",) if not known_due else ())))))


def _ordinal(freq, value):
    if freq == "D":
        return value.toordinal()
    if freq == "W":
        return value.toordinal() // 7
    months = (value.year - 1) * 12 + value.month - 1
    return months // {"M": 1, "Q": 3, "Y": 12}[freq]


def _points(segment, lower, upper, max_scanned):
    if segment.cadence == "explicit":
        if len(segment.explicit_dates) > max_scanned:
            raise StratboxValueError("calendar.enumeration_limit")
        return (value for value in segment.explicit_dates if lower <= value <= upper)
    if segment.cadence not in _FREQUENCIES:
        return iter(())
    freq = _FREQUENCIES[segment.cadence]
    base = _ordinal(freq, _start(freq, segment.date_from))
    def advance(value, periods):
        if freq in {"D", "W"}:
            try:
                return value + timedelta(days=periods * (1 if freq == "D" else 7))
            except OverflowError:
                return None
        month = (value.year - 1) * 12 + value.month - 1 + periods * {"M": 1, "Q": 3, "Y": 12}[freq]
        year, month = divmod(month, 12)
        return date(year + 1, month + 1, 1) if year < 9999 else None
    def values():
        current, scanned = _start(freq, lower), 0
        offset = (_ordinal(freq, current) - base) % segment.step
        if offset:
            current = advance(current, segment.step - offset)
        while current is not None and current <= upper:
            scanned += 1
            if scanned > max_scanned:
                raise StratboxValueError("calendar.enumeration_limit")
            point = current if segment.anchor == "start" else _end(freq, current)
            if lower <= point <= upper:
                yield point
            following = advance(current, segment.step)
            if following is None:
                break
            current = following
    return values()


def enumerate_expectations(rule, date_from, date_to, *, evaluated_at, max_items=10000):
    """Enumerate a finite window without consulting observed publications.

    A due date is the end of the declared UTC calendar day. Its absence is
    retained as unknown, so source absence cannot acquire negative authority.
    """
    if not isinstance(rule, CalendarRule):
        raise StratboxValueError("calendar.typed_rule_required")
    _day(date_from)
    _day(date_to)
    evaluated_at = _utc(evaluated_at)
    if date_from > date_to or type(max_items) is not int or not 1 <= max_items <= MAX_ISSUES:
        raise StratboxValueError("calendar.invalid_window_or_limit")
    axis = rule.segments[0].effective_axis if rule.segments else "reporting_date"
    points, intervals, limitations = {}, [], []
    qualified = rule.status in {"qualified", "partial_scope"}
    for segment in rule.segments:
        # Half-open effective range, inclusive caller window.
        lower = max(date_from, segment.date_from)
        upper = min(date_to, segment.date_until - timedelta(days=1))
        if lower > upper:
            continue
        if qualified and segment.evidence_ref and segment.cadence not in {"irregular", "rolling"}:
            intervals.append((lower, upper))
        else:
            limitations.append("calendar.unqualified_or_observed_scope")
        # Even with a sparse step, scanning is explicitly capped.
        for point in _points(segment, lower, upper, max_items + 1):
            if point in points:
                raise StratboxValueError("calendar.duplicate_issue")
            if len(points) >= max_items:
                raise StratboxValueError("calendar.issue_limit")
            points[point] = segment
    for exception in rule.exceptions:
        if not date_from <= exception.issue_date <= date_to:
            continue
        if exception.operation == "exclude":
            points.pop(exception.issue_date, None)
        elif exception.issue_date not in points:
            if len(points) >= max_items:
                raise StratboxValueError("calendar.issue_limit")
            points[exception.issue_date] = next((segment for segment in rule.segments
                if segment.date_from <= exception.issue_date < segment.date_until), None)
    covered_until = date_from - timedelta(days=1) if date_from > date.min else None
    closed = qualified
    for lower, upper in sorted(intervals):
        if covered_until is None:
            contiguous = lower == date.min
        else:
            contiguous = lower <= covered_until or (covered_until < date.max and lower == covered_until + timedelta(days=1))
        if not contiguous:
            closed = False
        covered_until = max(covered_until, upper) if covered_until is not None else upper
    closed &= covered_until is not None and covered_until >= date_to
    if not closed:
        limitations.append("calendar.scope_not_closed")
    issues = []
    rule_identity = rule.identity
    for point, segment in sorted(points.items()):
        due_at = None
        if qualified and segment is not None and segment.due_after_days is not None:
            try:
                due_day = point + timedelta(days=segment.due_after_days)
                due_at = datetime.combine(due_day, time.max, tzinfo=timezone.utc)
            except OverflowError:
                raise StratboxValueError("calendar.due_date_overflow") from None
        state = "unknown" if due_at is None else "due" if evaluated_at > due_at else "scheduled"
        issues.append(ExpectedIssue(point.isoformat(), point, axis, rule_identity, due_at, state))
    if any(v.due_at is None for v in issues):
        limitations.append("calendar.due_window_unknown")
    return CalendarExpectation(rule_identity, rule.source_id, date_from, date_to, axis,
        evaluated_at, tuple(issues), bool(closed), tuple(dict.fromkeys(limitations)))
