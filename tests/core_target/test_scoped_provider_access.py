"""Provider writes require an exact live occurrence, including retained handles."""
from contextlib import contextmanager
from io import BytesIO, TextIOWrapper

import pytest

from stratbox.core.effects.execution import EffectOwner
from stratbox.core.effects.contracts import EffectScope
from stratbox.core.observability.diagnostics import diagnostic_for, normalize_exception
from stratbox.core.runtime.access import ProviderAccess, scoped_provider
from stratbox.core.materials.references import provider_scope
from stratbox.core.storage.filestore import LocalFileStore, MutationRejected
from stratbox.core.notifications.state import MemoryNotificationState
from stratbox.shared.errors.failures import ExecutionFailure
from stratbox.shared.data.codecs.identity import fingerprint
from stratbox.shared.data.materials.effects import NamedEffectIntent, NamedMaterialReceipt
from stratbox.shared.identity import ByteIdentity


def scope(identifier):
    return EffectScope(identifier, checkpoint=lambda: None, admit=lambda request: None,
        verify_providers=lambda: None, record=lambda event, **data: None,
        failure=lambda error, **options: normalize_exception(error)[-1],
        diagnostic=lambda code, stage='effect', **options: diagnostic_for(code, **options),
        retain=lambda occurrence: None, pin=lambda identity: None)


def view(role, provider, owner, identifier):
    return scoped_provider(role, provider, active_claims=lambda: owner.active_claims(identifier),
        reconciling_claims=lambda: owner.reconciling_claims(identifier),
        register_finalizer=lambda grant, callback: owner.register_finalizer(identifier, grant, callback))


def copy_intent(provider, destination, data=b'admitted'):
    return NamedEffectIntent('copy', provider_scope(provider, destination), destination, ByteIdentity.of(data))


def proof(intent):
    return NamedMaterialReceipt(intent.destination, intent.identity, intent.provider_scope)


def test_raw_store_write_and_mutation_during_read_are_refused(tmp_path):
    store = LocalFileStore(str(tmp_path))
    store.write_bytes('input', b'original')
    selected = view('filestore', store, EffectOwner(lambda: None, capacity=10), 'one')
    with pytest.raises(ExecutionFailure, match='provider.undeclared'):
        selected.write_bytes('output', b'unguarded')
    with selected.open_read('input') as stream:
        assert stream.read() == b'original'
        with pytest.raises(ExecutionFailure, match='inactive_authority'):
            stream.write(b'changed')
    assert not store.exists('output') and store.read_bytes('input') == b'original'
    assert not hasattr(selected, 'root') and not hasattr(selected, 'provider')


def test_read_only_text_reader_flush_never_forwards_an_adapter_write():
    class ReadBuffer(BytesIO):
        def flush(self):
            raise AssertionError('Read-only scoped flush must not reach adapter mutation')
    raw = ReadBuffer(b'first,second\n1,2\n')
    class Store:
        def open_read(self, path):
            return raw
    owner = EffectOwner(lambda: None, capacity=10)
    selected = view('filestore', Store(), owner, 'reader')
    with selected.open_read('input') as stream:
        assert stream.flush() is None
        with pytest.raises(ExecutionFailure, match='effect.inactive_authority'):
            stream.write(b'forbidden')
        with pytest.raises(ExecutionFailure, match='effect.inactive_authority'):
            stream.truncate(0)
        with TextIOWrapper(stream, encoding='utf-8') as text:
            assert text.read() == 'first,second\n1,2\n'
    assert raw.closed and owner.statistics()['active_claims'] == 0


def test_active_storage_claim_cannot_authorize_channel_delivery(tmp_path):
    owner = EffectOwner(lambda: None, capacity=10)
    raw = LocalFileStore(str(tmp_path))
    store = view('filestore', raw, owner, 'one')
    intent = copy_intent(raw, 'admitted', b'exact')
    calls = []
    class Channel:
        def deliver(self, intent):
            calls.append(intent)
    channel = view('notification', Channel(), owner, 'one')

    def action():
        store.create_if_absent('admitted', b'exact')
        with pytest.raises(ExecutionFailure, match='inactive_authority'):
            channel.deliver({'id': 'foreign'})
        return proof(intent)

    assert owner.execute(scope('one'), 'storage.write', 'one', action,
        resource='admitted', intent=intent).status == 'confirmed'
    assert (tmp_path / 'admitted').read_bytes() == b'exact' and not calls


def test_retained_stage_and_writer_lose_authority_after_effect_returns():
    owner, leaked, commits = EffectOwner(lambda: None, capacity=10), [], []
    class Provider:
        provider_id, scope_id = 'fixture.files', 'fixture'
        @contextmanager
        def stage_write(self, location):
            class Stage:
                stream = BytesIO()
                def commit(self, *args):
                    commits.append(location)
                    return True
            yield Stage()
    raw = Provider()
    selected = view('filestore', raw, owner, 'one')
    intent = copy_intent(raw, 'output')

    def action():
        manager = selected.stage_write('output')
        stage = manager.__enter__()
        leaked.append((manager, stage))
        stage.stream.write(b'admitted')
        return proof(intent)

    owner.execute(scope('one'), 'storage.write', 'one', action, resource='output', intent=intent)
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
        provider_id, scope_id = 'fixture.files', 'fixture'
        @contextmanager
        def stage_write(self, location):
            class Stage:
                stream = BytesIO()
            yield Stage()
    raw = Provider()
    selected = view('filestore', raw, owner, 'one')
    intent = copy_intent(raw, 'output')

    def rejected():
        leaked.append(selected.stage_write('output').__enter__().stream)
        raise MutationRejected('known precommit rejection')

    assert owner.execute(scope('one'), 'storage.write', 'one', rejected,
        resource='output', intent=intent).status == 'rejected'
    def fresh():
        with pytest.raises(ExecutionFailure, match='inactive_authority'):
            leaked[0].write(b'from revoked claim')
        return proof(intent)
    assert owner.execute(scope('one'), 'storage.write', 'one', fresh,
        resource='output', intent=intent).status == 'confirmed'


def test_notification_lookup_cannot_resend_under_reconciliation_authority():
    owner, calls = EffectOwner(lambda: None, capacity=10), []
    class Channel:
        provider_id, scope_id = 'fixture.channel', 'fixture'
        def deliver(self, intent):
            calls.append('sent')
            raise OSError('lost reply')
        def lookup(self, identity):
            return None
    channel = view('notification', Channel(), owner, 'one')
    assert owner.execute(scope('one'), 'notification.deliver', 'one',
        lambda: channel.deliver({'id': 'one'}), intent={'id': 'one'},
        resource=fingerprint(('fixture.channel', 'fixture', None))).status == 'unknown'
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
        def prepare(self, facts, **kwargs):
            self.calls += 1
            return {'status': 'confirmed'}
        def register(self):
            raise AssertionError('registration must not run')
    raw = State()
    state = view('notification_state', raw, owner, 'one')
    def uncertain():
        raise OSError('lost preparation reply')
    intent = {'operation': 'prepare', 'subscription_id': 'default',
        'source_identity': fingerprint(()), 'policy_identity': fingerprint((None, None))}
    owner.execute(scope('one'), 'notification.state', 'one', uncertain, resource='default', intent=intent)
    def lookup(identity):
        with pytest.raises(ExecutionFailure, match='inactive_authority'):
            state.register()
        return state.prepare(())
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
