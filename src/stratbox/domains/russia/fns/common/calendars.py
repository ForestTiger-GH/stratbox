"""Calendar inversion never asserts publication or changes a native date."""
from datetime import date, timedelta

from stratbox.domains.russia.fns.common.indicators import LEGAL, SME
from stratbox.shared.errors import StratboxValueError


def day(value):
    if type(value) is date:
        return value
    if isinstance(value, str):
        try:
            return date.fromisoformat(value)
        except ValueError:
            pass
    raise StratboxValueError('statistics.invalid_span')


def aligned(series, issue):
    actual = day(issue)
    if series == LEGAL and actual.day == 1:
        return actual
    if series == SME and actual.day == 10 and actual >= date(2016, 9, 10):
        return (actual + timedelta(days=28)).replace(day=1)
    return None


def candidate(series, boundary):
    target = day(boundary)
    if target.day != 1:
        raise StratboxValueError('statistics.invalid_span')
    if series == LEGAL and target >= date(2012, 1, 1):
        return target
    if series == SME and target >= date(2016, 10, 1):
        return (target - timedelta(days=1)).replace(day=10)
    return None
