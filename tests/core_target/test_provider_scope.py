"""Policy, demand, admission and ownership across direct and borrowed roles."""
from concurrent.futures import ThreadPoolExecutor
from threading import Event
from types import SimpleNamespace

import pytest

from stratbox.core.runtime import (
    CapabilityRequirement, LazyProvider, ProviderBinding, ProviderPolicy, ProviderScope,
    ProviderSelection, ProviderStatus, Providers, RuntimeConfiguration, SelectedProvider, discovery, resolution,
)
from stratbox.shared.errors import StratboxValueError
from stratbox.shared.errors.failures import ExecutionFailure


class _Transport:
    def __init__(self):
        self.closes = 0

    def exchange(self, request):
        raise AssertionError('Provider selection must not send requests')

    def describe_route(self, request):
        raise AssertionError('Provider selection must not inspect a live route')

    def close(self):
        self.closes += 1


class _Wrapper(_Transport):
    def exchange_into(self, *args, **kwargs):
        raise AssertionError('Unexpected write')


class _Combined(_Transport):
    def get_secret(self, name):
        raise AssertionError('Provider selection must not read secrets')


def _routed(adapter, *, scope='segment.a', readiness='ready'):
    return ProviderBinding('test.route', CapabilityRequirement('http', {'routed'}), readiness,
                           adapter, scope_id=scope)


def _factory(monkeypatch, provider):
    calls = []

    def discover():
        calls.append('discover')
        return SimpleNamespace(load=lambda: provider)

    monkeypatch.setattr(discovery, 'discover_provider_factory', discover)
    return calls


def _scope(*, providers=None, **options):
    return ProviderScope(RuntimeConfiguration(providers=providers, provider_policy=ProviderPolicy(**options)))


def test_policy_is_frozen_and_distinguishes_omission_from_disabled():
    guarantees = {'http': {'routed'}}
    required = {'http'}
    policy = ProviderPolicy(guarantees=guarantees, required_roles=required, discovery=False)
    roles = {'secrets': None}
    config = RuntimeConfiguration(providers=roles, provider_policy=policy)
    roles.clear()
    guarantees['http'].add('other')
    required.clear()
    assert policy.digest == ProviderPolicy(guarantees={'http': ['routed']}, required_roles=['http'],
                                           discovery=False).digest
    assert policy.digest != ProviderPolicy(discovery=False).digest
    assert config.describe_role('http') == 'missing'
    assert config.describe_role('secrets') == 'unavailable'
    assert config.describe_role('filestore') == 'ready'
    with pytest.raises(TypeError):
        policy.guarantees['http'] = frozenset()
    with pytest.raises(StratboxValueError, match='provider.configuration_invalid'):
        RuntimeConfiguration(provider_discovery=True, provider_policy=policy)


@pytest.mark.parametrize('bad', [
    {'http': 'fallback'}, {'discovery': 1}, {'guarantees': {'http': 'routed'}},
    {'required_roles': ['unknown']}, {'selections': {'secrets': 'named'}},
])
def test_bad_policy_is_rejected_before_provider_discovery(bad):
    with pytest.raises(StratboxValueError, match='provider.configuration_invalid'):
        ProviderPolicy(**bad)


def test_partial_bundle_and_late_role_failure_are_independent(monkeypatch):
    events = []
    transport = _Transport()

    def files():
        events.append('filestore')
        raise OSError('sensitive path')

    def factory():
        events.append('factory')
        return Providers(filestore=LazyProvider(files), http=LazyProvider(lambda: transport), secrets=None)

    calls = _factory(monkeypatch, factory)
    with _scope() as scope:
        assert scope.describe('http') == ProviderStatus('http', 'deferred')
        assert scope.peek('secrets') is None
        before = scope.work_references(('http', 'secrets'))
        assert calls == events == []
        with ThreadPoolExecutor(max_workers=4) as threads:
            results = list(threads.map(scope.resolve, ['http'] * 12))
        assert all(result is results[0] for result in results)
        assert events == ['factory']
        assert isinstance(results[0], SelectedProvider)
        assert results[0].adapter is transport
        assert scope.work_references(('http', 'secrets')) == before
        with pytest.raises(ExecutionFailure, match='provider.unavailable'):
            scope.resolve('secrets')
        assert scope.resolve('excel_styles').adapter.registry().presets
        for _ in range(2):
            with pytest.raises(ExecutionFailure, match='provider.configuration_invalid') as failure:
                scope.resolve('filestore')
            assert 'sensitive' not in str(failure.value)
        assert scope.resolve('http') is results[0]
    assert calls == ['discover']
    assert events == ['factory', 'filestore']
    assert transport.closes == 1


@pytest.mark.parametrize('enabled', [False, True])
def test_missing_required_role_never_opens_builtin(monkeypatch, enabled):
    calls = _factory(monkeypatch, lambda: Providers(secrets=None))
    monkeypatch.setattr(resolution, 'local_provider', lambda *a, **k: pytest.fail('unexpected fallback'))
    with _scope(discovery=enabled, http='routed_only', required_roles={'filestore'}) as scope:
        for role in ('http', 'filestore'):
            with pytest.raises(ExecutionFailure, match='provider.missing'):
                scope.resolve(role)
    assert calls == (['discover'] if enabled else [])


@pytest.mark.parametrize(('offer', 'code'), [
    (None, 'unavailable'), (_Transport(), 'guarantee_missing'),
    (_routed(_Transport(), scope=None), 'guarantee_missing'),
    (_routed(_Transport(), readiness='not_configured'), 'not_configured'),
    (_routed(_Transport(), readiness='unavailable'), 'unavailable'),
    (_routed(SimpleNamespace(exchange=lambda request: None)), 'capability_missing'),
    (ProviderBinding('mismatch', CapabilityRequirement('secrets'), 'ready', _Combined()), 'capability_missing'),
])
def test_strict_http_enforces_scoped_ready_binding_without_fallback(monkeypatch, offer, code):
    calls = _factory(monkeypatch, lambda: pytest.fail('no discovery for explicit roles'))
    with _scope(providers={'http': offer}, http='routed_only') as scope:
        with pytest.raises(ExecutionFailure, match='provider.' + code):
            scope.resolve('http')
        assert scope.describe('http').readiness == code
    assert calls == []


def test_pinned_choice_and_degraded_status_survive_a_wrapper():
    transport = _Transport()
    binding = _routed(transport, readiness='degraded')
    with _scope(providers={'http': binding}, selections={'http': ProviderSelection(scope_id='other')}) as scope:
        with pytest.raises(ExecutionFailure, match='provider.capability_missing'):
            scope.resolve('http')
    with _scope(providers={'http': binding}, http='routed_only') as owner:
        wrapper = _Wrapper()
        role = owner.borrow('http', lambda selected: wrapper)
        with _scope(providers={'http': role}, discovery=False) as child:
            result = child.resolve('http')
            assert result.route == 'routed'
            assert result.binding.provider is wrapper
            assert result.ownership == 'borrowed'
            assert result.readiness == child.describe_role('http') == 'degraded'
            assert result.operations == {'fetch_buffered'}
            assert result.scope_digest == owner.resolve('http').scope_digest
            assert 'segment.a' not in repr(child.describe('http'))
        assert wrapper.closes == 0
    assert transport.closes == 0


def test_scope_and_instance_identities_have_different_lifetimes():
    def identity(scope):
        with _scope(providers={'http': _routed(_Transport(), scope=scope)}) as owner:
            selected = owner.resolve('http')
            return selected.scope_digest, selected.reference.instance_identity

    left, right, changed = identity('alpha'), identity('alpha'), identity('beta')
    assert left[0] and left[0] == right[0] != changed[0]
    assert left[1] != right[1]
    with _scope(providers={'http': _Transport()}) as owner:
        assert owner.resolve('http').scope_digest is None
    with _scope(discovery=False) as owner:
        assert owner.resolve('http').route == 'direct'
        assert owner.resolve('http').scope_digest


def test_child_lease_defers_close_until_last_release(monkeypatch):
    adapter = _Combined()
    lazy = LazyProvider(lambda: adapter)
    _factory(monkeypatch, lambda: Providers(http=lazy, secrets=lazy))
    owner = _scope()
    child = _scope(providers={'http': owner.borrow('http', lambda _: _Wrapper())}, discovery=False)
    with child:
        assert owner.peek('http') is None
        before = child.work_references(['http'])
        assert child.resolve('http').operations == {'fetch_buffered'}
        assert child.work_references(['http']) == before
        assert owner.resolve('secrets').adapter is adapter
        assert owner.close() == ()
        assert adapter.closes == 0
    assert adapter.closes == 1
    assert owner.close() == ()
    assert adapter.closes == 1


def test_active_leases_block_competing_close_and_reject_new_work():
    adapter = _Transport()
    owner = _scope(providers={'http': LazyProvider(lambda: adapter)})
    with ThreadPoolExecutor(max_workers=1) as threads:
        with owner.lease():
            assert owner.resolve('http').adapter is adapter
            closing = threads.submit(owner.close)
            with owner._condition:
                assert owner._condition.wait_for(lambda: owner._closing, timeout=5)
            assert not closing.done()
            with pytest.raises(ExecutionFailure, match='execution.service_closed'):
                with owner.lease():
                    pytest.fail('Cannot admit new work while closing')
        assert closing.result(5) == ()
    assert adapter.closes == 1


def test_lazy_rollback_after_close_and_global_closer_are_exclusive(monkeypatch):
    entered, finish = Event(), Event()
    adapter = _Transport()

    def open_http():
        entered.set()
        assert finish.wait(5)
        return adapter

    _factory(monkeypatch, lambda: Providers(http=LazyProvider(open_http), close=adapter.close))
    owner = _scope()
    with ThreadPoolExecutor(max_workers=2) as threads:
        pending = threads.submit(owner.resolve, 'http')
        try:
            assert entered.wait(5)
            closing = threads.submit(owner.close)
            with owner._condition:
                assert owner._condition.wait_for(lambda: owner._closing, timeout=5)
            assert not closing.done()
        finally:
            finish.set()
        with pytest.raises(ExecutionFailure, match='execution.service_closed'):
            pending.result(5)
        assert closing.result(5) == ()
    assert adapter.closes == 1


def test_entry_points_share_policy_and_offline_standalone_does_not_discover(monkeypatch, tmp_path):
    from stratbox.sdk import LocalProfile, StrategyBox
    from stratbox.sdk.analytical import AnalyticalWorkspace

    calls = _factory(monkeypatch, lambda: pytest.fail('Unexpected discovery'))
    policy = ProviderPolicy(http='routed_only', discovery=False)
    with StrategyBox(provider_policy=policy) as box:
        assert box.provider_policy is policy
        assert box._describe_role('http') == 'missing'
    with LocalProfile(tmp_path / 'state', artifact_root=tmp_path / 'data', provider_policy=policy) as profile:
        assert profile.provider_policy is profile.box.provider_policy is policy
        assert profile.box._describe_role('http') == 'missing'
    for mode in ('offline', 'rebuild'):
        workspace = AnalyticalWorkspace(tmp_path / mode, output_root=tmp_path / 'out', mode=mode,
            provider_policy=ProviderPolicy(http='routed_only'), providers={'http': LazyProvider(
                lambda: pytest.fail('Unexpected transport initialization'))})
        with workspace._profile(tmp_path / mode, ()) as profile:
            assert profile.box._describe_role('http') == 'unavailable'
    assert calls == []
