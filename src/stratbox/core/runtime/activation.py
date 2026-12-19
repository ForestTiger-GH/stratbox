"""One execution environment and the resources selected during its lifetime."""
from __future__ import annotations

from contextlib import ExitStack
from copy import deepcopy
from dataclasses import dataclass
from inspect import getattr_static
from pathlib import Path
from threading import Condition, RLock, get_ident
from types import MappingProxyType
from uuid import uuid4

from stratbox.actions.model.access import LIFECYCLE_ACCESS_OPERATIONS, PRODUCT_ACCESS_OPERATIONS
from stratbox.actions.model.immutable import fingerprint
from stratbox.core.runtime.bundle import Providers
from stratbox.core.runtime.capabilities import (
    BindingError, CapabilityRequirement, ProviderBinding, ProviderReference, SelectedProvider, select_provider,
)
from stratbox.core.runtime.configuration import TECHNICAL_ROLES, RuntimeConfiguration, describe_binding
from stratbox.core.runtime.discovery import RuntimeProviderError, discover_provider_factory
from stratbox.core.runtime.file_access import FileOffer
from stratbox.core.runtime.http_access import HttpOffer, implemented_method
from stratbox.core.runtime.providers import local_provider
from stratbox.shared.errors import StratboxTypeError
from stratbox.shared.errors.context import reference_context
from stratbox.shared.errors.failures import ExecutionFailure


@dataclass(frozen=True, slots=True)
class RuntimeBasis:
    activation_id: str
    kind: str
    journal_stream_id: str
    configuration_identity: str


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
_ABSENT = object()


def _failure(code, role, phase):
    context = reference_context(subject=role)
    if code.startswith('provider.'):
        context['phase'] = phase
    return ExecutionFailure(code, context=context)


def _adapter(value):
    return value.provider if isinstance(value, ProviderBinding) else value


class RuntimeActivation:
    """Publish at most one selection per role and release its owned resources."""

    def __init__(self, configuration: RuntimeConfiguration, *, store, kind='memory', resources=None):
        stream_id = getattr(getattr(store, 'journal', None), 'stream_id', None)
        if not isinstance(stream_id, str) or not stream_id:
            raise StratboxTypeError('evidence.provider_unsupported')
        self.configuration = configuration
        self.store = store
        self.kind = kind
        self.activation_id = uuid4().hex
        self.basis = RuntimeBasis(self.activation_id, kind, stream_id, configuration.identity(kind))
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
        self._claimed = False
        self._closing = self._closed = False
        self._closing_thread = None
        for role, value in self._values.items():
            if role != 'excel_styles' and describe_binding(role, value) in {'ready', 'degraded'}:
                self._selected[role] = self._selection(role, value, _adapter(value), 'borrowed')

    @property
    def providers(self):
        with self._condition:
            return MappingProxyType(dict(self._values))

    def configured_value(self, role, default=None):
        """Read a registered value with its metadata and no lazy activation."""
        with self._condition:
            return self._values.get(role, default)

    def claim_service(self):
        with self._condition:
            self._check_open()
            if self._claimed:
                raise _failure('provider.binding_conflict', None, 'selection')
            self._claimed = True

    def release_service(self):
        """Release an attachment reservation after construction has rolled back."""
        with self._condition:
            self._claimed = False

    def _check_open(self, role=None):
        if self._closing:
            raise _failure('execution.service_closed', role, 'selection')

    def _token(self, role, *, value=_ABSENT):
        if role in self._selected:
            return self._selected[role].reference.instance_identity
        if value is _ABSENT:
            value = self._values.get(role, _ABSENT)
        state = self.configuration.describe_role(role) if value is _ABSENT else describe_binding(role, value)
        if value is None:
            state = 'disabled'
        return fingerprint((self.activation_id, role, state))

    def _selection(self, role, value, adapter, ownership, *, identity=None):
        token = self._token(role) if identity is None else identity
        offers = {}
        if role == 'filestore':
            offers['file_offer'] = FileOffer.snapshot(adapter)
        elif role == 'http':
            offers['http_offer'] = HttpOffer.snapshot(adapter)
        elif role in {'transfer', 'universe'}:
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
        if isinstance(value, ProviderBinding):
            value = select_provider(CapabilityRequirement(role), (value,))
            scope = fingerprint(value.scope_id) if value.scope_id is not None else None
            reference = ProviderReference(role, token, value.provider_id, scope, value.capability.guarantees)
            return SelectedProvider(adapter, value, reference, ownership, **offers)
        return SelectedProvider(adapter, None, ProviderReference(role, token), ownership, **offers)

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
            if role != 'excel_styles' and describe_binding(role, adapter) in {'ready', 'degraded'}:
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
            attempt = self._attempts.get(role)
            if attempt is not None and attempt.failure is not None:
                return attempt.failure[0].removeprefix('provider.')
            if role in self._values:
                return describe_binding(role, self._values[role])
            return self.configuration.describe_role(role)

    def work_references(self, roles):
        with self._condition:
            return tuple((role, self._token(role)) for role in sorted(set(roles)))

    def resolve(self, role):
        return self._initialize(role, role)

    def _declared(self, role):
        value = self._values.get(role, _ABSENT)
        if value is None:
            raise _failure('provider.unavailable', role, 'selection')
        if isinstance(value, ProviderBinding):
            try:
                select_provider(CapabilityRequirement(role), (value,))
            except BindingError as error:
                raise _failure(error.code, role, 'selection') from None
        if value is _ABSENT and role not in TECHNICAL_ROLES:
            raise _failure('provider.missing', role, 'selection')
        return value

    def _create_role(self, role, value, resources):
        if value is not _ABSENT:
            adapter = _adapter(value)
            ownership = 'borrowed'
        else:
            bundle = (self._initialize(_BUNDLE, role)
                      if self.configuration.provider_discovery else None)
            if bundle is not None and getattr(bundle, role) is not None:
                adapter = getattr(bundle, role)
            else:
                adapter = local_provider(role, capacities=self.configuration.settings.capacities,
                                         base_directory=self._directory)
                self._defer_adapter_cleanup(adapter, resources, role)
            ownership = 'owned'
        if role == 'excel_styles':
            try:
                adapter = _excel_styles(adapter)
            except Exception:
                raise RuntimeProviderError('provider.configuration_invalid', phase='initialization') from None
        with self._condition:
            return self._selection(role, value, adapter, ownership)

    def _create_bundle(self, resources):
        descriptor = discover_provider_factory()
        if descriptor is None:
            return None
        try:
            bundle = descriptor.load()()
            central = getattr(bundle, 'close', None)
            if callable(central):
                resources.callback(self._cleanup, central, None)
            elif isinstance(bundle, Providers):
                seen = set()
                cleanup_valid = True
                for adapter in (bundle.filestore, bundle.http, bundle.secrets, bundle.excel_styles):
                    if id(adapter) not in seen:
                        seen.add(id(adapter))
                        try:
                            self._defer_adapter_cleanup(adapter, resources, None)
                        except Exception:
                            cleanup_valid = False
                if not cleanup_valid:
                    raise TypeError('Invalid provider cleanup')
            if not isinstance(bundle, Providers) or any(
                not callable(getattr(adapter, method, None)) for adapter, method in (
                    (bundle.filestore, 'open_read'), (bundle.filestore, 'write_bytes'),
                    (bundle.http, 'exchange'), (bundle.secrets, 'get_secret'),
                )
            ):
                raise TypeError('Invalid provider bundle')
            if ((central is not None and not callable(central))
                    or (bundle.excel_styles is not None and not callable(bundle.excel_styles))):
                raise TypeError('Invalid provider bundle callback')
            return bundle
        except Exception:
            # External factories own partial construction up to their return.
            raise RuntimeProviderError('provider.configuration_invalid', phase='initialization') from None

    def _borrowed(self, adapter):
        return any(_adapter(value) is adapter for role, value in self._values.items()
                   if role not in self._selected or self._selected[role].ownership == 'borrowed')

    def _defer_adapter_cleanup(self, adapter, resources, role):
        close = getattr(adapter, 'close', None)
        with self._condition:
            borrowed = self._borrowed(adapter)
        if callable(close) and not borrowed:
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
            if isinstance(error, RuntimeProviderError):
                failure = error.code, error.phase
            elif isinstance(error, ExecutionFailure) and error.code in {'execution.service_closed',
                    'provider.binding_conflict', 'provider.configuration_invalid'}:
                failure = error.code, error.context.get('phase', 'initialization')
            else:
                failure = 'provider.configuration_invalid', 'initialization'
            if not isinstance(error, Exception):
                fatal = error
        with self._condition:
            if failure is None and not self._closing:
                if key is not _BUNDLE:
                    self._selected[role] = result
                    self._values.setdefault(role, result.adapter)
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
                finish_close = (self._closing and not self._closed and self._closing_thread is None
                                and not self._pending())
                if finish_close:
                    self._closing_thread = owner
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
            if owner == self._closing_thread or owner in self._pending():
                return ()
            while not self._closed and self._closing_thread is not None:
                self._condition.wait()
            if self._closed:
                return tuple(self._cleanup_failures)
            self._closing_thread = owner
            while self._pending():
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
