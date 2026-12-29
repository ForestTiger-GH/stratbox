"""Map qualified CBR APK outputs to the regional product's calendar and territory axis."""
from stratbox.domains.russia.cbr.calculations.industry.records import DEBT, ISSUANCE
from stratbox.domains.russia.cbr.methods.records.industry import from_publication, observation_points, regional_points
from stratbox.shared.time.reporting_dates import reporting_date


INDUSTRY = frozenset((DEBT, ISSUANCE))


def _points(source, sink, records, issue):
    retained = getattr(source, 'table', None)
    if retained is not None:
        yield from regional_points(source.target, issue, retained)
    elif records is not None:
        yield from observation_points(source.target, issue, records)
    else:
        for table in from_publication(source.target, issue, source.name, source.data(), sink.checkpoint):
            yield from regional_points(source.target, issue, table)


def extract_industry(source, sink, records=None):
    """The mart consumes APK. It neither parses a publication nor owns its coefficients."""
    day = source.day
    if day is None:
        raise ValueError('An industry publication requires its reporting date.')
    month = reporting_date(day, 'next_month_start')
    flow = source.target == ISSUANCE
    start = sink.months[0]
    if month > sink.months[-1] or month < (start.replace(month=1, day=1) if flow else start):
        return
    for role, code, label, value, coordinate, finding in _points(source, sink, records, day.isoformat()):
        row_id = sink.row(label, code=code, as_of=day)
        if row_id:
            sink.emit('credit.' + role, row_id, month, value, coordinate=coordinate, source_date=day,
                      method='industry_apk' if value is not None else 'apk_missing_operand',
                      status='calculated' if value is not None else 'unavailable', raw=finding)
