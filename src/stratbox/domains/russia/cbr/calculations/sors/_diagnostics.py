"""Bounded source coordinates for expected SORS failures.

Tables, exception messages and arbitrary object representations never enter a
diagnostic. The owning ErrorDefinition controls the admitted field schema.
"""
from itertools import islice
from heapq import nsmallest
from math import isfinite

from stratbox.shared.errors.context import reference_context, safe_reference


def diagnostic_context(*, references=None, numbers=None, sequences=None):
    result = reference_context(**(references or {}))
    for name, value in (numbers or {}).items():
        if type(value) is int and value.bit_length() <= 256 or type(value) is float and isfinite(value):
            result[name] = value
    for name, values in (sequences or {}).items():
        if isinstance(values, (tuple, list, set, frozenset)):
            if isinstance(values, (set, frozenset)):
                values = nsmallest(16, (item for value in values
                    if (item := safe_reference(value)) is not None))
            result[name] = tuple(item for value in islice(values, 16)
                if (item := safe_reference(value)) is not None)
    return result
