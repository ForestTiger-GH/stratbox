"""One explicit provider origin per kernel, with lazy factory loading."""
from importlib import import_module
import sys
from types import SimpleNamespace

import pytest

from stratbox.core.runtime import discovery


PACKAGE = 'fixture_source_adapter'
VALUE = PACKAGE + '.factory:create'


def source(root):
    package = root / PACKAGE
    package.mkdir(parents=True)
    (package / '__init__.py').write_text('', encoding='utf-8')
    path = package / 'factory.py'
    path.write_text('def create():\n    return 17\n', encoding='utf-8')
    return path.resolve()


@pytest.fixture
def isolated(tmp_path, monkeypatch):
    discovery._discover_providers.cache_clear()
    monkeypatch.setattr(discovery, '_SOURCE', discovery._UNBOUND)
    monkeypatch.setattr(discovery, 'entry_points', lambda **kw: pytest.fail('Searched installed providers'))
    location = tmp_path / 'other source' / 'src'
    origin = source(location)
    monkeypatch.syspath_prepend(str(location))
    try:
        yield origin
    finally:
        discovery._discover_providers.cache_clear()
        sys.modules.pop(PACKAGE + '.factory', None)
        sys.modules.pop(PACKAGE, None)


def test_separate_origin_is_lazy_and_idempotent(isolated):
    discovery.bind_source_factory(VALUE, isolated)
    selected = discovery.discover_provider_factory()
    assert not selected.installed and selected.origin == str(isolated)
    assert PACKAGE not in sys.modules
    assert selected.load()() == 17
    discovery.bind_source_factory(VALUE, isolated)
    assert discovery.discover_provider_factory() is selected
    with pytest.raises(discovery.RuntimeProviderError, match='binding_conflict'):
        discovery.bind_source_factory(None, None)


def test_clean_host_ignores_all_installed_entry_points(isolated):
    for _ in range(2):
        discovery.bind_source_factory(None, None)
        assert discovery.discover_provider_factory() is None
    with pytest.raises(discovery.RuntimeProviderError, match='binding_conflict'):
        discovery.bind_source_factory(VALUE, isolated)


def test_binding_rejects_mismatched_imports(isolated, tmp_path, monkeypatch):
    other = source(tmp_path / 'other')
    monkeypatch.syspath_prepend(str(other.parents[1]))
    with pytest.raises(discovery.RuntimeProviderError, match='binding_conflict'):
        discovery.bind_source_factory(VALUE, isolated)
    assert PACKAGE not in sys.modules
    import_module(PACKAGE + '.factory')
    monkeypatch.syspath_prepend(str(isolated.parents[1]))
    with pytest.raises(discovery.RuntimeProviderError, match='binding_conflict'):
        discovery.bind_source_factory(VALUE, isolated)


def test_shadow_appearing_after_binding_is_not_executed(isolated, tmp_path, monkeypatch):
    discovery.bind_source_factory(VALUE, isolated)
    other = source(tmp_path / 'other')
    monkeypatch.syspath_prepend(str(other.parents[1]))
    with pytest.raises(discovery.RuntimeProviderError, match='binding_conflict'):
        discovery.discover_provider_factory().load()
    assert PACKAGE not in sys.modules


def test_binding_cannot_replace_earlier_automatic_selection(isolated, monkeypatch):
    monkeypatch.setattr(discovery, 'entry_points', lambda **kw: [SimpleNamespace(value='other.factory:create')])
    monkeypatch.setattr(discovery, '__file__', str(isolated.parents[2] / 'src/stratbox/core/runtime/discovery.py'))
    assert discovery.discover_provider_factory().installed
    with pytest.raises(discovery.RuntimeProviderError, match='binding_conflict'):
        discovery.bind_source_factory(VALUE, isolated)


@pytest.mark.parametrize('value', [None, 'bad-name:run', 'factory', 'foo.bar:thing.extra'])
def test_invalid_pair_fails_before_discovery(isolated, value):
    with pytest.raises(discovery.RuntimeProviderError, match='configuration_invalid'):
        discovery.bind_source_factory(value, isolated)
