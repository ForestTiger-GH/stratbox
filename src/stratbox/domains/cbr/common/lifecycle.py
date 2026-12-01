"""Bank of Russia lifecycle scopes owned by the publisher domain."""
from datetime import date

from stratbox.domains.lifecycle import SourceProfile
from stratbox.shared.time.calendars import CalendarRule, CalendarSegment

FORMS_ARCHIVE = 'https://www.cbr.ru/banking_sector/otchetnost-kreditnykh-organizaciy/'
F102_CALENDAR = CalendarRule('cbr.reporting_forms.f102.calendar', 'cbr.reporting_forms.f102',
    segments=(
        CalendarSegment(date(2024, 1, 1), date(2025, 1, 1), 'quarter', evidence_ref=FORMS_ARCHIVE),
        CalendarSegment(date(2025, 1, 1), date(2026, 12, 1), 'month', evidence_ref=FORMS_ARCHIVE),
    ), status='partial_scope', evidence_ref=FORMS_ARCHIVE)

_GENERAL_LIMITS = (
    'Public issue absence requires independent closed membership and a current complete observation.',
    'No publication due window or authoritative revision ordering is declared for this source.',
    'Current reference contents do not prove historical subject or classification membership.',
)


def source_profile(record):
    key = record.id
    publication = getattr(record, 'publication', getattr(record, 'settings', None))
    semantics = getattr(record, 'semantics', None)
    measurement = getattr(semantics, 'period_model', 'publication_identity_only')
    references = ('geography', 'okved2') if '.corporate_lending.' in key else ()
    scope = 'Reviewed declared table variants; each measure retains published quantity, unit and perimeter.'
    limits = _GENERAL_LIMITS
    quantities, members, calendar = (), (), None
    if key.startswith('cbr.reporting_forms.f'):
        code = key.rsplit('f', 1)[-1]
        scope = 'Declared DBF geometry and published fields for form ' + code + '; per-bank membership is separately qualified.'
        members = ('form-0409' + code,)
        references = ('banks',)
        measurement = 'published_stock_at_reporting_date'
        quantities = ('stock',)
        if code == '102':
            measurement = 'standard_ytd_ending_before_reporting_date'
            quantities = ('flow',)
            calendar = F102_CALENDAR
            limits += (
                'Automatic YTD applies to standard reviewed first-day issues in 2024 through 2026; caller intervals must agree.',
                'Public archive cadence is qualified from January 2024 through November 2026; December availability remains unobserved.',
                'Quarterly 2024 and monthly 2025+ public archives do not establish monthly reporting by every bank.',
                'Account-symbol changes require separate comparability qualification; no monthly interpolation from quarterly YTD.',
            )
        elif code in {'134', '803'}:
            measurement = 'explicit_published_measurement_required'
            quantities = ('flow',) if code == '803' else ('stock',)
            limits += ('Published period, unit and scale are required; no unreviewed financial formula is claimed.',)
        elif code == '101':
            limits += ('The reviewed IITG projection is stock; turnover fields require separate measure-specific interval rules.',)
        elif code in {'135', '805'}:
            quantities = ('ratio',)
            limits += ('Ratio definitions and consolidated bank-group perimeters require exact compatible rule scope.',)
        elif code == '802':
            limits += ('Bank-group registration and consolidated scope remain distinct from individual credit institutions.',)
    elif key == 'cbr.reporting_forms.publications':
        measurement = 'archive_issue_and_asset_identity_only'
        scope = 'Observed reporting-form archives, including raw formats outside reviewed analytical models.'
        members = tuple('form-0409' + code for code in ('101', '102', '123', '134', '135', '802', '803', '805'))
        limits += ('The known asset families are alternatives across issues, not a closed mandatory set per issue.',)
    elif key == 'cbr.project_finance.escrow':
        measurement = 'published_as_of_with_per_measure_cumulative_unknown'
        scope = 'Reviewed escrow columns and published geographic rows; cumulative start remains unknown where unspecified.'
        quantities = ('stock', 'count', 'ratio')
        references = ('geography',)
        limits += ('Transferred escrow amounts retain unspecified cumulative start; no inferred monthly flow.',)
    elif '.service_network.' in key:
        measurement = 'qualified_official_date_or_capture'
        scope = 'Reviewed published office categories and rows for the observed capture.'
        quantities = ('count',)
        references = ('geography', 'banks')
    else:
        command = record.commands.get('command.table.extract')
        settings = getattr(command, 'settings', None)
        variants = getattr(settings, 'variants', ())
        quantities = tuple(sorted({item.quantity_kind for item in variants if item.quantity_kind}))
        members = tuple(item.variant_id for item in variants)
        if getattr(publication, 'issue_model', None) == 'rolling':
            limits += ('Workbook observation periods do not define a publication issue calendar.',)
    return SourceProfile(measurement, scope, limits, quantities, members, references, calendar)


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
