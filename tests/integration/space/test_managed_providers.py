"""Admission, ownership and effective style identity at the managed SDK boundary."""
from dataclasses import replace
from types import SimpleNamespace

import pytest

from stratbox.core.runtime import LazyProvider, ProviderPolicy, Providers
from stratbox.core.runtime.http_access import HttpOffer
from stratbox.sdk import DataSpace
from stratbox.sdk.analytical.forms.appearance import appearance


@pytest.mark.parametrize('name', (
    'source_state', 'effect_state', 'notification_state', 'filestore', 'datasets',
    'dataset_reader', 'dataset_writer', 'universe', 'transfer',
))
def test_owned_roles_rejected_before_root_creation(tmp_path, name):
    root = tmp_path / 'new'
    with pytest.raises(ValueError, match='reserved_provider'):
        DataSpace.open(root, providers={name: None})
    assert not root.exists()


def test_selection_deferred_and_borrowed_until_space_close(tmp_path, monkeypatch):
    calls = []

    class Buffered:
        def exchange(self, request, **options):
            pytest.fail('A readiness probe cannot contact a publisher.')

        def close(self):
            calls.append('close')

    def load():
        calls.append('load')
        return Providers(http=LazyProvider(Buffered),
                         filestore=LazyProvider(lambda: pytest.fail('Unrelated file role opened')))

    monkeypatch.setattr('stratbox.core.runtime.discovery.discover_provider_factory',
                        lambda: SimpleNamespace(load=lambda: load))
    supplied = {}
    with DataSpace.open(tmp_path, providers=supplied) as space:
        supplied['http'] = None
        plan = space.prepare('operation.series.acquire', target='cbr.service_network.bank_offices')
        assert space.preflight(plan).http_readiness == 'deferred'
        assert calls == []
        for _ in range(2):
            with space.box() as box:
                network = box.session.resolve_provider('http')
                assert not network.supports_streaming and not HttpOffer.snapshot(network).streamed
            assert calls == ['load']
    assert calls == ['load', 'close']


@pytest.mark.parametrize('opts', [{'mode': 'offline'}, {'mode': 'rebuild'}, {'network': 'offline'},
                                  {'providers': {'http': None}}, {'provider_policy': ProviderPolicy(http='disabled')}])
def test_local_modes_do_not_discover_transport(tmp_path, monkeypatch, opts):
    monkeypatch.setattr('stratbox.core.runtime.discovery.discover_provider_factory',
                        lambda: pytest.fail('Unexpected discovery'))
    with DataSpace.open(tmp_path, **opts) as space:
        assert not space.network_allowed('cbr.test')
        with space.box() as box:
            assert box.session.describe_role('http') == 'unavailable'


def test_close_from_observer_defers_release_of_active_child(tmp_path):
    space = DataSpace.open(tmp_path, provider_discovery=False)
    with space.box():
        space._observer(space.close)()
        with pytest.raises(ValueError, match='closing'):
            space.prepare('operation.series.acquire', target='cbr.service_network.bank_offices')
    space.close()
    assert space._closed


def test_style_fingerprint_only_tracks_rendered_preset():
    from stratbox.core.rendering.excel.models import StyleSpec
    from stratbox.core.rendering.excel.registry import ExcelStylesRegistry

    def digest(first, other, default='first'):
        return appearance(SimpleNamespace(registry=lambda: ExcelStylesRegistry(
            {'first': first, 'other': other}, default)))

    base = StyleSpec()
    changed = replace(base, hide_gridlines=not base.hide_gridlines)
    assert digest(base, base) == digest(base, changed)
    assert digest(base, base) != digest(changed, base)
    assert digest(base, base) != digest(base, base, 'other')
