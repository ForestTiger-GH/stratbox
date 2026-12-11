"""Exact destinations, revoked resources and read-only HTTP are real boundaries."""
from contextlib import contextmanager
from dataclasses import replace
from io import BytesIO
from threading import Event, RLock, Thread, current_thread

import pytest

from stratbox.actions.catalog import ActionCatalog, DomainCatalog
from stratbox.actions.model import AccessRequirement, CommandDefinition, MethodRef, PortContract
from stratbox.core.effects.contracts import EffectScope
from stratbox.core.effects.execution import EffectOwner
from stratbox.core.materials.references import provider_scope
from stratbox.core.observability.diagnostics import diagnostic_for, normalize_exception
from stratbox.core.runtime.access import scoped_provider
from stratbox.core.storage.filestore import LocalFileStore, MutationRejected
from stratbox.sdk import StrategyBox
from stratbox.shared.data.materials.acquisition import RequestSpec
from stratbox.shared.data.materials.effects import NamedEffectIntent, NamedMaterialReceipt
from stratbox.shared.errors.failures import ExecutionFailure
from stratbox.shared.identity import ByteIdentity


def scope(*, record=None):
    return EffectScope('scope', checkpoint=lambda: None, admit=lambda request: None,
        verify_providers=lambda: None, record=record or (lambda *args, **kwargs: None),
        failure=lambda error, **options: normalize_exception(error)[-1],
        diagnostic=lambda code, stage='effect', **options: diagnostic_for(code, **options),
        retain=lambda occurrence: None, pin=lambda identity: None)


def view(provider, owner, *, role='filestore'):
    return scoped_provider(role, provider, active_claims=lambda: owner.active_claims('scope'),
        reconciling_claims=lambda: owner.reconciling_claims('scope'),
        register_finalizer=lambda grant, callback: owner.register_finalizer('scope', grant, callback))


def intent(provider, destination='allowed', data=b'allowed'):
    return NamedEffectIntent('copy', provider_scope(provider, destination), destination, ByteIdentity.of(data))


def proof(selected):
    return NamedMaterialReceipt(selected.destination, selected.identity, selected.provider_scope)


def test_admitted_destination_cannot_open_another_or_use_unconditional_mutations(tmp_path):
    raw, owner = LocalFileStore(str(tmp_path)), EffectOwner(lambda: None, capacity=10)
    selected, admitted = view(raw, owner), intent(raw)
    raw.write_bytes('protected', b'original')
    def action():
        with pytest.raises(ExecutionFailure, match='effect.identity_conflict'):
            selected.create_if_absent('elsewhere', b'allowed')
        for method, args in (('open_write', ('elsewhere',)), ('write_bytes', ('protected', b'changed')),
                ('delete', ('protected',)), ('rename', ('protected', 'elsewhere'))):
            with pytest.raises(ExecutionFailure, match='provider.undeclared'):
                getattr(selected, method)(*args)
        with selected.stage_write('allowed') as stage:
            stage.stream.write(b'allowed')
            with pytest.raises(ExecutionFailure, match='effect.identity_conflict'):
                stage.commit('best_effort_verified', None)
            assert stage.commit('immutable', None)
        return proof(admitted)
    receipt = owner.execute(scope(), 'storage.write', 'exact', action, resource='allowed', intent=admitted)
    assert receipt.status == 'confirmed'
    assert raw.read_bytes('allowed') == b'allowed' and raw.read_bytes('protected') == b'original'
    assert not raw.exists('elsewhere')


def test_ordinary_private_handles_are_inaccessible_and_leaked_stage_is_finalized(tmp_path):
    raw, owner, escaped = LocalFileStore(str(tmp_path)), EffectOwner(lambda: None, capacity=10), []
    selected, admitted = view(raw, owner), intent(raw)
    for name in ('_provider', '_active', '_contract', '_register', 'provider', 'root'):
        with pytest.raises(AttributeError):
            getattr(selected, name)
    def action():
        manager = selected.stage_write('allowed')
        stage = manager.__enter__()
        for item, name in ((manager, '_manager'), (stage, '_stage'), (stage.stream, '_stream')):
            with pytest.raises(AttributeError):
                getattr(item, name)
        stage.stream.write(b'allowed')
        assert stage.commit('immutable', None)
        escaped.append((manager, stage))
        return proof(admitted)
    def record(event, **data):
        assert escaped[0][1].stream.closed
        assert owner.statistics()['open_resources'] == 0
    receipt = owner.execute(scope(record=record), 'storage.write', 'exact', action,
        resource='allowed', intent=admitted)
    assert receipt.status == 'confirmed'
    manager, stage = escaped[0]
    before = raw.read_bytes('allowed')
    with pytest.raises(ExecutionFailure, match='effect.inactive_authority'):
        stage.stream.write(b'late')
    with pytest.raises(ExecutionFailure, match='effect.inactive_authority'):
        stage.commit('immutable', None)
    stage.stream.close()
    manager.__exit__(None, None, None)
    assert raw.read_bytes('allowed') == before == b'allowed'
    assert not tuple(tmp_path.glob('.stratbox-*'))


def test_finalizer_capacity_is_reserved_before_entering_another_provider_resource():
    calls, streams = [], []
    class Store:
        provider_id, scope_id = 'fixture', 'one'
        @contextmanager
        def stage_write(self, destination):
            calls.append('enter')
            class Stage:
                stream = BytesIO()
            streams.append(Stage.stream)
            try:
                yield Stage()
            finally:
                calls.append('exit')
                Stage.stream.close()
    raw, owner = Store(), EffectOwner(lambda: None, capacity=1)
    selected, admitted = view(raw, owner), intent(raw)
    def action():
        selected.stage_write('allowed').__enter__()
        with pytest.raises(ExecutionFailure, match='effect.state_capacity_exhausted'):
            selected.stage_write('allowed').__enter__()
        assert calls == ['enter']
        return proof(admitted)
    assert owner.execute(scope(), 'storage.write', 'one', action,
        resource='allowed', intent=admitted).status == 'confirmed'
    assert calls == ['enter', 'exit'] and all(stream.closed for stream in streams)
    assert owner.statistics()['open_resources'] == 0


def test_failed_resource_finalization_cannot_publish_confirmed_receipt():
    streams = []
    class Store:
        provider_id, scope_id = 'fixture', 'one'
        @contextmanager
        def stage_write(self, destination):
            class Stage:
                stream = BytesIO()
            streams.append(Stage.stream)
            try:
                yield Stage()
            finally:
                Stage.stream.close()
                raise OSError('finalization acknowledgement lost')
    raw, owner = Store(), EffectOwner(lambda: None, capacity=10)
    selected, admitted = view(raw, owner), intent(raw)
    def action():
        selected.stage_write('allowed').__enter__().stream.write(b'allowed')
        return proof(admitted)
    receipt = owner.execute(scope(), 'storage.write', 'one', action, resource='allowed', intent=admitted)
    assert receipt.status == 'unknown' and owner.cached('one').status == 'unknown'
    assert streams[0].closed and not owner.active_claims('scope')
    assert owner.statistics()['open_resources'] == 0


def test_staged_bytes_must_match_admitted_identity_before_physical_commit(tmp_path):
    raw, owner = LocalFileStore(str(tmp_path)), EffectOwner(lambda: None, capacity=10)
    selected, admitted = view(raw, owner), intent(raw)
    def action():
        with selected.stage_write('allowed') as stage:
            stage.stream.write(b'forged!')  # Same size, different content.
            stage.commit('immutable', None)
        return proof(admitted)
    receipt = owner.execute(scope(), 'storage.write', 'one', action, resource='allowed', intent=admitted)
    assert receipt.status == 'unknown' and receipt.finding == 'effect.identity_conflict'
    assert not raw.exists('allowed') and not tuple(tmp_path.glob('.stratbox-*'))
    assert owner.statistics()['open_resources'] == 0


def test_eager_stage_factory_runs_only_after_finalizer_reservation_and_never_after_revoke():
    calls, escaped = [], []
    owner = EffectOwner(lambda: None, capacity=10)
    class Store:
        provider_id, scope_id = 'fixture', 'one'
        def stage_write(self, destination):
            assert owner.statistics()['open_resources'] == 1
            calls.append('factory')
            class Manager:
                def __enter__(self):
                    calls.append('enter')
                    return None
                def __exit__(self, *exc):
                    calls.append('exit')
            return Manager()
    raw = Store()
    selected, admitted = view(raw, owner), intent(raw)
    def action():
        escaped.append(selected.stage_write('allowed'))
        assert not calls and owner.statistics()['open_resources'] == 0
        with selected.stage_write('allowed'):
            assert calls == ['factory', 'enter']
        return proof(admitted)
    assert owner.execute(scope(), 'storage.write', 'one', action,
        resource='allowed', intent=admitted).status == 'confirmed'
    with pytest.raises(ExecutionFailure, match='effect.inactive_authority'):
        escaped[0].__enter__()
    assert calls == ['factory', 'enter', 'exit']


def mutation_intent(raw, operation):
    observed = raw.inspect_file('source')
    destination = 'target' if operation == 'move' else 'source'
    return observed, NamedEffectIntent(operation, provider_scope(raw, destination), destination,
        observed.identity if operation == 'move' else None, source='source',
        expected_source=observed.identity, source_provider_scope=provider_scope(raw, 'source'),
        expected_source_revision=observed.revision)


def transition_proof(admitted):
    return NamedMaterialReceipt(admitted.destination, admitted.identity, admitted.provider_scope,
        operation=admitted.operation, guarantee='guarded_conditional_transition')


@pytest.mark.parametrize('operation', ('delete', 'move'))
def test_conditional_fallback_requires_same_live_provider_guard(tmp_path, operation):
    raw, owner = LocalFileStore(str(tmp_path)), EffectOwner(lambda: None, capacity=10)
    raw.write_bytes('source', b'original')
    observed, admitted = mutation_intent(raw, operation)
    selected, other = view(raw, owner), view(raw, owner)
    def mutate(provider):
        return (provider.remove_expected(observed) if operation == 'delete'
                else provider.rename_expected(observed, 'target'))
    def action():
        with pytest.raises(ExecutionFailure, match='effect.identity_conflict'):
            mutate(selected)
        guard = selected.guard_directory('.')
        with guard:
            assert owner.statistics()['open_resources'] == 1
            with pytest.raises(ExecutionFailure, match='effect.identity_conflict'):
                mutate(other)
        with pytest.raises(ExecutionFailure, match='effect.identity_conflict'):
            mutate(selected)
        with pytest.raises(ExecutionFailure, match='effect.inactive_authority'):
            guard.__enter__()
        with selected.guard_directory('.'):
            assert mutate(selected)
        assert owner.statistics()['open_resources'] == 0
        return transition_proof(admitted)
    receipt = owner.execute(scope(), 'storage.write', 'fallback', action,
        resource='source', intent=admitted)
    assert receipt.status == 'confirmed' and not raw.exists('source')
    if operation == 'move':
        assert raw.read_bytes('target') == b'original'
    with pytest.raises(ExecutionFailure, match='effect.inactive_authority'):
        mutate(selected)


@pytest.mark.parametrize('failure', ('action', 'guard_exit'))
def test_owner_finalizes_and_revokes_retained_guard_exactly_once_on_failure(tmp_path, failure):
    calls, escaped = [], []
    class Store(LocalFileStore):
        fail_exit = failure == 'guard_exit'
        @contextmanager
        def guard_directory(self, path):
            calls.append('enter')
            try:
                with super().guard_directory(path):
                    yield
            finally:
                calls.append('exit')
                if self.fail_exit:
                    raise OSError('lost guard release acknowledgement')
    raw, owner = Store(str(tmp_path)), EffectOwner(lambda: None, capacity=10)
    raw.write_bytes('source', b'original')
    observed, admitted = mutation_intent(raw, 'delete')
    selected = view(raw, owner)
    def failed():
        manager = selected.guard_directory('.')
        manager.__enter__()
        escaped.append(manager)
        if failure == 'action':
            raise MutationRejected('known precommit refusal')
        return transition_proof(admitted)
    assert owner.execute(scope(), 'storage.write', 'first', failed,
        resource='source', intent=admitted).status == ('rejected' if failure == 'action' else 'unknown')
    assert calls == ['enter', 'exit'] and owner.statistics()['open_resources'] == 0
    assert raw.read_bytes('source') == b'original'
    raw.fail_exit = False
    def fresh():
        escaped[0].__exit__(None, None, None)
        with pytest.raises(ExecutionFailure, match='effect.inactive_authority'):
            escaped[0].__enter__()
        with pytest.raises(ExecutionFailure, match='effect.identity_conflict'):
            selected.remove_expected(observed)
        with selected.guard_directory('.'):
            assert selected.remove_expected(observed)
        return transition_proof(admitted)
    identity = 'first' if failure == 'action' else 'second'
    assert owner.execute(scope(), 'storage.write', identity, fresh,
        resource='source', intent=admitted).status == 'confirmed'
    assert calls == ['enter', 'exit', 'enter', 'exit']
    assert owner.statistics()['open_resources'] == 0 and not raw.exists('source')


@pytest.mark.parametrize('phase', ('factory', 'write', 'commit'))
def test_finalization_waits_for_blocked_scoped_resource_operation(phase):
    blocked, release, finalizing, settled = Event(), Event(), Event(), Event()
    owner, streams, calls, errors, receipts, helpers = EffectOwner(lambda: None, capacity=10), [], [], [], [], []
    def block(selected):
        if phase == selected:
            blocked.set()
            assert release.wait(5), 'test must release the physical operation'
    class Stream(BytesIO):
        def write(self, data):
            block('write')
            return super().write(data)
    class Store:
        provider_id, scope_id = 'fixture', 'one'
        def stage_write(self, destination):
            block('factory')
            stream = Stream()
            streams.append(stream)
            class Stage:
                def __init__(self):
                    self.stream = stream
                def commit(self, mode, revision):
                    block('commit')
                    calls.append('commit')
                    return True
            class Manager:
                def __enter__(self):
                    calls.append('enter')
                    return Stage()
                def __exit__(self, *exc):
                    calls.append('exit')
                    stream.close()
            return Manager()
    raw = Store()
    def register(grant, callback):
        def finish(error):
            finalizing.set()
            return callback(error)
        return owner.register_finalizer('scope', grant, finish)
    selected = scoped_provider('filestore', raw, active_claims=lambda: owner.active_claims('scope'),
        register_finalizer=register)
    admitted = intent(raw)
    def launch(operation):
        def perform():
            try:
                operation()
            except BaseException as error:
                errors.append(error)
        worker = Thread(target=perform)
        helpers.append(worker)
        worker.start()
    def action():
        manager = selected.stage_write('allowed')
        if phase == 'factory':
            launch(manager.__enter__)
        else:
            stage = manager.__enter__()
            if phase == 'write':
                launch(lambda: stage.stream.write(b'allowed'))
            else:
                stage.stream.write(b'allowed')
                launch(lambda: stage.commit('immutable', None))
        assert blocked.wait(5)
        return proof(admitted)
    def record(event, **data):
        assert streams and all(stream.closed for stream in streams)
        settled.set()
    def execute():
        try:
            receipts.append(owner.execute(scope(record=record), 'storage.write', 'concurrent', action,
                resource='allowed', intent=admitted))
        except BaseException as error:
            errors.append(error)
    execution = Thread(target=execute)
    execution.start()
    try:
        assert blocked.wait(5) and finalizing.wait(5)
        assert not settled.is_set() and owner.cached('concurrent').status == 'unknown'
        # The blocked resource never holds the effect protocol or cache locks.
        assert owner.execute(scope(), 'test.write', 'independent', lambda: 'done').status == 'confirmed'
    finally:
        release.set()
        execution.join(5)
        for helper in helpers:
            helper.join(5)
    assert not execution.is_alive() and all(not helper.is_alive() for helper in helpers)
    assert not errors and settled.is_set() and receipts[0].status == 'confirmed'
    assert calls.count('enter') == calls.count('exit') == 1
    assert all(stream.closed for stream in streams) and owner.statistics()['open_resources'] == 0


@pytest.mark.parametrize('reconciliation', (False, True))
def test_complete_mutation_reservation_outlives_helper_thread_until_settlement(reconciliation):
    from stratbox.shared.data.codecs.identity import fingerprint
    blocked, release, finalizing, settled = Event(), Event(), Event(), Event()
    owner, errors, receipts, helpers, calls = EffectOwner(lambda: None, capacity=10), [], [], [], []
    class State:
        def prepare(self, facts):
            blocked.set()
            assert release.wait(5), 'test must release the physical operation'
            calls.append('physical_complete')
            return {'status': 'confirmed'}
    def register(grant, callback):
        def finish(error):
            finalizing.set()
            return callback(error)
        return owner.register_finalizer('scope', grant, finish)
    selected = scoped_provider('notification_state', State(),
        active_claims=lambda: owner.active_claims('scope'),
        reconciling_claims=lambda: owner.reconciling_claims('scope'), register_finalizer=register)
    admitted = {'operation': 'prepare', 'subscription_id': 'default',
        'source_identity': fingerprint(()), 'policy_identity': fingerprint((None, None))}
    def action():
        def perform():
            try:
                selected.prepare(())
            except BaseException as error:
                errors.append(error)
        helper = Thread(target=perform)
        helpers.append(helper)
        helper.start()
        assert blocked.wait(5)
        return {'status': 'confirmed'}
    def record(event, **data):
        assert calls == ['physical_complete']
        settled.set()
    def execute():
        try:
            if reconciliation:
                def uncertain():
                    raise OSError('lost response')
                assert owner.execute(scope(), 'notification.state', 'complete', uncertain,
                    resource='default', intent=admitted).status == 'unknown'
                receipt = owner.reconcile('complete', lambda identity: action(), scope=scope(record=record))
            else:
                receipt = owner.execute(scope(record=record), 'notification.state', 'complete', action,
                    resource='default', intent=admitted)
            receipts.append(receipt)
        except BaseException as error:
            errors.append(error)
    execution = Thread(target=execute)
    execution.start()
    try:
        assert blocked.wait(5) and finalizing.wait(5)
        assert not settled.is_set() and owner.cached('complete').status == 'unknown'
        assert owner.execute(scope(), 'test.write', 'independent', lambda: 'done').status == 'confirmed'
        with pytest.raises(ExecutionFailure, match='effect.inactive_authority'):
            selected.prepare(())
    finally:
        release.set()
        execution.join(5)
        for helper in helpers:
            helper.join(5)
    assert not execution.is_alive() and all(not helper.is_alive() for helper in helpers)
    assert not errors and settled.is_set() and receipts[0].status == 'confirmed'
    assert calls == ['physical_complete'] and owner.statistics()['open_resources'] == 0


def test_explicit_guard_exit_waits_for_conditional_mutation_physical_return(tmp_path, monkeypatch):
    from stratbox.core.runtime import access
    blocked, release, closing = Event(), Event(), Event()
    calls, contention, helpers, errors, receipts = [], [], [], [], []
    class ObservedLock:
        def __init__(self):
            self.lock = RLock()
        def __enter__(self):
            if current_thread().name == 'guard-exit' and not closing.is_set():
                acquired = self.lock.acquire(blocking=False)
                contention.append(not acquired)
                closing.set()
                if not acquired:
                    self.lock.acquire()
            else:
                self.lock.acquire()
            return self
        def __exit__(self, *exc):
            self.lock.release()
    class Store(LocalFileStore):
        @contextmanager
        def guard_directory(self, path):
            with super().guard_directory(path):
                try:
                    yield
                finally:
                    calls.append('guard_exit')
        def remove_expected(self, expected):
            blocked.set()
            assert release.wait(5), 'test must release conditional mutation'
            result = super().remove_expected(expected)
            calls.append('physical_complete')
            return result
    raw, owner = Store(str(tmp_path)), EffectOwner(lambda: None, capacity=10)
    raw.write_bytes('source', b'original')
    observed, admitted = mutation_intent(raw, 'delete')
    monkeypatch.setattr(access, 'RLock', ObservedLock)
    selected = view(raw, owner)
    def start(operation, name):
        def perform():
            try:
                operation()
            except BaseException as error:
                errors.append(error)
        helper = Thread(target=perform, name=name)
        helpers.append(helper)
        helper.start()
    def action():
        guard = selected.guard_directory('.')
        guard.__enter__()
        start(lambda: selected.remove_expected(observed), 'conditional-mutation')
        assert blocked.wait(5)
        start(lambda: guard.__exit__(None, None, None), 'guard-exit')
        for helper in helpers:
            helper.join(5)
        assert all(not helper.is_alive() for helper in helpers)
        return transition_proof(admitted)
    def execute():
        try:
            receipts.append(owner.execute(scope(), 'storage.write', 'guarded', action,
                resource='source', intent=admitted))
        except BaseException as error:
            errors.append(error)
    execution = Thread(target=execute)
    execution.start()
    try:
        assert blocked.wait(5) and closing.wait(5)
        assert contention == [True] and not calls
        assert owner.cached('guarded').status == 'unknown'
    finally:
        release.set()
        execution.join(5)
        for helper in helpers:
            helper.join(5)
    assert not execution.is_alive() and not errors and receipts[0].status == 'confirmed'
    assert calls == ['physical_complete', 'guard_exit'] and not raw.exists('source')
    assert owner.statistics()['open_resources'] == 0


class HTTP:
    def __init__(self):
        self.calls = []
    def fetch(self, request):
        self.calls.append(request.method)
        return b'read response'
    __call__ = fetch


@pytest.mark.parametrize('entry', ('fetch', '__call__'))
def test_scoped_http_rejects_non_read_only_request_before_adapter(entry):
    raw, owner = HTTP(), EffectOwner(lambda: None, capacity=10)
    selected = view(raw, owner, role='http')
    request = RequestSpec('https://fixture.example/data', method='POST', read_only=False)
    with pytest.raises(ExecutionFailure, match='http.read_only_request_required'):
        getattr(selected, entry)(request)
    assert not raw.calls
    assert getattr(selected, entry)(replace(request, read_only=True)) == b'read response'
    assert raw.calls == ['POST']


def bad_http(inputs, settings, context):
    return {'value': context.provider('http').fetch_buffered(replace(inputs['request'], read_only=False))}


def escaped_writer(inputs, settings, context):
    selected = context.provider('filestore')
    admitted = intent(selected)
    escaped = []
    def action():
        stage = selected.stage_write('allowed').__enter__()
        stage.stream.write(b'allowed')
        stage.commit('immutable', None)
        escaped.append(stage.stream)
        return proof(admitted)
    receipt = context.effect('storage.write', 'exact', action, resource='allowed', intent=admitted)
    assert receipt.status == 'confirmed' and escaped[0].closed
    escaped[0].write(b'late mutation')
    return {'value': 1}


@pytest.mark.parametrize('handler,role,effects,expected', (
    ('bad_http', 'http', (), 'http.read_only_request_required'),
    ('escaped_writer', 'filestore', ('storage.write',), 'effect.inactive_authority'),
))
def test_sdk_shared_boundary_failure_keeps_its_exact_diagnostic_contract(tmp_path, handler, role, effects, expected):
    raw = HTTP() if role == 'http' else LocalFileStore(str(tmp_path))
    inputs = {'request': RequestSpec('https://fixture.example/data', method='POST')} if role == 'http' else {}
    command = CommandDefinition('command.fixture.boundary',
        inputs={name: PortContract(name, type(value)) for name, value in inputs.items()},
        outputs={'value': PortContract('value')},
        method=MethodRef(__name__ + ':' + handler), required_providers=frozenset((role,)),
        effects=frozenset(effects),
        access_requirements=(AccessRequirement('filestore', 'scope'),) if role == 'filestore' else (
            AccessRequirement('http', 'fetch_buffered', input_name='request'),))
    with StrategyBox(catalog=ActionCatalog({command.id: command}), domains=DomainCatalog({}),
            providers={role: raw}) as box:
        with box.invoke(command.id, inputs=inputs) as result:
            assert result.outcome == 'failed'
            assert expected in result.diagnostic_codes
            assert 'diagnostic.contract_violation' not in result.diagnostic_codes
            if role == 'filestore':
                assert result.effects['exact'].status == 'confirmed'
                assert raw.read_bytes('allowed') == b'allowed'
            else:
                assert not raw.calls
