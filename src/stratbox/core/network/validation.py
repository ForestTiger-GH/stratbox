"""Non-I/O route descriptions and single-representation HTTP validation."""

from dataclasses import dataclass
from datetime import timezone
from email.utils import format_datetime, parsedate_to_datetime
from hashlib import sha256
from inspect import getattr_static
import re
from types import BuiltinFunctionType, FunctionType, MethodType

from stratbox import __version__
from stratbox.core.network.contracts import HttpRequest, public_https_parts
from stratbox.shared.identity import canonical_manifest_bytes


CONDITIONS = frozenset({'if-none-match', 'if-modified-since'})


def implemented_method(adapter, name):
    """Inspect an actual method without executing properties or adapter hooks."""
    member = getattr_static(adapter, name, None)
    return type(member) in (FunctionType, MethodType, BuiltinFunctionType)


def valid_condition(name, value):
    """Accept one ASCII entity tag or a canonical IMF-fixdate."""
    if not isinstance(value, str) or len(value) > 8192:
        return False
    if name == 'if-none-match':
        return re.fullmatch(r'(?:W/)?"[\x21\x23-\x7e]*"', value) is not None
    if name != 'if-modified-since' or len(value) != 29:
        return False
    try:
        instant = parsedate_to_datetime(value)
        return instant.tzinfo == timezone.utc and format_datetime(instant, usegmt=True) == value
    except (ValueError, TypeError, OverflowError):
        return False


def default_headers():
    return {'accept-encoding': 'identity', 'user-agent': f'Stratbox/{__version__}'}


def _digest(value):
    return sha256(canonical_manifest_bytes(value)).hexdigest()


def target_identity(url):
    return sha256(url.encode()).hexdigest()


@dataclass(frozen=True, slots=True)
class HttpRouteBinding:
    """A provider's pre-exchange commitment. No credentials or raw targets are persisted."""

    kind: str
    policy_identity: str
    conditional_get: bool
    logical_target_sha256: str
    target_sha256: str
    route_id: str | None
    host: str
    effective_headers_identity: str
    header_names: frozenset[str]

    def __post_init__(self):
        if (self.kind not in {'direct', 'routed', 'unknown'} or type(self.conditional_get) is not bool
                or self.kind == 'unknown' and self.conditional_get
                or (self.kind == 'routed') != bool(self.route_id)
                or self.kind == 'direct' and self.logical_target_sha256 != self.target_sha256
                or any(not re.fullmatch(r'[0-9a-f]{64}', value) for value in (
                    self.policy_identity, self.logical_target_sha256, self.target_sha256,
                    self.effective_headers_identity))):
            raise ValueError('Invalid HTTP route description')
        object.__setattr__(self, 'header_names', frozenset(self.header_names))

    @classmethod
    def for_wire(cls, logical, wire, *, kind, policy_identity, conditional_get, route_id=None):
        host = public_https_parts(wire.url).hostname
        effective = {**default_headers(), 'host': host, **wire.headers}
        for name in CONDITIONS:
            effective.pop(name, None)
        return cls(kind, policy_identity, conditional_get and logical.method == 'GET',
                   target_identity(logical.url), target_identity(wire.url), route_id,
                   host, _digest(effective), frozenset(effective))

    @classmethod
    def direct(cls, request, *, policy='direct', conditional_get=True):
        """Declare a direct path using the standard transport headers."""
        if not request.permits(request.url):
            raise ValueError('Request is outside the configured endpoints')
        return cls.for_wire(request, request, kind='direct',
                            policy_identity=_digest(['direct', policy, conditional_get]),
                            conditional_get=conditional_get)

    @classmethod
    def unknown(cls, request):
        return cls.for_wire(request, request, kind='unknown',
                            policy_identity=_digest(['unknown']), conditional_get=False)

    def matches(self, response):
        if self.kind == 'unknown':
            return True
        if (response.route_id != self.route_id
                or public_https_parts(response.effective_locator_safe).hostname != self.host):
            return False
        if self.kind == 'routed' and response.logical_target_sha256 != self.logical_target_sha256:
            return False
        if response.redirected:
            # A permitted direct redirect may deliver a new body. It cannot
            # validate the original target after headers were stripped.
            return self.kind == 'direct' and response.status_code != 304 and response.target_sha256 is not None
        return response.target_sha256 == self.target_sha256


def describe_http_route(adapter, request: HttpRequest) -> HttpRouteBinding:
    """Ask the selected adapter about this request, without probing the network."""
    if not request.permits(request.url):
        raise ValueError('Request is outside the configured endpoints')
    if not implemented_method(adapter, 'describe_route'):
        return HttpRouteBinding.unknown(request)
    route = adapter.describe_route(request)
    if (type(route) is not HttpRouteBinding
            or route.logical_target_sha256 != target_identity(request.url)
            or route.kind == 'direct' and route.host != public_https_parts(request.url).hostname):
        raise ValueError('HTTP route is outside the selected request')
    return route
