"""Direct SDK, managed children and local replay honor one bounded access policy."""
from concurrent.futures import ThreadPoolExecutor
from io import BytesIO

import pytest

from stratbox.core.network import HttpFailure, HttpRequest, HttpRouteBinding, HttpsEndpoint
from stratbox.core.runtime import (
    CapabilityRequirement, HostPolicy, LazyProvider, ProviderBinding, ProviderPolicy, RuntimeConfiguration, discovery,
)
from stratbox.sdk import DataSpace, LocalProfile, StrategyBox
from stratbox.sdk.analytical import AnalyticalWorkspace
from stratbox.shared.errors import StratboxValueError
from stratbox.shared.errors.failures import ExecutionFailure


SETTING = 'STRATBOX_HOST_POLICY'


@pytest.mark.parametrize('bad', ['', 'ROUTED_ONLY', 'routed_only ', 'other'])
def test_invalid_launcher_setting_fails_before_opening_a_root(tmp_path, monkeypatch, bad):
    monkeypatch.setenv(SETTING, bad)
    with pytest.raises(StratboxValueError, match='provider.configuration_invalid'):
        DataSpace.open(tmp_path / 'new', mode='offline')
    assert not (tmp_path / 'new').exists()


def test_frozen_parent_policy_reaches_direct_and_analytical_children(tmp_path, monkeypatch):
    monkeypatch.setenv(SETTING, 'routed_only')
    monkeypatch.setattr(discovery, 'discover_provider_factory', lambda: pytest.fail('Unexpected discovery'))
    workspace = AnalyticalWorkspace(tmp_path / 'tasks', output_root=tmp_path / 'output', provider_discovery=False)
    with DataSpace.open(tmp_path / 'root', provider_discovery=False) as space:
        assert space.host_policy == HostPolicy('routed_only')
        assert space.provider_policy.http == 'routed_only'
        plan = space.prepare('operation.series.acquire', target='cbr.service_network.bank_offices')
        review = space.preflight(plan)
        assert review.summary()['http_readiness'] == review.http_readiness == 'missing'
        monkeypatch.setenv(SETTING, 'invalid')

        def child():
            with space.box() as box:
                assert box.provider_policy.http == 'routed_only'
                assert not box.provider_policy.discovery
                with pytest.raises(ExecutionFailure, match='provider.missing'):
                    box.session.resolve_provider('http')
                # A new, independent configuration must read the launcher setting.
                with pytest.raises(StratboxValueError, match='provider.configuration_invalid'):
                    RuntimeConfiguration()

        with ThreadPoolExecutor(max_workers=1) as pool:
            pool.submit(child).result(timeout=30)
        with workspace._profile(tmp_path / 'tasks', ()) as profile:
            assert profile.provider_policy.http == 'routed_only'
            assert profile.box._describe_role('http') == 'missing'
        managed = AnalyticalWorkspace(tmp_path / 'managed', output_root=tmp_path / 'output',
                                      providers=space._providers(), space=space)
        with managed._profile(tmp_path / 'managed', ()) as profile:
            assert profile.provider_policy.http == 'routed_only'
            assert profile.box._describe_role('http') == 'missing'


def test_direct_clients_apply_host_minimum_to_explicit_http(tmp_path, monkeypatch):
    monkeypatch.setenv(SETTING, 'routed_only')
    options = dict(provider_policy=ProviderPolicy(http='auto'), providers={'http': object()})
    with StrategyBox(**options) as box, LocalProfile(tmp_path / 'profile', artifact_root=tmp_path / 'files',
                                                    **options) as profile:
        for client in (box, profile.box):
            assert client.provider_policy.http == 'routed_only'
            with pytest.raises(ExecutionFailure, match='provider.guarantee_missing'):
                client.session.resolve_provider('http')


def test_declared_route_cannot_send_direct_for_either_transfer_kind(tmp_path, monkeypatch):
    monkeypatch.setenv(SETTING, 'routed_only')
    described = []

    class Adapter:
        def describe_route(self, request):
            described.append(request.url)
            return HttpRouteBinding.direct(request)

        def exchange(self, request, **options):
            pytest.fail('Unexpected direct fetch')

        def exchange_into(self, request, sink, **options):
            pytest.fail('Unexpected direct stream')

    binding = ProviderBinding('fixture', CapabilityRequirement('http', {'routed'}), 'ready', Adapter(), 'scope')
    request = HttpRequest('GET', 'https://www.cbr.ru/data', (HttpsEndpoint('www.cbr.ru', '/data'),))
    with DataSpace.open(tmp_path, providers={'http': binding}) as space, space.box() as box:
        transport = box.session.resolve_provider('http')
        for failure in (transport.exchange(request),
                        transport.exchange_into(request, BytesIO(), cancelled=lambda: False)):
            assert isinstance(failure, HttpFailure)
            assert failure.reason == 'destination_forbidden'
        assert described == [request.url, request.url]


def test_local_release_reopens_without_resolving_http(tmp_path, monkeypatch):
    from tests.integration.space.test_population_records import BULLETIN, REFRESH, january
    from stratbox.shared.data.materials.carriers import Material

    monkeypatch.setenv(SETTING, 'routed_only')
    monkeypatch.setattr(discovery, 'discover_provider_factory', lambda: pytest.fail('Unexpected discovery'))
    with DataSpace.open(tmp_path, mode='offline') as space:
        assert space.provider_policy.http == 'disabled'
        release = space.run(REFRESH, target=BULLETIN, issue='2024', representation='records',
                            material=Material(january(2024)), filename='BUL_MO_2024.xlsx')
    for host in ('offline', 'routed_only'):
        monkeypatch.setenv(SETTING, host)
        with DataSpace.open(tmp_path, create=False, providers={
                'http': LazyProvider(lambda: pytest.fail('Unexpected HTTP initialization'))}) as space:
            restored = space.open_result(REFRESH, release.run_id)
            assert restored.table('regions') == release.table('regions')
