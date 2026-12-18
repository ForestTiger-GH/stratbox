"""One source-specific calendar for reporting-form downloads and analysis."""
from datetime import date, datetime, timedelta, timezone


def form_now():
    return datetime.now(timezone.utc)


def window_complete(days, basis, end, last, *, open_end, witnessed, observed):
    """The reviewed basis must cover the entire requested window."""
    if not open_end:
        return basis.closed
    return basis.closed and witnessed and end == last and observed <= set(days)


def form_calendar(box, code, first, last, evaluated_at, *, open_end=False, observed_days=()):
    source = f'cbr.reporting_forms.f{code}'
    end = last
    if open_end:
        qualified = box.sources.calendar(source).segments[-1].date_until - timedelta(days=1)
        observed = max((date.fromisoformat(day) for day in observed_days), default=date.min)
        end = max(first, min(last, max(qualified, observed)))
    basis = box.sources.expectations(source, date_from=first, date_to=end, evaluated_at=evaluated_at)
    return tuple(issue.issue_key for issue in basis.issues), basis, end
