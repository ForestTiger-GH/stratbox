"""Immutable provider admission rules shared by direct and managed execution."""
from __future__ import annotations

from collections.abc import Mapping
from dataclasses import dataclass, field, replace
from os import environ
from types import MappingProxyType
from typing import Literal

from stratbox.actions.model.immutable import fingerprint
from stratbox.core.runtime.capabilities import (
    BindingError, CapabilityRequirement, ProviderBinding, ProviderSelection, select_provider,
)
from stratbox.shared.errors import StratboxValueError


TECHNICAL_ROLES = frozenset({'filestore', 'http', 'secrets', 'excel_styles'})


@dataclass(frozen=True, slots=True, kw_only=True)
class ProviderPolicy:
    """Require particular capabilities only when a role is actually used.

    The default permits local implementations of omitted roles. A required
    role, pinned selection or additional guarantee excludes that fallback.
    Routed HTTP requires an explicit scoped binding with the routed guarantee.
    """

    discovery: bool = True
    http: Literal['auto', 'routed_only', 'disabled'] = 'auto'
    required_roles: frozenset[str] = frozenset()
    guarantees: Mapping[str, frozenset[str]] = field(default_factory=dict)
    selections: Mapping[str, ProviderSelection] = field(default_factory=dict, repr=False)
    digest: str = field(init=False, compare=False)

    def __post_init__(self):
        try:
            if (type(self.discovery) is not bool or self.http not in {'auto', 'routed_only', 'disabled'}
                    or isinstance(self.required_roles, (str, bytes))
                    or not isinstance(self.guarantees, Mapping) or not isinstance(self.selections, Mapping)):
                raise ValueError
            required = frozenset(self.required_roles)
            guarantees = {role: CapabilityRequirement(role, names).guarantees
                          for role, names in self.guarantees.items()}
            selections = dict(self.selections)
            if ((required | guarantees.keys() | selections.keys()) - TECHNICAL_ROLES
                    or any(not isinstance(item, ProviderSelection) for item in selections.values())):
                raise ValueError
        except (ValueError, TypeError):
            raise StratboxValueError('provider.configuration_invalid') from None
        object.__setattr__(self, 'required_roles', required)
        object.__setattr__(self, 'guarantees', MappingProxyType(guarantees))
        object.__setattr__(self, 'selections', MappingProxyType(selections))
        object.__setattr__(self, 'digest', fingerprint(('stratbox.provider-policy/1', self)))

    def restricted_by(self, parent: ProviderPolicy) -> ProviderPolicy:
        """Combine independent requirements without weakening either side."""
        if self == parent:
            return self
        modes = ('auto', 'routed_only', 'disabled')
        http = max(self.http, parent.http, key=modes.index)
        guarantees = dict(parent.guarantees)
        for role, names in self.guarantees.items():
            guarantees[role] = guarantees.get(role, frozenset()) | names
        selections = dict(parent.selections)
        for role, choice in self.selections.items():
            prior = selections.get(role)
            if prior is not None:
                if ((prior.provider_id and choice.provider_id and prior.provider_id != choice.provider_id)
                        or (prior.scope_id and choice.scope_id and prior.scope_id != choice.scope_id)):
                    raise StratboxValueError('provider.binding_conflict')
                choice = ProviderSelection(prior.provider_id or choice.provider_id, prior.scope_id or choice.scope_id)
            selections[role] = choice
        return ProviderPolicy(discovery=self.discovery and parent.discovery, http=http,
            required_roles=self.required_roles | parent.required_roles, guarantees=guarantees,
            selections=selections)

    def requirement(self, role: str) -> CapabilityRequirement:
        names = self.guarantees.get(role, frozenset())
        if role == 'http' and self.http == 'routed_only':
            names = names | {'routed'}
        return CapabilityRequirement(role, names)

    def allows_default(self, role: str) -> bool:
        return (role in TECHNICAL_ROLES and role not in self.required_roles
                and role not in self.selections and not self.requirement(role).guarantees
                and (role != 'http' or self.http == 'auto'))

    def admit(self, role: str, value: object) -> ProviderBinding | None:
        """Check a concrete offer without probing the adapter."""
        if value is None or (role == 'http' and self.http == 'disabled'):
            raise BindingError('provider.unavailable')
        requirement, choice = self.requirement(role), self.selections.get(role)
        if not isinstance(value, ProviderBinding):
            if choice is not None:
                raise BindingError('provider.capability_missing')
            if requirement.guarantees:
                raise BindingError('provider.guarantee_missing')
            return None
        selected = select_provider(requirement, (value,),
            provider_id=choice.provider_id if choice else None, scope_id=choice.scope_id if choice else None)
        if role == 'http' and 'routed' in selected.capability.guarantees and selected.scope_id is None:
            raise BindingError('provider.guarantee_missing')
        return selected


def normalize_policy(policy: ProviderPolicy | None, discovery: bool | None) -> ProviderPolicy:
    if discovery is not None and type(discovery) is not bool:
        raise StratboxValueError('provider.configuration_invalid')
    if policy is None:
        return ProviderPolicy(discovery=True if discovery is None else discovery)
    if not isinstance(policy, ProviderPolicy) or (discovery is not None and discovery != policy.discovery):
        raise StratboxValueError('provider.configuration_invalid')
    return policy


@dataclass(frozen=True, slots=True)
class HostPolicy:
    """Launcher restrictions, independent of installed provider factories.

    Capture this once per root session. Offline hosts permit local work and
    explicit local adapters while disabling HTTP and automatic discovery.
    """

    mode: Literal['auto', 'routed_only', 'offline'] = 'auto'
    digest: str = field(init=False, compare=False)

    def __post_init__(self):
        if type(self.mode) is not str or self.mode not in {'auto', 'routed_only', 'offline'}:
            raise StratboxValueError('provider.configuration_invalid')
        object.__setattr__(self, 'digest', fingerprint(('stratbox.host-policy/1', self.mode)))

    @classmethod
    def from_environment(cls) -> HostPolicy:
        return cls(environ.get('STRATBOX_HOST_POLICY', 'auto'))

    def apply(self, policy: ProviderPolicy | None = None) -> ProviderPolicy:
        """Return the most restrictive HTTP mode while preserving role requirements."""
        policy = normalize_policy(policy, None)
        if self.mode == 'offline':
            return replace(policy, http='disabled', discovery=False)
        if self.mode == 'routed_only' and policy.http == 'auto':
            return replace(policy, http='routed_only')
        return policy
