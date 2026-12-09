"""Immutable declarations used by preflight and by one runtime activation."""
from __future__ import annotations

from collections.abc import Mapping
from dataclasses import dataclass, field, fields
from types import MappingProxyType
from typing import TYPE_CHECKING
from uuid import uuid4

from stratbox.actions.model.immutable import fingerprint
from stratbox.core.execution.contracts import ExecutionSettings
from stratbox.core.runtime.capabilities import CapabilityRequirement, ProviderBinding
from stratbox.shared.errors import StratboxValueError

if TYPE_CHECKING:
    from stratbox.core.runtime.profiles.contracts import PersistentLimits


TECHNICAL_ROLES = frozenset({'filestore', 'http', 'secrets', 'excel_styles'})
SERVICE_ROLES = frozenset({'source_state', 'notification_state', 'lifecycle', 'products'})


def describe_binding(role: str, value: object) -> str:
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
    provider_discovery: bool = True
    limits: PersistentLimits | None = field(default=None, kw_only=True)
    _explicit_tokens: Mapping[str, str] = field(init=False, repr=False)

    def __post_init__(self):
        settings = self.settings if self.settings is not None else ExecutionSettings()
        if not isinstance(settings, ExecutionSettings):
            raise StratboxValueError('execution.invalid_settings')
        if type(self.provider_discovery) is not bool:
            raise StratboxValueError('provider.configuration_invalid')
        try:
            roles = {} if self.providers is None else dict(self.providers)
            for role in roles:
                CapabilityRequirement(role)
        except (TypeError, ValueError):
            raise StratboxValueError('provider.configuration_invalid') from None
        object.__setattr__(self, 'settings', settings)
        object.__setattr__(self, 'providers', MappingProxyType(roles))
        object.__setattr__(self, '_explicit_tokens', MappingProxyType({
            role: uuid4().hex for role in roles
        }))

    def describe_role(self, role: str) -> str:
        if role in self.providers:
            return describe_binding(role, self.providers[role])
        if role in SERVICE_ROLES:
            return 'ready'
        if role in TECHNICAL_ROLES:
            return 'deferred' if self.provider_discovery else 'ready'
        return 'missing'

    def identity(self, kind: str) -> str:
        settings = {item.name: getattr(self.settings, item.name)
                    for item in fields(ExecutionSettings) if item.name != 'staging_directory'}
        return fingerprint(('stratbox.runtime-configuration/1', kind, self.provider_discovery,
                            settings, _limit_metadata(self.limits), self._explicit_tokens))
