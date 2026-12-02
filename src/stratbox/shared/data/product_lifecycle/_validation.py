"""Bounded canonical validation shared by product value contracts."""
from __future__ import annotations

from datetime import datetime, timezone

from stratbox.shared.data.codecs.identity import fingerprint
from stratbox.shared.errors import StratboxValueError


class Identity:
    __slots__ = ()

    @property
    def identity(self):
        return fingerprint(self)


def text(value, code, maximum=4096):
    if type(value) is not str or not value or len(value) > maximum or '\x00' in value:
        raise StratboxValueError(code)
    return value


def texts(values, code, maximum=1000):
    if not isinstance(values, tuple) or len(values) > maximum:
        raise StratboxValueError(code)
    for value in values:
        text(value, code)
    if len(set(values)) != len(values):
        raise StratboxValueError(code)
    return values


def values(items, cls, code, maximum=10000, *, distinct=False):
    if (not isinstance(items, tuple) or len(items) > maximum
            or any(not isinstance(item, cls) for item in items)):
        raise StratboxValueError(code)
    if distinct and len({fingerprint(item) for item in items}) != len(items):
        raise StratboxValueError(code)
    return items


def axes(value, code):
    if (not isinstance(value, tuple) or len(value) > 64
            or any(not isinstance(pair, tuple) or len(pair) != 2 for pair in value)):
        raise StratboxValueError(code)
    for key, part in value:
        text(key, code, 128)
        text(part, code)
    if len({key for key, _ in value}) != len(value):
        raise StratboxValueError(code)
    return tuple(sorted(value))


def utc(value, code):
    if not isinstance(value, datetime) or value.tzinfo is None or value.utcoffset() is None:
        raise StratboxValueError(code)
    return value.astimezone(timezone.utc)


def limit(value, code, maximum=100000):
    if type(value) is not int or not 1 <= value <= maximum:
        raise StratboxValueError(code)
    return value


def boolean(value, code):
    if type(value) is not bool:
        raise StratboxValueError(code)
    return value
