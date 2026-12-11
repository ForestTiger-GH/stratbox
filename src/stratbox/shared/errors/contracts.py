"""Immutable definitions of expected failures, independent of execution."""
from __future__ import annotations

from dataclasses import dataclass, field
from datetime import date, datetime
from enum import Enum
from functools import lru_cache
from hashlib import sha256
import json
import re
from types import MappingProxyType
from typing import Mapping


class ErrorCategory(str, Enum):
    NETWORK = "network"
    SOURCE = "source"
    ACCESS = "access"
    INPUT = "input"
    FORMAT = "format"
    SCHEMA = "schema"
    SEMANTIC = "semantic"
    VALIDATION = "validation"
    CALCULATION = "calculation"
    STORAGE = "storage"
    EXECUTION = "execution"
    CONFIGURATION = "configuration"
    OBSERVABILITY = "observability"
    INTERNAL = "internal"
    RESOURCE = "resource"
    CATALOG = "catalog"


class Severity(str, Enum):
    INFO = "info"
    WARNING = "warning"
    ERROR = "error"
    CRITICAL = "critical"


class RetryAdvice(str, Enum):
    NEVER = "never"
    AFTER_CORRECTION = "after_correction"
    AFTER_DELAY = "after_delay"
    AFTER_ACCESS_CHECK = "after_access_check"
    AFTER_AUTHENTICATION = "after_authentication"
    AFTER_RESOURCE_REVIEW = "after_resource_review"
    AFTER_SOURCE_REVIEW = "after_source_review"
    DOMAIN_INTERPRETATION_REQUIRED = "domain_interpretation_required"
    CONDITIONAL = "conditional"
    RECONCILE_FIRST = "reconcile_first"
    INSPECT_DEFECT = "inspect_defect"


class DisclosurePolicy(str, Enum):
    PUBLIC = "public"
    RESTRICTED = "restricted"


_CODE = re.compile(r"[a-z][a-z0-9_]*(?:\.[a-z0-9_]+)+", re.ASCII)
_FIELD = re.compile(r"[a-z][a-z0-9_]{0,63}", re.ASCII)


@dataclass(frozen=True, slots=True, order=True)
class ErrorRef:
    __semantic_type_id__ = "error.ref"
    code: str

    def __post_init__(self):
        if not isinstance(self.code, str) or len(self.code) > 192 or not _CODE.fullmatch(self.code):
            raise ValueError("An error reference requires a stable qualified identifier")


@dataclass(frozen=True, slots=True)
class ContextField:
    """A bounded scalar or scalar sequence; arbitrary object trees are excluded."""
    __semantic_type_id__ = "error.context_field"
    kind: str = "reference"
    required: bool = False
    nullable: bool = False
    max_length: int = 192
    max_items: int = 16
    allowed_values: tuple = ()
    minimum: int | float | None = None
    maximum: int | float | None = None
    disclosure: DisclosurePolicy = DisclosurePolicy.PUBLIC

    def __post_init__(self):
        if self.kind not in {"bool", "int", "number", "text", "reference", "enum", "date", "references", "integers"}:
            raise ValueError("Unknown diagnostic context kind")
        if type(self.max_length) is not int or not 1 <= self.max_length <= 2048:
            raise ValueError("Invalid diagnostic text bound")
        if type(self.max_items) is not int or not 1 <= self.max_items <= 64:
            raise ValueError("Invalid diagnostic sequence bound")
        if type(self.required) is not bool or type(self.nullable) is not bool:
            raise TypeError("Diagnostic context presence flags must be booleans")
        if len(self.allowed_values)>64 or any(type(value) not in (str,int,bool) or
                isinstance(value,str) and len(value)>self.max_length for value in self.allowed_values):
            raise ValueError("Diagnostic enumerations require bounded scalars")
        from math import isfinite
        if any(value is not None and (type(value) not in (int,float) or not isfinite(value))
               for value in (self.minimum,self.maximum)):
            raise ValueError("Diagnostic numeric bounds must be finite")
        if any(value is not None for value in (self.minimum,self.maximum)) and self.kind not in {'int','number'}:
            raise ValueError("Numeric bounds require a numeric context field")
        if self.minimum is not None and self.maximum is not None and self.minimum>self.maximum:
            raise ValueError("Diagnostic numeric bounds are reversed")
        object.__setattr__(self, "allowed_values", tuple(self.allowed_values))
        object.__setattr__(self, "disclosure", DisclosurePolicy(self.disclosure))

    def validate(self, value):
        if value is None:
            if self.nullable: return None
            raise ValueError("Null diagnostic context is not admitted")
        if self.kind in {"references", "integers"}:
            if not isinstance(value, (tuple, list)) or len(value) > self.max_items:
                raise ValueError("Diagnostic sequence exceeds its contract")
            scalar = ContextField("reference" if self.kind == "references" else "int", max_length=self.max_length)
            return tuple(scalar.validate(item) for item in value)
        if self.kind == "bool": valid = type(value) is bool
        elif self.kind == "int": valid = type(value) is int and value.bit_length()<=256
        elif self.kind == "number":
            from math import isfinite
            valid = type(value) in (int, float) and (value.bit_length()<=256 if type(value) is int else isfinite(value))
        elif self.kind == "date":
            valid = isinstance(value, date) and not isinstance(value, datetime)
            if valid:
                value = value.isoformat()
            elif isinstance(value, str):
                try:
                    valid = date.fromisoformat(value).isoformat() == value
                except ValueError:
                    valid = False
        elif self.kind == "enum" and self.allowed_values:
            valid = any(type(value) is type(candidate) and value==candidate for candidate in self.allowed_values)
        else:
            valid = isinstance(value, str) and len(value) <= self.max_length and all(ord(c) >= 32 and ord(c) != 127 for c in value)
            if valid and self.kind == "reference":
                # References are opaque names, never locators, credentials or paths.
                valid = bool(re.fullmatch(r"[A-Za-z0-9_][A-Za-z0-9_.:@+ -]*", value, re.ASCII))
        if not valid: raise ValueError("Diagnostic context has an invalid scalar")
        if self.allowed_values and not any(type(value) is type(candidate) and value==candidate for candidate in self.allowed_values):
            raise ValueError("Diagnostic context is outside its enumeration")
        if self.minimum is not None and value < self.minimum or self.maximum is not None and value > self.maximum:
            raise ValueError("Diagnostic context exceeds its numeric bound")
        return value


@dataclass(frozen=True, slots=True)
class ErrorDefinition:
    __semantic_type_id__ = "error.definition"
    code: str
    category: ErrorCategory
    title: str
    description: str
    owner: str
    context_schema: Mapping[str, ContextField] = field(default_factory=dict)
    default_severity: Severity = Severity.ERROR
    default_retry: RetryAdvice = RetryAdvice.AFTER_CORRECTION
    disclosure: DisclosurePolicy = DisclosurePolicy.PUBLIC

    def __post_init__(self):
        ErrorRef(self.code)
        if any(not isinstance(value, str) or not value or len(value) > limit for value,limit in
               ((self.title, 160), (self.description, 2048), (self.owner, 192))):
            raise ValueError("An error definition requires bounded descriptive metadata")
        if len(self.context_schema) > 32 or any(not _FIELD.fullmatch(key) or not isinstance(value,ContextField)
                for key,value in self.context_schema.items()):
            raise ValueError("Invalid diagnostic context schema")
        object.__setattr__(self, "category", ErrorCategory(self.category))
        object.__setattr__(self, "default_severity", Severity(self.default_severity))
        object.__setattr__(self, "default_retry", RetryAdvice(self.default_retry))
        object.__setattr__(self, "disclosure", DisclosurePolicy(self.disclosure))
        object.__setattr__(self, "context_schema", MappingProxyType(dict(sorted(self.context_schema.items()))))

    @property
    def ref(self): return ErrorRef(self.code)

    def validate_context(self, context):
        if not isinstance(context, Mapping) or len(context) > 32 or set(context) - self.context_schema.keys():
            raise ValueError("Undeclared diagnostic context")
        result = {}
        for name, specification in self.context_schema.items():
            if name not in context:
                if specification.required: raise ValueError("Required diagnostic context is absent")
                continue
            value = specification.validate(context[name])
            if specification.disclosure == DisclosurePolicy.PUBLIC: result[name] = value
        if len(json.dumps(result, ensure_ascii=True).encode()) > 8192:
            raise ValueError("Diagnostic context exceeds its byte bound")
        return MappingProxyType(result)


@lru_cache(maxsize=4096)
def _cached_error_ref(code):
    return ErrorRef(code)


def _shared_error_ref(code):
    reference = _cached_error_ref(code)
    # Frozen records are shared by content. A deliberate low-level mutation
    # must still invalidate its old contract, without poisoning future ones.
    if type(reference.code) is not str or reference.code != code:
        _cached_error_ref.cache_clear()
        reference = _cached_error_ref(code)
    return reference


PORTABLE_VALUE_ERROR_CODES = (
    'codec.cyclic_value',
    'codec.invalid_limits',
    'codec.invalid_semantic_type',
    'codec.invalid_type_schema',
    'codec.ndarray_dtype_not_admitted',
    'codec.structure_limit',
    'dataframe.dtype_unsupported',
    'dataframe.scalar_unsupported',
    'dataframe.timezone_unsupported',
    'identity.cyclic_value',
    'identity.decimal_nan',
    'identity.opaque_value',
    'identity.structure_limit',
)


def error_refs(values):
    references = []
    for value in values:
        if type(value) is ErrorRef and type(value.code) is str:
            value = _shared_error_ref(value.code)
        elif not isinstance(value, ErrorRef):
            value = _shared_error_ref(value) if type(value) is str else ErrorRef(value)
        # Foreign subclasses retain their full structural identity and fields.
        references.append(value)
    return tuple(sorted(set(references)))


@dataclass(frozen=True, slots=True)
class DiagnosticContract:
    __semantic_type_id__ = "error.contract"
    direct_errors: tuple[ErrorRef, ...] = ()
    transitive_errors: tuple[ErrorRef, ...] = ()
    system_errors: tuple[ErrorRef, ...] = ()
    dynamic_actions: tuple[str, ...] = ()

    def __post_init__(self):
        for name in ("direct_errors", "transitive_errors", "system_errors"):
            object.__setattr__(self, name, error_refs(getattr(self, name)))
        object.__setattr__(self, "dynamic_actions", tuple(sorted(set(self.dynamic_actions))))

    @property
    def fingerprint(self):
        """Exact content identity without expanding each reference into a tree.

        The identity is recomputed from the stored sequences, including their
        partition and order. No cached digest can hide a changed reference.
        Foreign subclasses or mutable values use structural canonicalization
        instead; they must never bypass metadata ownership through this token.
        """
        names = ("direct_errors", "transitive_errors", "system_errors", "dynamic_actions")
        if (type(self) is not DiagnosticContract
                or tuple(DiagnosticContract.__dataclass_fields__) != names
                or tuple(ErrorRef.__dataclass_fields__) != ("code",)):
            return None
        digest = sha256(b"stratbox.diagnostic-contract.sha256/1\0")
        for name in names:
            values = getattr(self, name)
            if type(values) is not tuple:
                return None
            digest.update(name.encode("ascii") + b"\0")
            digest.update(len(values).to_bytes(8, "big"))
            for value in values:
                if name != "dynamic_actions":
                    if type(value) is not ErrorRef:
                        return None
                    value = value.code
                if type(value) is not str:
                    return None
                try:
                    payload = value.encode("utf-8")
                except UnicodeEncodeError:
                    return None
                digest.update(len(payload).to_bytes(8, "big"))
                digest.update(payload)
        return digest.hexdigest()

    @property
    def allowed_codes(self):
        return frozenset(ref.code for ref in (*self.direct_errors,*self.transitive_errors,*self.system_errors))

    def admits(self, code):
        return code in self.allowed_codes or code in {"internal.error", "diagnostic.contract_violation"}
