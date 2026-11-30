"""Provider writes require an exact live occurrence, including retained handles."""
from contextlib import contextmanager
from io import BytesIO

import pytest

from stratbox.core.effects.execution import EffectOwner
from stratbox.core.effects.contracts import EffectScope
from stratbox.core.observability.diagnostics import diagnostic_for, normalize_exception
from stratbox.core.runtime.access import ProviderAccess, scoped_provider
from stratbox.core.storage.filestore import LocalFileStore, MutationRejected
from stratbox.core.notifications.state import MemoryNotificationState
from stratbox.shared.errors.failures import ExecutionFailure


def scope(identifier):
    return EffectScope(identifier, checkpoint=lambda: None, admit=lambda request: None,
        verify_providers=lambda: None, record=lambda event, **data: None,
        failure=lambda error, **options: normalize_exception(error)[-1],
        diagnostic=lambda code, stage='effect', **options: diagnostic_for(code, **options),
        retain=lambda occurrence: None, pin=lambda identity: None)


def view(role, provider, owner, identifier):
    return scoped_provider(role, provider, active_claims=lambda: owner.active_claims(identifier),
                           reconciling_claims=lambda: owner.reconciling_claims(identifier))


def test_raw_store_write_and_mutation_during_read_are_refused(tmp_path):
    store = LocalFileStore(str(tmp_path))
    store.write_bytes('input', b'original')
    selected = view('filestore', store, EffectOwner(lambda: None, capacity=10), 'one')
    with pytest.raises(ExecutionFailure, match='inactive_authority'):
        selected.write_bytes('output', b'unguarded')
    with selected.open_read('input') as stream:
        assert stream.read() == b'original'
        with pytest.raises(ExecutionFailure, match='inactive_authority'):
            stream.write(b'changed')
    assert not store.exists('output') and store.read_bytes('input') == b'original'
    assert not hasattr(selected, 'root') and not hasattr(selected, 'provider')


def test_active_storage_claim_cannot_authorize_channel_delivery(tmp_path):
    owner = EffectOwner(lambda: None, capacity=10)
    store = view('filestore', LocalFileStore(str(tmp_path)), owner, 'one')
    calls = []
    class Channel:
        def deliver(self, intent):
            calls.append(intent)
    channel = view('notification', Channel(), owner, 'one')

    def action():
        store.write_bytes('admitted', b'exact')
        with pytest.raises(ExecutionFailure, match='inactive_authority'):
            channel.deliver({'id': 'foreign'})
        return {'status': 'confirmed'}

    assert owner.execute(scope('one'), 'storage.write', 'one', action).status == 'confirmed'
    assert (tmp_path / 'admitted').read_bytes() == b'exact' and not calls


def test_retained_stage_and_writer_lose_authority_after_effect_returns():
    owner, leaked, commits = EffectOwner(lambda: None, capacity=10), [], []
    class Provider:
        @contextmanager
        def stage_write(self, location):
            class Stage:
                stream = BytesIO()
                def commit(self, *args):
                    commits.append(location)
                    return True
            yield Stage()
    selected = view('filestore', Provider(), owner, 'one')

    def action():
        manager = selected.stage_write('output')
        stage = manager.__enter__()
        leaked.append((manager, stage))
        stage.stream.write(b'admitted')
        return {'status': 'confirmed'}

    owner.execute(scope('one'), 'storage.write', 'one', action)
    manager, stage = leaked[0]
    with pytest.raises(ExecutionFailure, match='inactive_authority'):
        stage.stream.write(b'late')
    with pytest.raises(ExecutionFailure, match='inactive_authority'):
        stage.commit('immutable', None)
    manager.__exit__(None, None, None)
    assert not commits


def test_rejected_retry_cannot_reactivate_an_old_writer_lease():
    owner, leaked = EffectOwner(lambda: None, capacity=10), []
    class Provider:
        def open_write(self, location):
            return BytesIO()
    selected = view('filestore', Provider(), owner, 'one')

    def rejected():
        leaked.append(selected.open_write('output'))
        raise MutationRejected('known precommit rejection')

    assert owner.execute(scope('one'), 'storage.write', 'one', rejected).status == 'rejected'
    def fresh():
        with pytest.raises(ExecutionFailure, match='inactive_authority'):
            leaked[0].write(b'from revoked claim')
        return {'status': 'confirmed'}
    assert owner.execute(scope('one'), 'storage.write', 'one', fresh).status == 'confirmed'


def test_notification_lookup_cannot_resend_under_reconciliation_authority():
    owner, calls = EffectOwner(lambda: None, capacity=10), []
    class Channel:
        def deliver(self, intent):
            calls.append('sent')
            raise OSError('lost reply')
        def lookup(self, identity):
            return None
    channel = view('notification', Channel(), owner, 'one')
    assert owner.execute(scope('one'), 'notification.deliver', 'one',
        lambda: channel.deliver({'id': 'one'})).status == 'unknown'
    def lookup(identity):
        with pytest.raises(ExecutionFailure, match='inactive_authority'):
            channel.deliver({'id': identity})
        return {'status': 'confirmed', 'effect_id': identity}
    assert owner.reconcile('one', lookup, scope=scope('one')).status == 'confirmed'
    assert calls == ['sent']


def test_reconciliation_permits_only_declared_idempotent_state_methods():
    owner = EffectOwner(lambda: None, capacity=10)
    class State:
        calls = 0
        def prepare(self):
            self.calls += 1
            return {'status': 'confirmed'}
        def register(self):
            raise AssertionError('registration must not run')
    raw = State()
    state = view('notification_state', raw, owner, 'one')
    def uncertain():
        raise OSError('lost preparation reply')
    owner.execute(scope('one'), 'notification.state', 'one', uncertain)
    def lookup(identity):
        with pytest.raises(ExecutionFailure, match='inactive_authority'):
            state.register()
        return state.prepare()
    assert owner.reconcile('one', lookup, scope=scope('one')).status == 'confirmed'
    assert raw.calls == 1


def test_extension_role_has_explicit_read_and_mutation_contract():
    owner = EffectOwner(lambda: None, capacity=10)
    class Backend:
        command_access = ProviderAccess(frozenset({'read'}), {'save': frozenset({'example.write'})})
        def read(self): return 3
        def save(self): return {'status': 'confirmed'}
        def erase(self): raise AssertionError('undeclared adapter method')
    backend = view('example', Backend(), owner, 'one')
    assert backend.read() == 3
    with pytest.raises(ExecutionFailure, match='inactive_authority'): backend.save()
    with pytest.raises(ExecutionFailure, match='provider.undeclared'): backend.erase()
    assert owner.execute(scope('one'), 'example.write', 'one', backend.save).status == 'confirmed'
