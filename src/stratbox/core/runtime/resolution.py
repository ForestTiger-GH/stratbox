"""Independent demand-driven technical roles with shared ownership and rollback."""
from __future__ import annotations

from contextlib import ExitStack, contextmanager
from copy import deepcopy
from dataclasses import dataclass, replace
from inspect import getattr_static
from pathlib import Path
from threading import Condition, RLock, get_ident
from types import MappingProxyType
from uuid import uuid4

from stratbox.actions.model.access import LIFECYCLE_ACCESS_OPERATIONS, PRODUCT_ACCESS_OPERATIONS
from stratbox.actions.model.immutable import fingerprint
from stratbox.core.runtime.bundle import ABSENT as _ABSENT, BorrowedRole, LazyProvider, Providers
from stratbox.core.runtime.capabilities import (
    BindingError, CapabilityRequirement, ProviderBinding, ProviderReference, SelectedProvider,
)
from stratbox.core.runtime.configuration import TECHNICAL_ROLES, RuntimeConfiguration, describe_binding
from stratbox.core.runtime.discovery import RuntimeProviderError
from stratbox.core.runtime.file_access import FileOffer
from stratbox.core.runtime.http_access import HttpOffer, implemented_method
from stratbox.core.runtime.providers import local_provider
from stratbox.shared.errors.context import reference_context
from stratbox.shared.errors.failures import ExecutionFailure


@dataclass(slots=True)
class _Attempt:
    owner: int | None
    value: object = None
    failure: tuple[str, str] | None = None


@dataclass(frozen=True, slots=True)
class _ExcelStyles:
    _snapshot: object

    def registry(self):
        from stratbox.core.rendering.excel.registry import ExcelStylesRegistry

        return ExcelStylesRegistry(deepcopy(dict(self._snapshot.presets)), self._snapshot.default_preset_name)


def _excel_styles(value):
    from stratbox.core.rendering.excel.models import StyleSpec
    from stratbox.core.rendering.excel.registry import ExcelStylesRegistry

    if not isinstance(value, ExcelStylesRegistry):
        getter = getattr(value, 'registry', None)
        value = getter() if callable(getter) else value() if callable(value) else value
    if (not isinstance(value, ExcelStylesRegistry)
            or any(not isinstance(style, StyleSpec) for style in value.presets.values())):
        raise TypeError('Expected an Excel style registry')
    return _ExcelStyles(ExcelStylesRegistry(deepcopy(dict(value.presets)), value.default_preset_name))


_BUNDLE = object()
_KNOWN_FAILURES = frozenset({
    'execution.service_closed', 'provider.binding_conflict', 'provider.configuration_invalid',
    'provider.capability_missing', 'provider.guarantee_missing', 'provider.not_configured',
    'provider.unavailable', 'provider.missing', 'http.streaming_provider_required',
})


def _failure(code, role, phase):
    context = reference_context(subject=role)
    if code.startswith('provider.'):
        context['phase'] = phase
    return ExecutionFailure(code, context=context)


def _adapter(value):
    return value.provider if isinstance(value, ProviderBinding) else value


@dataclass(frozen=True, slots=True)
class ProviderStatus:
    """Passive, shareable metadata without locators, raw handles or credentials."""

    role: str
    readiness: str
    operations: frozenset[str] | None = None
    route: str | None = None
    scope_digest: str | None = None
    ownership: str | None = None


class ProviderScope:
    """Publish at most one selection per role and release its owned resources."""

    def __init__(self, configuration: RuntimeConfiguration, *, resources=None):
        self.configuration = configuration
        self.activation_id = uuid4().hex
        self._users = {}
        self._directory = Path.cwd()
        self._condition = Condition(RLock())
        self._values = dict(configuration.providers)
        self._selected = {}
        self._registered = set()
        self._attempts = {}
        self._waiting = {}
        self._resources = resources if resources is not None else ExitStack()
        self._owned = {}
        self._cleanup_failures = []
        self._closing = self._closed = False
        self._closing_thread = None
        for role, value in self._values.items():
            if (role != 'excel_styles' and not isinstance(value, (LazyProvider, BorrowedRole))
                    and configuration.describe_role(role) in {'ready', 'degraded'}):
                try:
                    self._selected[role] = self._selection(role, value, _adapter(value), 'borrowed')
                except ExecutionFailure as error:
                    self._attempts[role] = _Attempt(None, failure=(error.code, 'selection'))

    @staticmethod
    def _discover():
        from stratbox.core.runtime.discovery import discover_provider_factory

        return discover_provider_factory()

    def __enter__(self):
        with self._condition:
            self._check_open()
        return self

    def __exit__(self, *exc):
        self.close()

    @contextmanager
    def lease(self):
        """Keep handles alive for accepted work, including a child activation."""
        owner = get_ident()
        with self._condition:
            self._check_open()
            self._users[owner] = self._users.get(owner, 0) + 1
        try:
            yield self
        finally:
            with self._condition:
                self._users[owner] -= 1
                if not self._users[owner]:
                    del self._users[owner]
                self._condition.notify_all()
                finish = self._claim_deferred_close()
            if finish:
                self._finish_close()

    def borrow(self, role: str, transform=None) -> BorrowedRole:
        """Declare a lazy loan. The child owns neither the source nor the wrapper."""
        with self._condition:
            self._check_open(role)
            if role not in TECHNICAL_ROLES or (transform is not None and not callable(transform)):
                raise _failure('provider.configuration_invalid', role, 'selection')
        return BorrowedRole(role, self, transform)

    def describe(self, role: str) -> ProviderStatus:
        """Read passive state, without enumerating factories or probing adapters."""
        CapabilityRequirement(role)
        with self._condition:
            selected = self._selected.get(role)
            if selected is None:
                return ProviderStatus(role, self.describe_role(role))
            return ProviderStatus(role, selected.readiness, selected.operations, selected.route,
                                  selected.scope_digest, selected.ownership)

    @property
    def providers(self):
        with self._condition:
            return MappingProxyType(dict(self._values))

    def configured_value(self, role, default=None):
        """Read a registered value with its metadata and no lazy activation."""
        with self._condition:
            return self._values.get(role, default)

    def _check_open(self, role=None):
        if self._closing:
            raise _failure('execution.service_closed', role, 'selection')

    def _token(self, role, *, value=_ABSENT):
        if role in self._selected:
            return self._selected[role].reference.instance_identity
        if value is _ABSENT:
            value = self._values.get(role, _ABSENT)
        # Selection may change passive readiness, especially for borrowed roles.
        # An occurrence token stays constant for the entire declaration.
        state = 'disabled' if value is None else 'default' if value is _ABSENT else 'declared'
        return fingerprint((self.activation_id, role, state))

    def _selection(self, role, value, adapter, ownership, *, identity=None, builtin=False):
        token = self._token(role) if identity is None else identity
        offers = {}
        if role == 'filestore':
            offers['file_offer'] = FileOffer.snapshot(adapter)
        elif role == 'http':
            offers['http_offer'] = HttpOffer.snapshot(adapter)
        elif role in {'transfer', 'universe', 'record_store'}:
            operations = ('prepare',) if role == 'transfer' else ('describe', 'slice', 'commit', 'reconcile')
            offers['read_offer'] = frozenset(name for name in operations if implemented_method(adapter, name))
        elif role in {'dataset_reader', 'dataset_writer'}:
            operations = {name for name in ('query', 'storage_scope') if implemented_method(adapter, name)}
            if isinstance(getattr_static(adapter, 'scope_id', None), str):
                operations.add('storage_scope')
            offers['read_offer'] = frozenset(operations)
        elif role in {'lifecycle', 'products'}:
            operations = LIFECYCLE_ACCESS_OPERATIONS if role == 'lifecycle' else PRODUCT_ACCESS_OPERATIONS
            offers['read_offer'] = frozenset(name for name in operations if implemented_method(adapter, name))
        try:
            binding = self.configuration.provider_policy.admit(role, value)
        except BindingError as error:
            raise _failure(error.code, role, 'selection') from None
        reference = ProviderReference(role, token)
        if binding is not None:
            scope = fingerprint(binding.scope_id) if binding.scope_id is not None else None
            reference = ProviderReference(role, token, binding.provider_id, scope, binding.capability.guarantees)
        if role == 'http':
            routed = 'routed' in reference.guarantees
            offer = offers['http_offer']
            if routed and ((offer.buffered != 'exchange' and not offer.streamed)
                           or not implemented_method(adapter, 'describe_route')):
                raise _failure('provider.capability_missing', role, 'selection')
            if routed and offer.buffered != 'exchange':
                offers['http_offer'] = replace(offer, buffered=None)
            offers['route'] = 'routed' if routed else 'direct'
        if reference.scope_identity is not None or (builtin and role == 'http'):
            offers['scope_digest'] = fingerprint(('stratbox.provider-scope/1', role, offers.get('route'),
                'builtin' if builtin else 'declared', reference.provider_id, reference.scope_identity,
                reference.guarantees))
        return SelectedProvider(adapter, binding, reference, ownership, **offers)

    def register(self, role, adapter, *, owned=False):
        """Register a service or profile role during composition."""
        CapabilityRequirement(role)
        raw = _adapter(adapter)
        close = getattr(raw, 'close', None) if owned else None
        with self._condition:
            self._check_open(role)
            current = self._values.get(role, _ABSENT)
            if current is adapter:
                return
            if current is not _ABSENT or role in self._attempts:
                raise _failure('provider.binding_conflict', role, 'selection')
            self._registered.add(role)
            own = owned and not self._borrowed(raw) or id(raw) in self._owned
            if own and callable(close) and id(raw) not in self._owned:
                self._owned[id(raw)] = raw
                self._resources.callback(self._cleanup, close, role)
            self._values[role] = adapter
            if (role != 'excel_styles' and not isinstance(adapter, (LazyProvider, BorrowedRole)) and
                    describe_binding(role, adapter, self.configuration.provider_policy) in {'ready', 'degraded'}):
                self._selected[role] = self._selection(role, adapter, raw,
                    'owned' if own else 'borrowed', identity=uuid4().hex)

    def unregister(self, role):
        """Remove a failed attachment's registration without transferring ownership."""
        with self._condition:
            if role not in self._registered:
                return
            self._registered.remove(role)
            self._values.pop(role, None)
            self._selected.pop(role, None)
            self._attempts.pop(role, None)

    def peek(self, role):
        with self._condition:
            return self._selected.get(role)

    def provider_read_operations(self, role):
        selected = self.peek(role)
        return selected.operations if selected is not None else None

    def describe_role(self, role):
        with self._condition:
            if self._closing:
                return 'unavailable'
            attempt = self._attempts.get(role)
            if attempt is not None and attempt.failure is not None:
                return attempt.failure[0].removeprefix('provider.')
            if role in self._values:
                return describe_binding(role, self._values[role], self.configuration.provider_policy)
            return self.configuration.describe_role(role)

    def work_references(self, roles):
        with self._condition:
            return tuple((role, self._token(role)) for role in sorted(set(roles)))

    def resolve(self, role):
        return self._initialize(role, role)

    def _declared(self, role):
        value = self._values.get(role, _ABSENT)
        if value is None or (role == 'http' and self.configuration.provider_policy.http == 'disabled'):
            raise _failure('provider.unavailable', role, 'selection')
        if value is _ABSENT and role not in TECHNICAL_ROLES:
            raise _failure('provider.missing', role, 'selection')
        return value

    def _borrow(self, role, loan, resources):
        if loan.role != role or loan.owner is self:
            raise _failure('provider.capability_missing', role, 'selection')
        owner = resources.enter_context(loan.owner.lease())
        source = owner.resolve(role)
        # A child may impose a tighter policy. Authorize the underlying offer
        # before exposing the adapter to a wrapper or inspecting the wrapper.
        try:
            self.configuration.provider_policy.admit(role, source.binding or source.adapter)
        except BindingError as error:
            raise _failure(error.code, role, 'selection') from None
        adapter = loan.transform(source) if loan.transform is not None else source.adapter
        if adapter is None:
            raise _failure('provider.unavailable', role, 'selection')
        binding = replace(source.binding, provider=adapter) if source.binding is not None else adapter
        selected = self._selection(role, binding, adapter, 'borrowed')
        offer = source.http_offer
        if role == 'http' and loan.transform is not None:
            wrapped = selected.http_offer
            offer = HttpOffer(wrapped.buffered if offer.buffered == 'exchange' else None,
                              wrapped.streamed and offer.streamed,
                              wrapped.stable_dispatch and offer.stable_dispatch)
        return replace(selected, http_offer=offer, route=source.route, scope_digest=source.scope_digest)

    def _create_role(self, role, value, resources):
        if isinstance(value, BorrowedRole):
            return self._borrow(role, value, resources)
        builtin = False
        ownership = 'borrowed'
        bundle = None
        if value is _ABSENT:
            if self.configuration.provider_discovery:
                bundle = self._initialize(_BUNDLE, role)
            value = getattr(bundle, role, _ABSENT)
            if value is _ABSENT:
                if not self.configuration.provider_policy.allows_default(role):
                    raise _failure('provider.missing', role, 'selection')
                value = local_provider(role, capacities=self.configuration.settings.capacities,
                                       base_directory=self._directory)
                self._defer_adapter_cleanup(value, resources, role)
                builtin = True
            ownership = 'owned'
        if isinstance(value, LazyProvider):
            value = value.factory()
            ownership = 'owned'
            if bundle is None or bundle.close is None:
                self._defer_adapter_cleanup(_adapter(value), resources, role)
        if value is _ABSENT or isinstance(value, (LazyProvider, BorrowedRole)):
            raise _failure('provider.configuration_invalid', role, 'initialization')
        try:
            self.configuration.provider_policy.admit(role, value)
        except BindingError as error:
            raise _failure(error.code, role, 'selection') from None
        adapter = _adapter(value)
        if role == 'excel_styles':
            adapter = _excel_styles(adapter)
            if isinstance(value, ProviderBinding):
                value = replace(value, provider=adapter)
        selected = self._selection(role, value, adapter, ownership, builtin=builtin)
        if ownership == 'owned' and (
                (role == 'filestore' and not selected.file_offer.methods)
                or (role == 'http' and not selected.http_offer.operations)
                or (role == 'secrets' and not implemented_method(adapter, 'get_secret'))):
            raise _failure('provider.capability_missing', role, 'selection')
        return selected

    def _create_bundle(self, resources):
        descriptor = self._discover()
        if descriptor is None:
            return None
        try:
            bundle = descriptor.load()()
            central = getattr(bundle, 'close', None)
            if callable(central):
                resources.callback(self._cleanup, central, None)
            elif isinstance(bundle, Providers):
                for role in sorted(TECHNICAL_ROLES):
                    adapter = _adapter(getattr(bundle, role))
                    if adapter is not _ABSENT and adapter is not None and not isinstance(adapter, LazyProvider):
                        self._defer_adapter_cleanup(adapter, resources, role)
            if not isinstance(bundle, Providers) or (central is not None and not callable(central)):
                raise TypeError('Invalid provider bundle')
            return bundle
        except Exception:
            # Factory-owned construction ends when a complete bundle is returned.
            raise RuntimeProviderError('provider.configuration_invalid', phase='initialization') from None

    def _borrowed(self, adapter):
        return any(_adapter(value) is adapter for role, value in self._values.items()
                   if role not in self._selected or self._selected[role].ownership == 'borrowed')

    def _defer_adapter_cleanup(self, adapter, resources, role):
        close = getattr(adapter, 'close', None)
        with self._condition:
            if callable(close) and not self._borrowed(adapter) and id(adapter) not in self._owned:
                self._owned[id(adapter)] = adapter
                resources.callback(self._cleanup, close, role)

    def _initialize(self, key, role):
        owner = get_ident()
        with self._condition:
            self._check_open(role)
            if key is not _BUNDLE and role in self._selected:
                return self._selected[role]
            attempt = self._attempts.get(key)
            if attempt is not None:
                return self._await_attempt(attempt, role, owner)
            value = self._declared(role) if key is not _BUNDLE else _ABSENT
            attempt = self._attempts[key] = _Attempt(owner)

        provisional = ExitStack()
        failure, fatal = None, None
        try:
            result = (self._create_bundle(provisional) if key is _BUNDLE
                      else self._create_role(role, value, provisional))
        except BaseException as error:
            if isinstance(error, (RuntimeProviderError, ExecutionFailure)) and error.code in _KNOWN_FAILURES:
                phase = error.phase if isinstance(error, RuntimeProviderError) else error.context.get('phase')
                failure = error.code, phase if phase in {'selection', 'discovery'} else 'initialization'
            else:
                failure = 'provider.configuration_invalid', 'initialization'
            if not isinstance(error, Exception):
                fatal = error
        with self._condition:
            if failure is None and not self._closing:
                if key is not _BUNDLE:
                    self._selected[role] = result
                    self._values[role] = result.binding if result.binding is not None else result.adapter
                self._resources.callback(provisional.pop_all().close)
                attempt.value, attempt.owner = result, None
                self._condition.notify_all()
                return result
            failure = failure or ('execution.service_closed', 'initialization')

        try:
            provisional.close()
        finally:
            with self._condition:
                attempt.failure, attempt.owner = failure, None
                self._condition.notify_all()
                finish_close = self._claim_deferred_close()
            if finish_close:
                self._finish_close()
        if fatal is not None:
            raise fatal
        raise _failure(failure[0], role, failure[1])

    def _await_attempt(self, attempt, role, owner):
        while attempt.owner is not None and not self._closing:
            waiting_on = attempt.owner
            while waiting_on is not None:
                if owner == waiting_on:
                    raise _failure('provider.configuration_invalid', role, 'initialization')
                next_attempt = self._waiting.get(waiting_on)
                waiting_on = next_attempt.owner if next_attempt is not None else None
            self._waiting[owner] = attempt
            try:
                self._condition.wait()
            finally:
                del self._waiting[owner]
        self._check_open(role)
        if attempt.failure is not None:
            raise _failure(attempt.failure[0], role, attempt.failure[1])
        return attempt.value

    def _pending(self):
        return {attempt.owner for attempt in self._attempts.values() if attempt.owner is not None}

    def _claim_deferred_close(self):
        if (self._closing and not self._closed and self._closing_thread is None
                and not self._users and not self._pending()):
            self._closing_thread = get_ident()
            return True
        return False

    def _cleanup(self, action, role):
        try:
            action()
        except BaseException:
            failure = _failure('execution.cleanup_failed', role, 'cleanup')
            with self._condition:
                if len(self._cleanup_failures) < 16:
                    self._cleanup_failures.append(failure)

    def close(self):
        """Seal the environment, settle provisional work and close owned resources once."""
        owner = get_ident()
        with self._condition:
            self._closing = True
            self._condition.notify_all()
            if owner == self._closing_thread or owner in self._pending() or owner in self._users:
                return ()
            while not self._closed and self._closing_thread is not None:
                self._condition.wait()
            if self._closed:
                return tuple(self._cleanup_failures)
            self._closing_thread = owner
            while self._pending() or self._users:
                self._condition.wait()
        return self._finish_close()

    def _finish_close(self):
        try:
            self._cleanup(self._resources.close, None)
        finally:
            with self._condition:
                self._attempts.clear()
                self._selected.clear()
                self._owned.clear()
                self._values.clear()
                self._closed = True
                self._closing_thread = None
                self._condition.notify_all()
        return tuple(self._cleanup_failures)
