"""Concurrent selection, ownership and terminal rollback of runtime resources."""
from concurrent.futures import ThreadPoolExecutor
from contextlib import ExitStack
from threading import Barrier, Event
from types import SimpleNamespace

import pytest

from stratbox.core.rendering.excel import ExcelStylesRegistry, StyleSpec
from stratbox.core.runtime import activation
from stratbox.core.runtime.bundle import Providers
from stratbox.core.runtime.capabilities import CapabilityRequirement, ProviderBinding
from stratbox.core.runtime.configuration import RuntimeConfiguration
from stratbox.core.storage.filestore import FileStore, LocalFileStore
from stratbox.shared.errors.failures import ExecutionFailure


class _Adapter:
    def __init__(self, *, close_error=False):
        self.close_calls = 0
        self.close_error = close_error

    def open_read(self): ...
    def write_bytes(self): ...
    def exchange(self): ...
    def get_secret(self): ...

    def close(self):
        self.close_calls += 1
        if self.close_error:
            raise RuntimeError('private callback details')


@pytest.fixture
def make_activation():
    store = SimpleNamespace(journal=SimpleNamespace(stream_id='journal'))
    with ExitStack() as cleanup:
        def make(*, resources=None, **options):
            runtime = activation.RuntimeActivation(RuntimeConfiguration(**options), store=store, resources=resources)
            cleanup.callback(runtime.close)
            return runtime

        yield make


def _discover(monkeypatch, factory):
    monkeypatch.setattr(activation, 'discover_provider_factory',
                        lambda: SimpleNamespace(load=lambda: factory))


@pytest.mark.parametrize('bad', [False, True])
def test_different_roles_wait_for_one_bundle_and_observe_the_same_outcome(monkeypatch, make_activation, bad):
    entered, release = Event(), Event()
    started = Barrier(3)
    calls = []
    adapter = _Adapter()
    runtime = make_activation()

    def create():
        calls.append(True)
        entered.set()
        assert release.wait(5)
        return Providers(adapter, adapter, adapter, close='invalid' if bad else None)

    def resolve(role):
        started.wait(5)
        return runtime.resolve(role)

    _discover(monkeypatch, create)
    with ThreadPoolExecutor(max_workers=2) as threads:
        futures = [threads.submit(resolve, role) for role in ('http', 'filestore')]
        try:
            started.wait(5)
            assert entered.wait(5)
            assert runtime.peek('http') is None
            assert runtime.peek('filestore') is None
        finally:
            release.set()
        for future in futures:
            if bad:
                with pytest.raises(ExecutionFailure, match='provider.configuration_invalid') as error:
                    future.result(5)
                assert error.value.context['phase'] == 'initialization'
            else:
                assert future.result(5).adapter is adapter
    assert calls == [True]
    if bad:
        assert adapter.close_calls == 1
        assert runtime.describe_role('http') == 'configuration_invalid'
        with pytest.raises(ExecutionFailure, match='provider.configuration_invalid'):
            runtime.resolve('http')
        assert calls == [True]
    else:
        assert adapter.close_calls == 0
    assert runtime.close() == ()
    assert adapter.close_calls == 1


def test_bundle_cleanup_owns_overridden_members_and_honors_bundle_close(monkeypatch, make_activation):
    borrowed, overwritten, network, secret = (_Adapter() for _ in range(4))
    runtime = make_activation(providers={'filestore': borrowed})
    bundle_closed = []

    def close_bundle():
        bundle_closed.append(True)
        overwritten.close()
        network.close()
        secret.close()

    _discover(monkeypatch, lambda: Providers(overwritten, network, secret, close=close_bundle))
    assert runtime.resolve('filestore').adapter is borrowed
    assert runtime.resolve('http').adapter is network
    assert runtime.peek('secrets') is None
    assert runtime.close() == runtime.close() == ()
    assert bundle_closed == [True]
    assert [item.close_calls for item in (borrowed, overwritten, network, secret)] == [0, 1, 1, 1]


def test_registration_aliases_owned_once_and_cleanup_failure_is_bounded(make_activation):
    shared, other, borrowed = _Adapter(close_error=True), _Adapter(), _Adapter()
    cleanup = ExitStack()
    callbacks = []
    cleanup.callback(callbacks.append, 'base storage')
    runtime = make_activation(resources=cleanup, providers={'external': borrowed})
    runtime.register('first', other, owned=True)
    runtime.register('datasets', shared, owned=True)
    runtime.register('dataset_reader', shared, owned=True)
    runtime.register('alias', borrowed, owned=True)
    assert runtime.peek('alias').ownership == 'borrowed'
    assert runtime.peek('dataset_reader').ownership == 'owned'
    assert runtime.peek('dataset_reader').adapter is runtime.peek('datasets').adapter
    with pytest.raises(TypeError):
        runtime.providers['datasets'] = borrowed
    failures = runtime.close()
    assert len(failures) == 1 and failures[0].code == 'execution.cleanup_failed'
    assert failures[0].context['subject'] == 'datasets'
    assert runtime.close() == failures
    assert callbacks == ['base storage']
    assert [item.close_calls for item in (shared, other, borrowed)] == [1, 1, 0]


def test_terminal_close_rolls_back_an_in_progress_bundle(monkeypatch, make_activation):
    entered, release = Event(), Event()
    adapter = _Adapter()
    runtime = make_activation()

    def create():
        entered.set()
        assert release.wait(5)
        return Providers(adapter, adapter, adapter)

    _discover(monkeypatch, create)
    with ThreadPoolExecutor(max_workers=2) as threads:
        opening = threads.submit(runtime.resolve, 'http')
        try:
            assert entered.wait(5)
            closing = threads.submit(runtime.close)
            with runtime._condition:
                assert runtime._condition.wait_for(lambda: runtime._closing, timeout=5)
            assert not closing.done()
            with pytest.raises(ExecutionFailure, match='execution.service_closed'):
                runtime.resolve('secrets')
        finally:
            release.set()
        with pytest.raises(ExecutionFailure, match='execution.service_closed'):
            opening.result(5)
        assert closing.result(5) == ()
    assert adapter.close_calls == 1
    assert runtime.peek('http') is None


def test_factory_reentry_fails_without_reopening_the_bundle(monkeypatch, make_activation):
    runtime = make_activation()
    calls = []

    def create():
        calls.append(True)
        return runtime.resolve('secrets')

    _discover(monkeypatch, create)
    with pytest.raises(ExecutionFailure, match='provider.configuration_invalid'):
        runtime.resolve('http')
    assert calls == [True]


def test_factory_reentry_cannot_wait_on_another_role_waiting_for_its_bundle(monkeypatch, make_activation):
    runtime = make_activation()
    entered, competing = Event(), Event()
    create_role = runtime._create_role

    def create():
        entered.set()
        assert competing.wait(5)
        return runtime.resolve('secrets')

    def witness(role, value, resources):
        if role == 'secrets':
            competing.set()
        return create_role(role, value, resources)

    monkeypatch.setattr(runtime, '_create_role', witness)
    _discover(monkeypatch, create)
    with ThreadPoolExecutor(max_workers=2) as threads:
        first = threads.submit(runtime.resolve, 'http')
        try:
            assert entered.wait(5)
            second = threads.submit(runtime.resolve, 'secrets')
            for future in (first, second):
                with pytest.raises(ExecutionFailure, match='provider.configuration_invalid'):
                    future.result(5)
        finally:
            runtime.close()


def test_close_called_from_the_factory_defers_cleanup_to_its_own_exit(monkeypatch, make_activation):
    adapter = _Adapter()
    runtime = make_activation()

    def create():
        assert runtime.close() == ()
        assert adapter.close_calls == 0
        return Providers(adapter, adapter, adapter)

    _discover(monkeypatch, create)
    with pytest.raises(ExecutionFailure, match='execution.service_closed'):
        runtime.resolve('http')
    assert adapter.close_calls == 1
    assert runtime.close() == ()


def test_factory_load_failure_is_sanitized_and_does_not_affect_explicit_roles(monkeypatch, make_activation):
    failures = []

    def load():
        failures.append(True)
        raise ImportError('private import filename')

    monkeypatch.setattr(activation, 'discover_provider_factory', lambda: SimpleNamespace(load=load))
    adapter = _Adapter()
    runtime = make_activation(providers={'filestore': adapter})
    for role in ('http', 'http', 'secrets'):
        with pytest.raises(ExecutionFailure, match='provider.configuration_invalid') as error:
            runtime.resolve(role)
        assert error.value.context == {'subject': role, 'phase': 'initialization'}
    assert failures == [True]
    assert runtime.resolve('filestore').adapter is adapter


def test_role_tokens_are_stable_across_selection_with_metadata_and_detached_styles(make_activation):
    style = StyleSpec(freeze_rows=3)
    styles = ExcelStylesRegistry({'custom': style}, 'CUSTOM')
    provider = _Adapter()
    binding = ProviderBinding('qualified', CapabilityRequirement('filestore', frozenset({'stable'})),
                              'degraded', provider, scope_id='dataset')
    runtime = make_activation(providers={'filestore': binding, 'excel_styles': lambda: styles},
                              provider_discovery=False)
    roles = ('filestore', 'excel_styles', 'http')
    before = runtime.work_references(roles)
    selected = runtime.resolve('filestore')
    assert selected.adapter is provider and selected.binding is binding
    assert selected.reference.provider_id == 'qualified'
    assert selected.reference.scope_identity != 'dataset'
    assert selected.reference.guarantees == {'stable'}
    resolved_styles = runtime.resolve('excel_styles')
    assert resolved_styles.reference.instance_identity == dict(before)['excel_styles']
    resolved_styles.adapter.registry().presets['CUSTOM'].freeze_rows = 8
    style.freeze_rows = 9
    assert resolved_styles.adapter.registry().presets['CUSTOM'].freeze_rows == 3
    runtime.resolve('http')
    assert runtime.work_references(roles) == before
    another = make_activation(providers={'filestore': binding}, provider_discovery=False)
    assert another.resolve('filestore').reference != selected.reference


@pytest.mark.parametrize(('value', 'code'), [
    (None, 'provider.unavailable'),
    (ProviderBinding('fs', CapabilityRequirement('filestore'), 'not_configured', None), 'provider.not_configured'),
    (ProviderBinding('fs', CapabilityRequirement('http'), 'unavailable', None), 'provider.capability_missing'),
])
def test_explicit_unavailable_bindings_preserve_typed_failures(make_activation, value, code):
    runtime = make_activation(providers={'filestore': value})
    with pytest.raises(ExecutionFailure, match=code) as error:
        runtime.resolve('filestore')
    assert error.value.context == {'subject': 'filestore', 'phase': 'selection'}
    assert runtime.peek('filestore') is None


def test_filestore_offer_ignores_protocol_stubs_and_never_invokes_descriptors(make_activation):
    class OpenOnly(FileStore):
        @property
        def stat(self):
            raise AssertionError('the adapter offer must be passive')

        @property
        def scope_id(self):
            raise AssertionError('readiness must not inspect live metadata')

        def open(self, *args):
            raise AssertionError('the offer must not open storage')

        def inspect_file_budgeted(self, *args):
            raise AssertionError('budgeted inspection needs a concrete base method')

    raw = OpenOnly()
    runtime = make_activation(providers={'filestore': raw})
    selected = runtime.peek('filestore')
    assert selected.file_offer.operations == {'read', 'scope'}
    assert 'open' in selected.file_offer.methods and 'open_read' not in selected.file_offer.methods
    raw.open = None
    assert runtime.resolve('filestore') is selected
    assert runtime.provider_read_operations('filestore') == {'read', 'scope'}
    assert runtime.provider_read_operations('http') is None


def test_filestore_offer_does_not_replace_an_explicitly_disabled_reader(make_activation):
    raw = LocalFileStore()
    raw.open_read = None
    runtime = make_activation(providers={'filestore': raw})
    offer = runtime.peek('filestore').file_offer
    assert 'read' not in offer.operations and 'open' not in offer.methods
