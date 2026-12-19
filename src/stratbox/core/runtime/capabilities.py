"""Metadata and explicit selection for capabilities of trusted adapters."""

from __future__ import annotations
from stratbox.shared.errors import StratboxValueError

from dataclasses import dataclass, field
import re
from typing import TYPE_CHECKING, Callable, Iterable, Literal, Protocol
from stratbox.shared.errors.failures import ExecutionFailure

if TYPE_CHECKING:
    from stratbox.core.runtime.file_access import FileOffer
    from stratbox.core.runtime.http_access import HttpOffer

Readiness = Literal["not_configured", "unavailable", "degraded", "ready"]
_IDENTIFIER = re.compile(r"[A-Za-z0-9][A-Za-z0-9_.:-]{0,127}", re.ASCII)


def _identifier(value: str) -> None:
    if not isinstance(value, str) or not _IDENTIFIER.fullmatch(value):
        raise ValueError("Expected a bounded capability identifier")


@dataclass(frozen=True, slots=True)
class CapabilityRequirement:
    role: str
    guarantees: frozenset[str] = frozenset()

    def __post_init__(self):
        _identifier(self.role)
        if isinstance(self.guarantees, (str, bytes)):
            raise ValueError("Expected a collection of capability identifiers")
        object.__setattr__(self, 'guarantees', frozenset(self.guarantees))
        for name in self.guarantees:
            _identifier(name)


@dataclass(frozen=True, slots=True)
class ProviderSelection:
    """An explicit adapter/scope choice, independent of a physical locator.

    A selection never falls back to a different binding or to local defaults.
    Leaving one coordinate absent is allowed only when the remaining choice is
    unambiguous. An empty selection is rejected: omit it to request the default.
    """

    provider_id: str | None = None
    scope_id: str | None = None

    def __post_init__(self) -> None:
        if self.provider_id is None and self.scope_id is None:
            raise StratboxValueError("provider.selection_required")
        for value in (self.provider_id, self.scope_id):
            if value is not None:
                _identifier(value)


@dataclass(frozen=True, slots=True)
class ProviderBinding:
    """Selection and observed readiness supplied by the application."""

    provider_id: str
    capability: CapabilityRequirement
    readiness: Readiness
    provider: object = field(repr=False)
    scope_id: str | None = None

    def __post_init__(self):
        _identifier(self.provider_id)
        if not isinstance(self.capability, CapabilityRequirement):
            raise ValueError("Expected a capability declaration")
        if self.scope_id is not None:
            _identifier(self.scope_id)
        if self.readiness not in {"not_configured", "unavailable", "degraded", "ready"}:
            raise ValueError("Invalid provider readiness")
        if self.provider is None and self.readiness in {"ready", "degraded"}:
            raise ValueError("Ready capability requires a provider")


@dataclass(frozen=True, slots=True)
class ProviderReference:
    """Public occurrence metadata for an adapter selected within one runtime."""

    role: str
    instance_identity: str
    provider_id: str | None = None
    scope_identity: str | None = None
    guarantees: frozenset[str] = frozenset()


@dataclass(frozen=True, slots=True)
class SelectedProvider:
    adapter: object = field(repr=False)
    binding: ProviderBinding | None
    reference: ProviderReference
    ownership: str
    file_offer: FileOffer | None = None
    http_offer: HttpOffer | None = None
    read_offer: frozenset[str] | None = None
    route: Literal["direct", "routed"] | None = None
    scope_digest: str | None = None

    @property
    def readiness(self) -> Readiness:
        return self.binding.readiness if self.binding is not None else 'ready'


    @property
    def operations(self):
        offer = self.file_offer or self.http_offer
        return offer.operations if offer is not None else self.read_offer

    def require_read_operations(self, command, parameters):
        offer = self.operations
        if offer is not None:
            for requirement in command.access_requirements:
                if (requirement.role == self.reference.role and requirement.selected(command.settings, parameters)
                        and requirement.operation not in offer):
                    code = missing_operation_code(requirement)
                    raise ExecutionFailure(code, context={'subject': f'{requirement.role}.{requirement.operation}',
                        'phase': 'selection'} if code == 'provider.capability_missing' else None)


def missing_operation_code(requirement):
    if requirement.role == 'http' and requirement.operation == 'fetch_streamed':
        return 'http.streaming_provider_required'
    return 'provider.capability_missing'


class ProviderSelectionPort(Protocol):
    activation_id: str

    def resolve(self, role: str) -> SelectedProvider: ...
    def peek(self, role: str) -> SelectedProvider | None: ...
    def work_references(self, roles: Iterable[str]) -> tuple[tuple[str, str], ...]: ...


class BindingError(StratboxValueError):
    """A typed provider selection failure."""


def available_provider(value):
    """Resolve an already selected optional handle without probing its state."""
    if isinstance(value, ProviderBinding):
        return value.provider if value.readiness in {'ready', 'degraded'} else None
    return value


def select_provider(
    requirement: CapabilityRequirement,
    bindings: Iterable[ProviderBinding],
    *,
    provider_id: str | None = None,
    scope_id: str | None = None,
) -> ProviderBinding:
    candidates = tuple(
        item for item in bindings
        if item.capability.role == requirement.role
        and (provider_id is None or item.provider_id == provider_id)
        and (scope_id is None or item.scope_id == scope_id)
    )
    if not candidates:
        raise BindingError("provider.capability_missing")
    if len(candidates) != 1:
        raise BindingError("provider.binding_conflict")
    binding = candidates[0]
    if binding.readiness not in {"ready", "degraded"}:
        raise BindingError('provider.not_configured' if binding.readiness=='not_configured' else 'provider.unavailable')
    if not requirement.guarantees <= binding.capability.guarantees:
        raise BindingError("provider.guarantee_missing")
    return binding


def probe_provider(binding: ProviderBinding, probe: Callable[[object], Readiness]) -> ProviderBinding:
    """Explicitly inspect readiness using the application-supplied probe."""
    from dataclasses import replace

    if binding.provider is None:
        return binding
    try:
        readiness = probe(binding.provider)
    except Exception:
        readiness = "unavailable"
    return replace(binding, readiness=readiness)
