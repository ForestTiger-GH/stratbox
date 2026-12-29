"""fns / common / dates."""
from stratbox.shared.errors import StratboxValueError
from datetime import date, datetime


def parse_day(value):
    if type(value) is date:
        return value
    if isinstance(value, str):
        try:
            return date.fromisoformat(value)
        except ValueError:
            try:
                return datetime.strptime(value[:10], "%d.%m.%Y").date()
            except ValueError:
                pass
    raise StratboxValueError("fns.publication.date_required")
