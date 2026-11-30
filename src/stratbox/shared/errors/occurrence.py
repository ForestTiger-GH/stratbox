"""Bounded diagnostic occurrences and independent, count-preserving retention."""
from __future__ import annotations

from collections.abc import Mapping, Sequence
from collections import OrderedDict
from dataclasses import dataclass, field
import json
from types import MappingProxyType
from uuid import uuid4

from stratbox.shared.errors.contracts import ErrorRef, RetryAdvice, Severity


@dataclass(frozen=True, slots=True)
class DiagnosticLocation:
    __semantic_type_id__ = "error.location"
    action_id: str | None = None
    run_id: str | None = None
    scope_id: str | None = None
    task_id: str | None = None
    attempt_id: str | None = None
    physical_work_id: str | None = None
    stage: str = "execution"
    intent_id: str | None = None

    def __post_init__(self):
        for name in self.__dataclass_fields__:
            value = getattr(self,name)
            if value is not None and (not isinstance(value,str) or len(value)>256
                    or any(ord(c)<32 or ord(c)==127 for c in value)):
                raise ValueError("Invalid diagnostic location")


@dataclass(frozen=True, slots=True)
class SafeCauseSnapshot:
    """An exception class and logical origin, without message, frames or locals."""
    __semantic_type_id__ = "error.safe_cause"
    exception_type: str
    origin: str | None = None

    def __post_init__(self):
        import re
        if not re.fullmatch(r"[A-Za-z_][A-Za-z0-9_.]{0,127}",self.exception_type):
            raise ValueError("Invalid exception type snapshot")
        if self.origin is not None and not re.fullmatch(r"[A-Za-z_][A-Za-z0-9_.:]{0,191}",self.origin):
            raise ValueError("Invalid exception origin snapshot")


def _bounded_context(context):
    if not isinstance(context,Mapping) or len(context)>32:
        raise ValueError("Invalid diagnostic context")
    result = {}
    def scalar(value):
        from math import isfinite
        return value is None or type(value) is bool or type(value) is int and value.bit_length()<=256 or type(value) is float and isfinite(value) or isinstance(value,str) and len(value)<=2048
    for key,value in context.items():
        if not isinstance(key,str) or len(key)>64: raise ValueError("Invalid diagnostic context key")
        if scalar(value):
            result[key] = value
        elif isinstance(value,(tuple,list)) and len(value)<=64 and all(scalar(item) for item in value):
            result[key] = tuple(value)
        else: raise ValueError("Diagnostic context cannot retain object graphs")
    if len(json.dumps(result,ensure_ascii=True,allow_nan=False).encode())>8192:
        raise ValueError("Diagnostic context exceeds its byte bound")
    return MappingProxyType(result)


@dataclass(frozen=True, slots=True)
class Diagnostic:
    __semantic_type_id__ = "error.diagnostic"
    code: str
    location: DiagnosticLocation = field(default_factory=DiagnosticLocation)
    severity: Severity = Severity.ERROR
    context: Mapping[str,object] = field(default_factory=dict)
    cause_refs: tuple[str,...] = ()
    evidence_ref: str | None = None
    retry_advice: RetryAdvice = RetryAdvice.AFTER_CORRECTION
    safe_message: str = ""
    diagnostic_id: str = field(default_factory=lambda:uuid4().hex)
    safe_cause: SafeCauseSnapshot | None = None
    omitted_context_fields: int = 0

    def __post_init__(self):
        ErrorRef(self.code)
        if not isinstance(self.location,DiagnosticLocation): raise TypeError("A diagnostic requires a typed location")
        if not isinstance(self.diagnostic_id,str) or not 1<=len(self.diagnostic_id)<=128:
            raise ValueError("Invalid diagnostic occurrence identity")
        causes = tuple(dict.fromkeys(self.cause_refs))
        if len(causes)>32 or any(not isinstance(ref,str) or not 1<=len(ref)<=128 for ref in causes):
            raise ValueError("Invalid diagnostic cause references")
        if self.diagnostic_id in causes: raise ValueError("A diagnostic cannot cause itself")
        if not isinstance(self.safe_message,str) or len(self.safe_message)>2048:
            raise ValueError("Invalid safe diagnostic message")
        if self.evidence_ref is not None and (not isinstance(self.evidence_ref,str) or len(self.evidence_ref)>192):
            raise ValueError("Invalid diagnostic evidence reference")
        if type(self.omitted_context_fields) is not int or self.omitted_context_fields<0:
            raise ValueError("Invalid omitted diagnostic field count")
        if self.safe_cause is not None and not isinstance(self.safe_cause,SafeCauseSnapshot):
            raise TypeError("A diagnostic requires a typed safe cause snapshot")
        object.__setattr__(self,"severity",Severity(self.severity))
        object.__setattr__(self,"retry_advice",RetryAdvice(self.retry_advice))
        object.__setattr__(self,"context",_bounded_context(self.context))
        object.__setattr__(self,"cause_refs",causes)


class DiagnosticBuffer(Sequence):
    """Keep occurrences by identity with explicit count and byte truncation.

    A reserved emergency tail remains available after ordinary capacity is used.
    This is local run state, not a second journal or a transport queue.
    """
    def __init__(self, *, capacity=1024, max_bytes=1024*1024, emergency_capacity=16,
                 max_emergency_bytes=64*1024, factory=None):
        if any(type(value) is not int or value<1 for value in (capacity,max_bytes,emergency_capacity,max_emergency_bytes)):
            raise ValueError("Invalid diagnostic retention bounds")
        self.capacity,self.max_bytes,self.emergency_capacity = capacity,max_bytes,emergency_capacity
        self.max_emergency_bytes = max_emergency_bytes
        self._values,self._emergency,self._ids = [],[],set()
        self._by_id = {}
        self._recent_omissions = OrderedDict()
        self._bytes,self.omitted_count,self._factory = 0,0,factory
        self._emergency_bytes = 0

    def __len__(self): return len(self._values)+len(self._emergency)
    def __getitem__(self,index): return (*self._values,*self._emergency)[index]
    def __iter__(self): return iter((*self._values,*self._emergency))

    def contains_id(self, diagnostic_id):
        return diagnostic_id in self._ids

    def get(self, diagnostic_id):
        return self._by_id.get(diagnostic_id)

    def seen_id(self, diagnostic_id):
        """Deduplicate retained IDs and a bounded window of discarded offers."""
        return diagnostic_id in self._ids or diagnostic_id in self._recent_omissions

    def append(self, occurrence, *, emergency=False):
        if not isinstance(occurrence,Diagnostic):
            if self._factory is None: raise TypeError("Diagnostic buffers require typed occurrences")
            occurrence = self._factory(occurrence)
        if self.seen_id(occurrence.diagnostic_id): return occurrence
        from stratbox.shared.errors.projection import diagnostic_view
        size = len(json.dumps(diagnostic_view(occurrence),ensure_ascii=True).encode())
        destination = self._emergency if emergency else self._values
        limit = self.emergency_capacity if emergency else self.capacity
        byte_limit = self.max_emergency_bytes if emergency else self.max_bytes
        retained_bytes = self._emergency_bytes if emergency else self._bytes
        if len(destination)>=limit or retained_bytes+size>byte_limit:
            self.omitted_count += 1
            self._recent_omissions[occurrence.diagnostic_id] = None
            if len(self._recent_omissions) > self.capacity + self.emergency_capacity:
                self._recent_omissions.popitem(last=False)
            return occurrence
        destination.append(occurrence)
        self._ids.add(occurrence.diagnostic_id)
        self._by_id[occurrence.diagnostic_id] = occurrence
        if emergency: self._emergency_bytes += size
        else: self._bytes += size
        return occurrence

    def extend(self, occurrences):
        for occurrence in occurrences: self.append(occurrence)

    @property
    def byte_size(self): return self._bytes+self._emergency_bytes
