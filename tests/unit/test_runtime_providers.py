from types import SimpleNamespace

import pytest

from stratbox.core.network.contracts import HttpFailure, HttpRequest, HttpsEndpoint
from stratbox.core.network.transport import exchange
from stratbox.core.rendering.excel.api import active_styles
from stratbox.core.rendering.excel.registry import BUILTIN_STYLES
from stratbox.core.runtime import discovery
from stratbox.core.runtime.activation import RuntimeActivation
from stratbox.core.runtime.configuration import RuntimeConfiguration
from stratbox.core.runtime.providers import default_secrets, local_providers
from stratbox.core.storage import bytes as files
from stratbox.shared.errors.failures import ExecutionFailure


@pytest.fixture
def provider_environment(monkeypatch, tmp_path):
    package = tmp_path / 'src/stratbox/core/runtime/discovery.py'
    package.parent.mkdir(parents=True)
    monkeypatch.setattr(discovery, '__file__', str(package))
    discovery._discover_providers.cache_clear()
    yield tmp_path / 'src'
    discovery._discover_providers.cache_clear()


def _activation(*, providers=None, provider_discovery=True):
    store = SimpleNamespace(journal=SimpleNamespace(stream_id='journal'))
    return RuntimeActivation(RuntimeConfiguration(providers=providers, provider_discovery=provider_discovery),
                             store=store)


def test_local_providers_have_independent_configuration(tmp_path):
    one = local_providers(root=str(tmp_path / 'left'))
    two = local_providers(root=str(tmp_path / 'right'))
    try:
        one.filestore.write_bytes('source.bin', b'one')
        two.filestore.write_bytes('source.bin', b'two')
        assert one.filestore.read_bytes('source.bin') == b'one'
        assert two.filestore.read_bytes('source.bin') == b'two'
        assert one.http is not two.http
    finally:
        one.http.close()
        two.http.close()


def test_metadata_is_lazy_and_each_activation_opens_its_own_bundle(monkeypatch, provider_environment, tmp_path):
    loads, bundles = [], []

    def create():
        bundle = local_providers(root=str(tmp_path / str(len(bundles))))
        bundles.append(bundle)
        return bundle

    def load(entry):
        loads.append(entry.value)
        return create

    monkeypatch.setattr(discovery, 'entry_points', lambda **filters: [SimpleNamespace(value='example.runtime:create')])
    monkeypatch.setattr(discovery.EntryPoint, 'load', load)
    descriptor = discovery.discover_provider_factory()
    assert descriptor is discovery.discover_provider_factory()
    assert descriptor.value == 'example.runtime:create'
    assert loads == bundles == []
    left, right = _activation(), _activation()
    try:
        assert left.describe_role('http') == 'deferred'
        assert left.resolve('http').adapter is not right.resolve('http').adapter
        assert left.resolve('filestore').adapter is bundles[0].filestore
        assert loads == ['example.runtime:create'] * 2
        left.close()
        assert bundles[0].http._closed
        assert not bundles[1].http._closed
        assert right.resolve('filestore').adapter is bundles[1].filestore
    finally:
        left.close()
        right.close()
    assert all(bundle.http._closed for bundle in bundles)


@pytest.mark.parametrize('values', [
    ('example.runtime:create', 'example.runtime:create'),
    ('example.one:create', 'example.two:create'),
])
def test_discovery_conflict_fails_before_runtime_write(monkeypatch, provider_environment, tmp_path, values):
    monkeypatch.chdir(tmp_path)
    monkeypatch.setattr(discovery, 'entry_points', lambda **filters: [SimpleNamespace(value=value) for value in values])
    runtime = _activation()
    try:
        with pytest.raises(ExecutionFailure, match='provider.binding_conflict'):
            runtime.resolve('filestore').adapter.write_bytes('report.bin', b'unexpected')
        assert not (tmp_path / 'report.bin').exists()
    finally:
        runtime.close()


def test_source_descriptor_rejects_a_shadowed_candidate(monkeypatch, provider_environment, tmp_path):
    marker = provider_environment / 'stratbox_example/_stratbox_runtime.py'
    marker.parent.mkdir()
    marker.touch()
    monkeypatch.setattr(discovery, 'entry_points', lambda **filters: [])
    monkeypatch.setattr(discovery, 'find_spec', lambda name: SimpleNamespace(origin=str(tmp_path / '__init__.py')))
    with pytest.raises(discovery.RuntimeProviderError, match='provider.binding_conflict'):
        discovery.discover_provider_factory()


def test_source_and_entry_point_with_matching_origin_form_one_candidate(monkeypatch, provider_environment):
    marker = provider_environment / 'stratbox_example/_stratbox_runtime.py'
    marker.parent.mkdir()
    marker.touch()
    origin = marker.with_name('__init__.py')
    origin.touch()
    candidate = 'stratbox_example._stratbox_runtime:create_providers'
    monkeypatch.setattr(discovery, 'entry_points', lambda **filters: [SimpleNamespace(value=candidate)])
    monkeypatch.setattr(discovery, 'find_spec', lambda name: SimpleNamespace(origin=str(origin)))
    descriptor = discovery.discover_provider_factory()
    assert descriptor.value == candidate and descriptor.installed
    assert descriptor.origin == str(origin)


def test_explicit_and_direct_adapters_do_not_discover(monkeypatch, tmp_path):
    def forbidden(*args, **kwargs):
        raise AssertionError('Configuration-only and direct operations must not discover adapters')

    monkeypatch.setattr(discovery, 'entry_points', forbidden)
    monkeypatch.chdir(tmp_path)
    explicit = local_providers(root=str(tmp_path / 'explicit'))
    declared = {'filestore': explicit.filestore, 'http': None}
    runtime = _activation(providers=declared)
    declared.clear()
    try:
        assert runtime.resolve('filestore').adapter is explicit.filestore
        with pytest.raises(ExecutionFailure, match='provider.unavailable'):
            runtime.resolve('http')
        assert files.write_bytes('report.bin', b'direct').status == 'stored'
        assert files.write_bytes('report.bin', b'explicit', store=explicit.filestore).status == 'stored'
        assert files.read_bytes('report.bin') == b'direct'
        assert files.read_bytes('report.bin', store=explicit.filestore) == b'explicit'
        assert default_secrets(explicit.secrets) is explicit.secrets
        assert active_styles() is BUILTIN_STYLES
        endpoint = HttpsEndpoint('example.org', '/report')
        result = exchange(HttpRequest('GET', 'https://example.org/report', (endpoint,)))
        assert isinstance(result, HttpFailure)
        assert (result.reason, result.stage) == ('capability_missing', 'admission')
    finally:
        runtime.close()
        explicit.http.close()


def test_default_filestore_bases_relative_paths_on_its_own_activation(monkeypatch, tmp_path):
    left_root, right_root = tmp_path / 'left', tmp_path / 'right'
    left_root.mkdir()
    right_root.mkdir()
    monkeypatch.chdir(left_root)
    left = _activation(provider_discovery=False)
    monkeypatch.chdir(right_root)
    right = _activation(provider_discovery=False)
    try:
        left_store = left.resolve('filestore').adapter
        right_store = right.resolve('filestore').adapter
        left_store.write_bytes('report.bin', b'left')
        right_store.write_bytes('report.bin', b'right')
        assert left_store.read_bytes('report.bin') == b'left'
        assert right_store.read_bytes('report.bin') == b'right'
        assert left_store.read_bytes((right_root / 'report.bin').as_uri()) == b'right'
        assert right_store.read_bytes(str(left_root / 'report.bin')) == b'left'
    finally:
        left.close()
        right.close()


@pytest.mark.parametrize('path', [
    r'"F:\Reports\example.xlsm"',
    r'\\?\F:\Reports\example.xlsm',
    'file:///F:/Reports/example%2Exlsm',
    'smb://files.example/Reports/example.XLSM',
])
def test_excel_selects_the_format_for_copied_file_paths(path):
    from stratbox.core.formats.spreadsheets.dispatch import _ext

    assert _ext(path) == '.xlsm'
