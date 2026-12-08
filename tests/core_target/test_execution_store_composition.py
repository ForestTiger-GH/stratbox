"""Validate store bindings and ownership at the execution composition boundary."""
from types import SimpleNamespace
from unittest.mock import Mock

import pytest

from stratbox.core.execution.coordinator.engine import Coordinator
from stratbox.core.execution.service import ExecutionService
from stratbox.core.runtime.profiles import OperatingProfile
from stratbox.core.storage.evidence.store import StateEvidenceStore


@pytest.mark.parametrize(('role', 'missing_method'), (
    ('journal', 'append'),
    ('evidence', 'read_object'),
    ('evidence', 'basis_uses'),
    ('evidence', 'changes'),
    ('evidence', 'impact'),
    ('evidence', 'supersession_candidate'),
    ('evidence', 'accepted_fact'),
    ('evidence', 'observation_proof'),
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
        else:
            with pytest.raises(RuntimeError, match='journal.closed'):
                owner.journal.append(kind='fixture.closed', run_id='fixture')


def test_operating_profile_requires_its_exact_store_before_and_after_startup(tmp_path):
    with (OperatingProfile(tmp_path / 'profile', artifact_root=tmp_path / 'artifacts') as profile,
          StateEvidenceStore.memory() as other):
        with pytest.raises(ValueError, match='profile.owned_provider_override'):
            profile.session(store=other)

        session = profile.session(store=profile.store)
        assert session.store is profile.store and session.journal is profile.journal

        with pytest.raises(ValueError, match='profile.owned_provider_override'):
            profile.session(store=other)
