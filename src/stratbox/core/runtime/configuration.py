"""Immutable declarations used by preflight and by one runtime activation."""
from __future__ import annotations

from collections.abc import Mapping
from contextlib import contextmanager
from contextvars import ContextVar
from dataclasses import dataclass, field, fields, replace
from types import MappingProxyType
from typing import TYPE_CHECKING
from uuid import uuid4

from stratbox.actions.model.immutable import fingerprint
from stratbox.core.execution.contracts import ExecutionSettings
from stratbox.core.runtime.bundle import BorrowedRole, LazyProvider
from stratbox.core.runtime.capabilities import BindingError, CapabilityRequirement, ProviderBinding
from stratbox.core.runtime.policy import TECHNICAL_ROLES, HostPolicy, ProviderPolicy, normalize_policy
from stratbox.shared.errors import StratboxValueError

if TYPE_CHECKING:
    from stratbox.core.runtime.profiles.contracts import PersistentLimits


_PARENT_POLICY = ContextVar('stratbox_parent_policy', default=None)
SERVICE_ROLES = frozenset({'source_state', 'notification_state', 'lifecycle', 'products'})


def describe_binding(role: str, value: object, policy: ProviderPolicy | None = None) -> str:
    if isinstance(value, (LazyProvider, BorrowedRole)):
        if role == 'http' and policy is not None and policy.http == 'disabled':
            return 'unavailable'
        if isinstance(value, BorrowedRole):
            return value.owner.describe_role(role) if value.role == role else 'capability_missing'
        return 'deferred'
    if policy is not None:
        try:
            policy.admit(role, value)
        except BindingError as error:
            return error.code.removeprefix('provider.')
    if value is None:
        return 'unavailable'
    if isinstance(value, ProviderBinding):
        return value.readiness if value.capability.role == role else 'capability_missing'
    return 'ready'


def _limit_metadata(limits):
    """Record numerical policy settings without serializing runtime objects."""
    if limits is None:
        return None
    result = {}
    for item in fields(limits):
        value = getattr(limits, item.name)
        if isinstance(value, Mapping):
            value = {key: member for key, member in value.items()
                     if type(member) in (bool, int, float) or member is None}
        if isinstance(value, Mapping) or type(value) in (bool, int, float) or value is None:
            result[item.name] = value
    return result


@dataclass(frozen=True, slots=True)
class RuntimeConfiguration:
    settings: ExecutionSettings | None = None
    providers: Mapping[str, object] | None = field(default=None, repr=False)
    provider_discovery: bool | None = None
    provider_policy: ProviderPolicy | None = field(default=None, kw_only=True)
    local_only: bool = field(default=False, kw_only=True)
    host_policy: HostPolicy = field(init=False)
    limits: PersistentLimits | None = field(default=None, kw_only=True)
    _explicit_tokens: Mapping[str, str] = field(init=False, repr=False)

    def __post_init__(self):
        settings = self.settings if self.settings is not None else ExecutionSettings()
        if not isinstance(settings, ExecutionSettings):
            raise StratboxValueError('execution.invalid_settings')
        if type(self.local_only) is not bool:
            raise StratboxValueError('provider.configuration_invalid')
        policy = normalize_policy(self.provider_policy, self.provider_discovery)
        inherited = _PARENT_POLICY.get()
        if inherited is None:
            host = HostPolicy.from_environment()
            policy = host.apply(policy)
        else:
            host, parent = inherited
            policy = policy.restricted_by(parent)
        if self.local_only and policy.http != 'disabled':
            policy = replace(policy, http='disabled')
        object.__setattr__(self, 'host_policy', host)
        object.__setattr__(self, 'provider_policy', policy)
        object.__setattr__(self, 'provider_discovery', policy.discovery)
        try:
            roles = {} if self.providers is None else dict(self.providers)
            for role in roles:
                CapabilityRequirement(role)
        except (TypeError, ValueError):
            raise StratboxValueError('provider.configuration_invalid') from None
        if policy.http == 'disabled' and 'http' in roles:
            # Even passive consumers must not inspect a disabled adapter.
            roles['http'] = None
        object.__setattr__(self, 'settings', settings)
        object.__setattr__(self, 'providers', MappingProxyType(roles))
        object.__setattr__(self, '_explicit_tokens', MappingProxyType({
            role: uuid4().hex for role in roles
        }))

    @contextmanager
    def _child_configuration(self):
        """Pass frozen restrictions through a child constructor only."""
        token = _PARENT_POLICY.set((self.host_policy, self.provider_policy))
        try:
            yield
        finally:
            _PARENT_POLICY.reset(token)

    def describe_role(self, role: str) -> str:
        if role == 'http' and self.provider_policy.http == 'disabled':
            return 'unavailable'
        if role in self.providers:
            return describe_binding(role, self.providers[role], self.provider_policy)
        if role in SERVICE_ROLES:
            return 'ready'
        if role in TECHNICAL_ROLES:
            if self.provider_discovery:
                return 'deferred'
            return 'ready' if self.provider_policy.allows_default(role) else 'missing'
        return 'missing'

    def identity(self, kind: str) -> str:
        settings = {item.name: getattr(self.settings, item.name)
                    for item in fields(ExecutionSettings) if item.name != 'staging_directory'}
        return fingerprint(('stratbox.runtime-configuration/2', kind, self.host_policy.digest,
                            self.provider_policy.digest,
                            settings, _limit_metadata(self.limits), self._explicit_tokens))
