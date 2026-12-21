"""Launcher restrictions are a minimum for every runtime root and child."""
from types import SimpleNamespace

import pytest

from stratbox.core.runtime import (
    CapabilityRequirement, HostPolicy, LazyProvider, ProviderBinding, ProviderPolicy,
    ProviderScope, ProviderSelection, Providers, RuntimeConfiguration, discovery, resolution,
)
from stratbox.shared.errors import StratboxValueError
from stratbox.shared.errors.failures import ExecutionFailure


SETTING = 'STRATBOX_HOST_POLICY'


class _Adapter:
    def exchange(self, request):
        pytest.fail('A local action or selection attempted HTTP')

    def describe_route(self, request):
        pytest.fail('Provider selection tried to inspect a live route')


@pytest.mark.parametrize(('mode', 'request_mode', 'expected'), [
    ('auto', 'auto', 'auto'), ('auto', 'routed_only', 'routed_only'), ('auto', 'disabled', 'disabled'),
    ('routed_only', 'auto', 'routed_only'), ('routed_only', 'routed_only', 'routed_only'),
    ('routed_only', 'disabled', 'disabled'), ('offline', 'auto', 'disabled'),
    ('offline', 'routed_only', 'disabled'), ('offline', 'disabled', 'disabled'),
])
def test_host_and_request_choose_the_stricter_access(monkeypatch, mode, request_mode, expected):
    monkeypatch.setenv(SETTING, mode)
    requested = ProviderPolicy(http=request_mode, required_roles={'secrets'},
                               guarantees={'secrets': {'isolated'}})
    config = RuntimeConfiguration(provider_policy=requested)
    assert config.host_policy == HostPolicy(mode)
    assert config.provider_policy == config.host_policy.apply(requested)
    assert config.provider_policy.http == expected
    assert config.provider_discovery == (mode != 'offline')
    assert config.provider_policy.required_roles == {'secrets'}
    assert config.provider_policy.guarantees == {'secrets': {'isolated'}}
    assert requested.http == request_mode
    assert not RuntimeConfiguration(provider_discovery=False).provider_discovery


def test_unset_host_and_explicit_restrictions_have_distinct_evidence(monkeypatch):
    monkeypatch.delenv(SETTING, raising=False)
    default = RuntimeConfiguration(provider_policy=ProviderPolicy(http='routed_only'))
    assert default.host_policy.mode == 'auto'
    monkeypatch.setenv(SETTING, 'routed_only')
    managed = RuntimeConfiguration()
    assert managed.provider_policy.digest == default.provider_policy.digest
    assert managed.host_policy.digest != default.host_policy.digest
    assert managed.identity('space') != default.identity('space')


def test_policy_intersection_unites_required_guarantees_and_rejects_conflicting_pins():
    owner = ProviderPolicy(discovery=False, http='routed_only', required_roles={'http'},
        guarantees={'secrets': {'isolated'}}, selections={'http': ProviderSelection(provider_id='one')})
    child = ProviderPolicy(required_roles={'secrets'}, guarantees={'secrets': {'local'}},
        selections={'http': ProviderSelection(scope_id='a')})
    effective = child.restricted_by(owner)
    assert effective == owner.restricted_by(child)
    assert effective.http == 'routed_only' and not effective.discovery
    assert effective.required_roles == {'http', 'secrets'}
    assert effective.guarantees['secrets'] == {'isolated', 'local'}
    assert effective.selections['http'] == ProviderSelection(provider_id='one', scope_id='a')
    for pin in (ProviderSelection(provider_id='two'), ProviderSelection(scope_id='b')):
        with pytest.raises(StratboxValueError, match='provider.binding_conflict'):
            ProviderPolicy(selections={'http': pin}).restricted_by(effective)


@pytest.mark.parametrize(('case', 'expected'), [
    ('missing', 'provider.missing'), ('omitted', 'provider.missing'),
    ('conflict', 'provider.binding_conflict'), ('failed', 'provider.configuration_invalid'),
    ('disabled', 'provider.unavailable'), ('explicit', 'provider.guarantee_missing'),
])
def test_forced_route_never_attempts_direct_fallback(monkeypatch, case, expected):
    monkeypatch.setenv(SETTING, 'routed_only')
    calls = []

    def discover():
        calls.append('discovery')
        if case == 'missing':
            return None
        if case == 'conflict':
            raise discovery.RuntimeProviderError('provider.binding_conflict')
        if case == 'failed':
            raise ImportError('Unavailable adapter')
        return SimpleNamespace(load=lambda: lambda: Providers(secrets=None))

    monkeypatch.setattr(discovery, 'discover_provider_factory', discover)
    monkeypatch.setattr(resolution, 'local_provider', lambda *a, **k: pytest.fail('Direct fallback'))
    roles = {'disabled': {'http': None}, 'explicit': {'http': _Adapter()}}.get(case, {})
    with ProviderScope(RuntimeConfiguration(providers=roles)) as scope:
        for _ in range(2):
            with pytest.raises(ExecutionFailure, match=expected):
                scope.resolve('http')
        assert calls == ([] if roles else ['discovery'])


def test_scoped_binding_is_admitted_and_cannot_be_substituted_by_a_wrapper(monkeypatch):
    monkeypatch.setenv(SETTING, 'routed_only')
    adapter = _Adapter()
    binding = ProviderBinding('fixture', CapabilityRequirement('http', {'routed'}), 'ready', adapter, 'a')
    with ProviderScope(RuntimeConfiguration(providers={'http': binding})) as owner:
        loan = owner.borrow('http', transform=lambda selected: pytest.fail('Unadmitted loan'))
        policy = ProviderPolicy(selections={'http': ProviderSelection(scope_id='b')})
        with ProviderScope(RuntimeConfiguration(providers={'http': loan}, provider_policy=policy)) as child:
            with pytest.raises(ExecutionFailure, match='provider.capability_missing'):
                child.resolve('http')
        assert owner.resolve('http').route == 'routed'


def test_offline_never_touches_disabled_adapter_or_factory(monkeypatch):
    monkeypatch.setenv(SETTING, 'offline')
    monkeypatch.setattr(discovery, 'discover_provider_factory', lambda: pytest.fail('Discovery'))
    roles = {'http': LazyProvider(lambda: pytest.fail('HTTP opened'))}
    with ProviderScope(RuntimeConfiguration(providers=roles)) as scope:
        assert scope.describe_role('http') == 'unavailable'
        assert scope.peek('http') is None
        with pytest.raises(ExecutionFailure, match='provider.unavailable'):
            scope.resolve('http')
        assert scope.resolve('excel_styles').adapter.registry().presets
