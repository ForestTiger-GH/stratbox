"""Typed failures carry admitted values and never capture exception locals."""
from __future__ import annotations

from types import MappingProxyType
from datetime import date, datetime

from stratbox.shared.errors.contracts import ErrorRef


class StratboxError(Exception):
    def __init__(self, ref: ErrorRef | str, *, context=None, outcome="failed", diagnostic=None, cause_refs=()):
        self.ref = ref if isinstance(ref, ErrorRef) else ErrorRef(ref)
        self.code, self.outcome = self.ref.code, outcome
        if outcome not in {"failed", "unknown", "cancelled", "partial"}:
            raise ValueError("Invalid failure outcome")
        supplied = dict(context or {})
        if len(supplied) > 32 or any(not isinstance(key,str) or len(key)>64 for key in supplied):
            raise ValueError("Diagnostic context exceeds its field bound")
        # Only immutable bounded scalars survive until the owning catalog checks
        # their precise field schema at the execution boundary.
        def scalar(value):
            if value is None or type(value) is bool: return value
            if type(value) is int and value.bit_length()<=256: return value
            if type(value) is float:
                from math import isfinite
                if isfinite(value): return value
            if isinstance(value,str) and len(value) <= 2048: return value
            if isinstance(value,date) and not isinstance(value,datetime): return value
            if isinstance(value,(list,tuple)) and len(value) <= 64:
                if any(isinstance(item,(list,tuple)) for item in value):
                    raise ValueError("Nested diagnostic sequences are not admitted")
                return tuple(scalar(item) for item in value)
            raise ValueError("Diagnostic context requires bounded scalar values")
        self.context = MappingProxyType({key:scalar(value) for key,value in supplied.items()})
        self.diagnostic = diagnostic
        self.cause_refs = tuple(cause_refs)
        super().__init__(self.code)


class StratboxValueError(StratboxError, ValueError):
    """A typed violation of a value contract."""


class StratboxTypeError(StratboxError, TypeError):
    """A typed violation of a type contract."""


class StratboxKeyError(StratboxError, KeyError):
    """A typed failure to resolve a declared identity."""


class StratboxRuntimeError(StratboxError, RuntimeError):
    """A typed failure of an executing subsystem."""
