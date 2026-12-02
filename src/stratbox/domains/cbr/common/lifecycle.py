"""Bank of Russia lifecycle scopes owned by the publisher domain."""
from datetime import date

from stratbox.shared.time.calendars import CalendarRule, CalendarSegment

FORMS_ARCHIVE = 'https://www.cbr.ru/banking_sector/otchetnost-kreditnykh-organizaciy/'
F102_CALENDAR = CalendarRule('cbr.reporting_forms.f102.calendar', 'cbr.reporting_forms.f102',
    segments=(
        CalendarSegment(date(2024, 1, 1), date(2025, 1, 1), 'quarter', evidence_ref=FORMS_ARCHIVE),
        CalendarSegment(date(2025, 1, 1), date(2026, 12, 1), 'month', evidence_ref=FORMS_ARCHIVE),
    ), status='partial_scope', evidence_ref=FORMS_ARCHIVE)

def consume_calendar_selection(query, publication, context):
    """Verify a requested calendar membership against the selected declaration."""
    from stratbox.shared.data.selection import issue_query
    from stratbox.shared.time.calendars import enumerate_expectations
    from stratbox.shared.data.processing.basis import BasisKey, BasisUse
    from stratbox.shared.data.qualifications import ScopeRef
    from stratbox.shared.errors import StratboxValueError
    calendar = publication.calendar_rule
    query = issue_query(query)
    if calendar is None or query.expectation is None or query.mode not in {'calendar', 'latest_expected'}:
        return
    if (query.date_from is None or query.date_to is None or query.evaluated_at is None
            or query.date_axis not in {'issue_id', 'reporting_date'}):
        raise StratboxValueError('cbr.publication_query_invalid')
    expected = enumerate_expectations(calendar, query.date_from, query.date_to,
        evaluated_at=query.evaluated_at, max_items=query.max_items)
    membership = expected.membership(due_only=query.mode == 'latest_expected')
    if membership != query.expectation:
        raise StratboxValueError('cbr.publication_query_invalid')
    consume = getattr(context, 'use', None)
    if consume is not None:
        scope = ScopeRef('source', publication.series_id)
        consume(BasisUse('calendar', BasisKey('calendar', calendar.id), calendar.identity,
            'expected_issue_membership', scope))
        consume(BasisUse('selection', BasisKey('selection', publication.series_id), membership.identity,
            'expected_membership', scope))
