"""fns / common / legal numbers."""
from stratbox.shared.errors import StratboxValueError
from decimal import Decimal
import re


REGION_RE = re.compile(r"[0-9]{2}\Z")


def check(condition, code):
    if not condition:
        raise StratboxValueError(code)


def integer(value, what):
    if isinstance(value, bool) or isinstance(value, Decimal) and not value.is_finite():
        raise StratboxValueError(what)
    if isinstance(value, (int, float, Decimal)):
        check(0 <= value <= 10**12 and value == int(value), what)
        return int(value)
    if (
        isinstance(value, str)
        and re.fullmatch(r"[0-9]{1,13}", value)
        and int(value) <= 10**12
    ):
        return int(value)
    raise StratboxValueError(what)


def code(value, n):
    try:
        result = str(integer(value, 'fns.source.code_invalid'))
    except ValueError:
        return None
    return result.zfill(n) if len(result) <= n else None
