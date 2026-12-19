"""Materials acquisition semantic contracts."""
from __future__ import annotations
from stratbox.shared.errors import StratboxTypeError, StratboxValueError

from collections.abc import Mapping
from dataclasses import dataclass, field, fields, is_dataclass, replace
from datetime import date, datetime, time, timedelta, timezone
from stratbox.shared.data.codecs.identity import fingerprint
from stratbox.shared.data.codecs.immutable import immutable
from stratbox.shared.data.materials.carriers import ImmutableMaterialRef
from stratbox.shared.identity import ByteIdentity
from stratbox.shared.data.state_evidence import AcceptedUseRef


_CONTROL_HEADERS = frozenset({"if-match", "if-none-match", "if-modified-since", "if-unmodified-since", "if-range", "cache-control", "pragma"})

@dataclass(frozen=True)
class RequestSpec:
    __semantic_type_id__ = 'data.request_spec'
    url: str
    method: str = "GET"
    headers: Mapping[str, str] = field(default_factory=dict)
    body: bytes | None = None
    form: Mapping[str, str] | None = None
    max_bytes: int = 16 * 1024 * 1024
    timeout: float = 60
    source_id: str | None = None
    observation_id: str | None = None
    freshness: str = "observation"
    read_only: bool = True
    metadata: Mapping[str, object] = field(default_factory=dict)

    def __post_init__(self):
        from math import isfinite
        if (self.method not in {"GET", "POST", "HEAD"} or type(self.max_bytes) is not int or self.max_bytes <= 0
                or type(self.timeout) not in (int, float) or not isfinite(self.timeout) or self.timeout <= 0):
            raise StratboxValueError("request.invalid")
        if self.body is not None and self.form is not None:
            raise StratboxValueError("request.ambiguous_body")
        object.__setattr__(self, "headers", immutable(self.headers))
        object.__setattr__(self, "form", immutable(self.form) if self.form is not None else None)
        object.__setattr__(self, "metadata", immutable(self.metadata))


@dataclass(frozen=True)
class FetchEvidence:
    __semantic_type_id__ = 'data.fetch_evidence'
    request_identity: str
    observed_at: datetime
    status_code: int
    material_identity: ByteIdentity | None
    headers: Mapping[str, str] = field(default_factory=dict)
    observation_id: str = ""
    effective_locator: str | None = None
    observed_origin_assurance: str = "provider_reported"
    transport_assurance: str | None = None
    route_id: str | None = None
    actual_target_identity: str | None = None
    logical_target_identity: str | None = None
    validation_kind: str = "body"
    representation_identity: str | None = None
    retained_effect_id: str | None = None

    def __post_init__(self):
        object.__setattr__(self, "headers", immutable(self.headers))


@dataclass(frozen=True, kw_only=True)
class BoundFetchEvidence(FetchEvidence):
    """Observation qualified against a selected route and a publisher coordinate.

    The base record keeps its original portable schema. Such observations still
    prove the original read, but cannot authorize a future conditional request.
    """
    __semantic_type_id__ = 'data.bound_fetch_evidence'
    route_kind: str
    route_policy_identity: str
    effective_headers_identity: str
    resource_identity: str
    scope_identity: str | None = None

    def __post_init__(self):
        super().__post_init__()
        if (self.route_kind not in {'direct', 'routed'}
                or bool(self.route_id) != (self.route_kind == 'routed')
                or not all((self.route_policy_identity, self.effective_headers_identity,
                            self.resource_identity, self.actual_target_identity, self.logical_target_identity))):
            raise StratboxValueError('http.retained_basis_required')


def resource_identity(request):
    """Bind the logical publication independently of file naming and observation time."""
    return fingerprint((request.source_id, tuple(request.metadata.get(name) for name in (
        'publisher_id', 'role', 'issue_id', 'asset_id', 'format'))))


@dataclass(frozen=True)
class ReadEvidence:
    __semantic_type_id__ = 'data.read_evidence'
    location: str
    material_identity: ByteIdentity
    observed_at: datetime
    provider_scope: str
    assurance: str = "observed_copy"


def request_identity(request):
    """Identity of an observed HTTP request, independent of logical source use."""
    return fingerprint((request.method, request.url, request.headers, request.body, request.form,
        request.max_bytes, request.timeout, request.read_only, request.metadata.get("access_scope")))


@dataclass(frozen=True)
class RetainedRepresentation:
    __semantic_type_id__ = 'data.retained_representation'
    reference: object
    representation_identity: str
    validators: Mapping[str, str]
    observed_at: datetime
    vary: tuple[str, ...] = ()
    request_identity: str = ""
    assurance: str = "provider_validated"
    evidence: object | None = None
    evidence_use: AcceptedUseRef | None = None

    def __post_init__(self):
        from stratbox.shared.data.materials.carriers import ImmutableMaterialRef
        if not isinstance(self.reference, ImmutableMaterialRef):
            raise StratboxTypeError("http.retained_reference_required")
        if not self.representation_identity or self.observed_at.tzinfo is None:
            raise StratboxValueError("http.retained_basis_required")
        if self.evidence_use is not None and not isinstance(self.evidence_use, AcceptedUseRef):
            raise StratboxValueError('evidence.accepted_use_invalid')
        allowed = {"etag", "last-modified"}
        validators = {str(k).lower(): str(v) for k, v in self.validators.items()}
        if set(validators) - allowed:
            raise StratboxValueError("http.validator_field_not_admitted")
        object.__setattr__(self, "validators", immutable(validators))
        object.__setattr__(self, "vary", tuple(str(x).lower() for x in self.vary))


def representation_identity(request, *, vary=()):
    """Bind a retained representation without conditional/attempt controls."""
    names = tuple(sorted({str(name).strip().lower() for name in vary}))
    if "*" in names:
        raise StratboxValueError("http.vary_not_reusable")
    headers = {str(k).lower(): str(v) for k, v in request.headers.items()
               if str(k).lower() not in _CONTROL_HEADERS}
    # Conservatively retain every supplied representation field, as well as
    # absent Vary fields. The resulting digest contains no exposed credential.
    return fingerprint((request.method, request.url, request.body, request.form,
                        request.read_only, request.metadata.get("access_scope"),
                        headers, tuple((name, headers.get(name)) for name in names)))
