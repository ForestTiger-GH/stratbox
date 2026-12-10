"""Validate store bindings and ownership at the execution composition boundary."""
from concurrent.futures import ThreadPoolExecutor
from threading import Event
from types import SimpleNamespace
from unittest.mock import Mock

import pytest

from stratbox.core.execution.coordinator.engine import Coordinator
from stratbox.core.execution.service import ExecutionService
from stratbox.core.runtime.capabilities import CapabilityRequirement, ProviderBinding
from stratbox.core.runtime.profiles import OperatingProfile
from stratbox.core.runtime.source_projection import bind_source_state
from stratbox.core.storage.evidence.store import StateEvidenceStore
from stratbox.core.storage.source_state import MemorySourceState
from stratbox.sdk import StrategyBox
from stratbox.shared.data.lifecycle import KnowledgeCut
from stratbox.shared.errors.failures import ExecutionFailure
from tests.integration.standard_routes.test_lifecycle_science import TARGET, scientific_domain, source
from tests.integration.standard_routes.test_required_qualification_reliance import strict_action


@pytest.mark.parametrize(('role', 'missing_method'), (
    ('journal', 'append'),
    ('evidence', 'read_object'),
    ('evidence', 'basis_uses'),
    ('evidence', 'changes'),
    ('evidence', 'impact'),
    ('evidence', 'supersession_candidate'),
    ('evidence', 'accepted_fact'),
    ('evidence', 'observation_proof'),
    ('evidence', 'verify_qualification_reliance'),
    ('acceptance', 'retain_prepared'),
    ('capacity', 'reconcile_projection_capacity'),
    ('lifecycle', 'observe_change'),
    ('products', 'resolve_product_delivery'),
))
def test_invalid_port_is_rejected_before_an_injected_store_is_mutated(role, missing_method):
    with StateEvidenceStore.memory() as owner:
        store = SimpleNamespace(journal=owner.journal, evidence=owner.evidence,
            acceptance=owner.acceptance, capacity=owner.capacity, lifecycle=owner.lifecycle,
            products=owner.products, payload_codecs=owner.payload_codecs, bound_source_state=None,
            bind_payload_codecs=Mock(wraps=owner.bind_payload_codecs),
            bind_source_state=Mock(wraps=owner.bind_source_state))
        port = getattr(store, role)
        attributes = {name: getattr(port, name) for name in dir(port) if not name.startswith('_')}
        del attributes[missing_method]
        setattr(store, role, SimpleNamespace(**attributes))

        with pytest.raises(TypeError, match='evidence.provider_unsupported'):
            ExecutionService(store=store, payload_codecs=())

        store.bind_payload_codecs.assert_not_called()
        store.bind_source_state.assert_not_called()
        checkpoint = owner.journal.checkpoint()
        assert checkpoint.tail == 0 and not checkpoint.consumers


@pytest.mark.parametrize('bad_cut', (None, 'not-a-cut', KnowledgeCut('foreign', 1, 0)))
def test_invalid_reliance_cut_is_refused_before_cache_acquisition(monkeypatch, bad_cut):
    with StateEvidenceStore.memory() as owner, StrategyBox(store=owner) as box:
        strict = strict_action(cached=True)
        snapshot = box.overlay(strict, domains=(scientific_domain(positive_validator=True),))
        original = box.invoke('command.observations.validate', target=TARGET,
            inputs={'dataset': source()}, snapshot=snapshot)
        assert original.outcome == 'succeeded', original.diagnostic_codes
        inputs = {'dataset': original.accepted_use('dataset')}
        first = box.invoke(strict.id, inputs=inputs, snapshot=snapshot)
        assert first.outcome == 'succeeded', first.diagnostic_codes

        verify = Mock(return_value=bad_cut)
        work = box.session._coordinator.work
        acquire = Mock(wraps=work.acquire_cached)
        monkeypatch.setattr(owner.evidence, 'verify_qualification_reliance', verify)
        monkeypatch.setattr(work, 'acquire_cached', acquire)
        result = box.invoke(strict.id, inputs=inputs, snapshot=snapshot)

        assert result.outcome == 'failed', result.diagnostic_codes
        assert 'evidence.provider_unsupported' in result.diagnostic_codes
        assert not any(result.accepted_uses.values())
        verify.assert_called_once()
        acquire.assert_not_called()
        assert not any(fact.kind in {'work.started', 'work.joined', 'work.reused'}
            for fact in owner.journal.read(run_id=result.run_id))


@pytest.mark.parametrize('injected', (False, True))
def test_start_failure_closes_only_the_store_owned_by_the_service(monkeypatch, injected):
    def fail_start(self):
        raise RuntimeError('fixture coordinator start failure')

    monkeypatch.setattr(Coordinator, 'start', fail_start)
    with StateEvidenceStore.memory() as owner:
        if not injected:
            monkeypatch.setattr(StateEvidenceStore, 'memory', lambda **limits: owner)

        with pytest.raises(RuntimeError, match='fixture coordinator start failure'):
            ExecutionService(store=owner if injected else None)

        if injected:
            assert owner.journal.append(kind='fixture.alive', run_id='fixture').sequence == 1
            assert owner.bound_source_state is not None
            assert owner.bound_source_state.checkpoint(owner.journal.stream_id).applied_through == 0
        else:
            with pytest.raises(RuntimeError, match='journal.closed'):
                owner.journal.append(kind='fixture.closed', run_id='fixture')


def test_terminal_drain_closes_the_internal_store():
    with ExecutionService(provider_discovery=False) as service:
        store = service.store
        service.close(wait=False)
        assert service.wait_closed(timeout=3)
        with pytest.raises(RuntimeError, match='journal.closed'):
            store.journal.append(kind='fixture.closed', run_id='fixture')


def test_supplied_projection_is_borrowed_by_both_store_and_service():
    with MemorySourceState() as projection:
        with StateEvidenceStore.memory() as owner:
            stream_id = owner.journal.stream_id
            with ExecutionService(store=owner, providers={'source_state': projection},
                                  provider_discovery=False) as service:
                assert service.providers['source_state'] is projection
            assert owner.bound_source_state is projection
        assert projection.checkpoint(stream_id).applied_through == 0


def test_projection_with_a_foreign_capability_is_never_bound(monkeypatch):
    with MemorySourceState() as projection, StateEvidenceStore.memory() as owner:
        capacity = Mock(wraps=projection.projection_capacity)
        monkeypatch.setattr(projection, 'projection_capacity', capacity)
        binding = ProviderBinding('fixture.projection', CapabilityRequirement('filestore'), 'ready', projection)

        with ExecutionService(store=owner, providers={'source_state': binding}) as service:
            assert owner.bound_source_state is None
            with pytest.raises(ExecutionFailure, match='provider.capability_missing'):
                service.resolve_provider('source_state')
        capacity.assert_not_called()
        assert not owner.journal.checkpoint().consumers


def test_structural_store_requires_an_explicit_or_prebound_projection():
    with MemorySourceState() as projection, StateEvidenceStore.memory() as owner:
        class StructuralStore:
            ensure_default_source_state = None

            def __getattr__(self, name):
                return getattr(owner, name)

        store = StructuralStore()
        store.bind_payload_codecs = Mock(wraps=owner.bind_payload_codecs)
        with pytest.raises(TypeError, match='evidence.provider_unsupported'):
            ExecutionService(store=store, payload_codecs=())
        store.bind_payload_codecs.assert_not_called()
        assert not owner.journal.checkpoint().consumers

        with ExecutionService(store=store, providers={'source_state': projection}) as first:
            assert first.providers['source_state'] is projection
        with ExecutionService(store=store) as second:
            assert second.providers['source_state'] is projection


def test_failed_default_projection_is_closed_and_can_be_retried(monkeypatch):
    with StateEvidenceStore.memory() as owner:
        candidate = MemorySourceState()
        close = Mock(wraps=candidate.close)
        monkeypatch.setattr(candidate, 'close', close)
        monkeypatch.setattr(candidate, 'projection_capacity',
            Mock(side_effect=RuntimeError('fixture projection binding failure')))

        with pytest.raises(RuntimeError, match='fixture projection binding failure'):
            owner.ensure_default_source_state(lambda: candidate, bind_source_state)
        close.assert_called_once_with()
        assert owner.bound_source_state is None

        projection = owner.ensure_default_source_state(MemorySourceState, bind_source_state)
        assert owner.bound_source_state is projection
        assert projection.checkpoint(owner.journal.stream_id).applied_through == 0


def test_store_owns_one_default_projection_across_parallel_requests_and_close(monkeypatch):
    factory_entered, release_factory = Event(), Event()
    with StateEvidenceStore.memory() as owner:
        with ThreadPoolExecutor(max_workers=2) as pool:
            def open_projection():
                factory_entered.set()
                assert release_factory.wait(3)
                return MemorySourceState()

            factory = Mock(side_effect=open_projection)
            first = pool.submit(owner.ensure_default_source_state, factory, bind_source_state)
            try:
                assert factory_entered.wait(3)
                second = pool.submit(owner.ensure_default_source_state, factory, bind_source_state)
            finally:
                release_factory.set()
            projection = first.result(timeout=3)
            assert second.result(timeout=3) is projection
            factory.assert_called_once_with()

        close = Mock(wraps=projection.close)
        monkeypatch.setattr(projection, 'close', close)
        owner.close()
        owner.close()
        close.assert_called_once_with()
        with pytest.raises(RuntimeError, match='journal.closed'):
            owner.ensure_default_source_state(factory, bind_source_state)
        factory.assert_called_once_with()


def test_store_closes_projection_after_backend_failure_and_preserves_the_first_cause(monkeypatch):
    with StateEvidenceStore.memory() as owner:
        close = owner.ensure_default_source_state(MemorySourceState, bind_source_state).close

        def fail_projection_close():
            close()
            raise RuntimeError('fixture projection close failure')

        with monkeypatch.context() as patch:
            backend_close = Mock(side_effect=RuntimeError('fixture backend close failure'))
            projection_close = Mock(side_effect=fail_projection_close)
            patch.setattr(owner._backend, 'close', backend_close)
            patch.setattr(owner.bound_source_state, 'close', projection_close)
            with pytest.raises(RuntimeError, match='fixture backend close failure'):
                owner.close()
            backend_close.assert_called_once_with()
            projection_close.assert_called_once_with()


def test_ledger_cleanup_failure_releases_the_canonical_writer(tmp_path, monkeypatch):
    journal_path = tmp_path / 'journal'
    with StateEvidenceStore.open(journal_path) as first:
        first.journal.append(kind='fixture.before_close', run_id='fixture')
        close = first._backend.ledger.close

        def fail_ledger_close():
            close()
            raise RuntimeError('fixture ledger cleanup failure')

        monkeypatch.setattr(first._backend.ledger, 'close', fail_ledger_close)
        with pytest.raises(RuntimeError, match='fixture ledger cleanup failure'):
            first.close()

    with StateEvidenceStore.open(journal_path) as second:
        assert second.journal.append(kind='fixture.after_reopen', run_id='fixture').sequence == 2


def test_operating_profile_requires_its_exact_store_before_and_after_startup(tmp_path, monkeypatch):
    root = tmp_path / 'profile'
    with pytest.raises(ValueError, match='profile.owned_provider_override'):
        OperatingProfile(root, artifact_root=tmp_path / 'artifacts',
            providers={'source_state': object()})
    assert not root.exists()

    with OperatingProfile(root, artifact_root=tmp_path / 'artifacts') as profile:
        session = profile.session()
        assert session.store is profile.store and session.journal is profile.journal
        assert profile.session() is session
        assert session.providers['source_state'] is profile.providers['source_state']

        bind_payload_codecs = Mock(wraps=profile.store.bind_payload_codecs)
        monkeypatch.setattr(profile.store, 'bind_payload_codecs', bind_payload_codecs)
        with pytest.raises(ExecutionFailure, match='provider.binding_conflict'):
            ExecutionService._attach(profile._activation, payload_codecs=())
        bind_payload_codecs.assert_not_called()
