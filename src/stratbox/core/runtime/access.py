"""Declared provider operations bound to revocable, exact effect grants."""
from __future__ import annotations

from collections.abc import Mapping
from dataclasses import dataclass, field
from hashlib import sha256
from pathlib import PurePath
from threading import Event, RLock
from types import MappingProxyType

from stratbox.actions.model.access import CANONICAL_ACCESS_ROLES
from stratbox.core.runtime.file_access import (FILE_MUTATIONS, FILE_READ_OPERATIONS, FileOffer,
    check_file_layout, checked_file_result, file_access_failure)
from stratbox.core.runtime.grants import argument, permits, permits_commit, read_request
from stratbox.core.runtime.http_access import http_operations
from stratbox.core.storage.filestore.ports import QualifiedFileScope
from stratbox.shared.data.codecs.canonical import canonical_tree
from stratbox.shared.data.codecs.immutable import immutable
from stratbox.shared.data.codecs.identity import fingerprint
from stratbox.shared.data.codecs.portable import restore_tree
from stratbox.shared.errors.failures import ExecutionFailure
from stratbox.shared.errors import StratboxValueError
from stratbox.shared.identity import ByteIdentity


@dataclass(frozen=True, slots=True)
class ProviderAccess:
    """Declare complete operations; extension methods return detached values."""
    read_methods: frozenset[str] = frozenset()
    mutations: Mapping[str, frozenset[str]] = field(default_factory=dict)
    reconcilable_methods: frozenset[str] = frozenset()

    def __post_init__(self):
        reads, replay = frozenset(self.read_methods), frozenset(self.reconcilable_methods)
        mutations = {name: frozenset(kinds) for name, kinds in self.mutations.items()}
        names = reads | mutations.keys() | replay
        if (any(not isinstance(name, str) or not name.isidentifier() or name.startswith('_') for name in names)
                or reads & mutations.keys() or not replay <= mutations.keys()
                or any(not kinds or any(not isinstance(kind, str) or not kind or len(kind) > 256
                                       for kind in kinds) for kinds in mutations.values())):
            raise StratboxValueError('provider.capability_missing')
        object.__setattr__(self, 'read_methods', reads)
        object.__setattr__(self, 'mutations', MappingProxyType(mutations))
        object.__setattr__(self, 'reconcilable_methods', replay)


def _access(reads, mutations=None, *, effect=None, replay=()):
    return ProviderAccess(frozenset(reads.split()),
        {name: frozenset((effect,)) for name in mutations.split()} if isinstance(mutations, str) else (mutations or {}),
        frozenset(replay))


_FILE = ProviderAccess(mutations={name: frozenset({'storage.write'}) for name in FILE_MUTATIONS},
    reconcilable_methods=frozenset({'stage_content'}))
_CONTRACTS = MappingProxyType({
    'filestore': _FILE,
    'record_store': _access('describe', 'commit reconcile', effect='records.commit', replay=('reconcile',)),
    'transfer': _access('prepare'),
    'universe': _access('describe slice', {
        'commit': frozenset({'universe.integrate', 'universe.derive'}),
        'reconcile': frozenset({'universe.integrate', 'universe.derive'}),
    }, replay=('reconcile',)),
    'archive_reader': _access('open'),
    'dataset_reader': _access('query storage_scope'),
    'dataset_writer': _access('query storage_scope', 'ingest', effect='dataset.write'),
    'datasets': _access('query storage_scope available', 'ingest', effect='dataset.write'),
    'notification': _access('lookup storage_scope', 'deliver send', effect='notification.deliver'),
    'notification_state': _access('checkpoint preparation_basis pending intent recovery_metadata',
        'prepare acknowledge register', effect='notification.state', replay=('prepare', 'acknowledge')),
    'source_state': _access('read query result links checkpoint retained_references observation_proof_referenced storage_usage recovery_metadata'),
    'effect_state': _access('get page usage recovery_metadata'),
    'lifecycle': _access('', {'observe_change': frozenset(('lifecycle.change',)),
                              'record_publication': frozenset(('publication.record',))}),
    'products': _access('', {
            'commit_product_transition': frozenset(('product.publication',)),
            'register_product_delivery': frozenset(('product.delivery',)),
            'record_product_delivery': frozenset(('product.delivery',)),
        }),
    'http': _access('exchange exchange_into fetch request send'),
    'seasonal_adjustment': _access('adjust'),
    'transcription': _access('transcribe'),
    'secrets': _access('get_secret'),
    'excel_styles': _access('registry'),
})


def _get(value, name):
    return object.__getattribute__(value, name)


def _set(value, name, item):
    object.__setattr__(value, name, item)


class _Opaque:
    """Hide ordinary private-attribute access; this is no Python sandbox."""
    __slots__ = ()

    def __getattribute__(self, name):
        if name.startswith('_') and name not in {'__class__', '__enter__', '__exit__', '__iter__', '__next__', '__call__'}:
            raise AttributeError(name)
        return object.__getattribute__(self, name)

    def __setattr__(self, name, value):
        raise AttributeError(name)


def _metadata(value, *, depth=0):
    if depth > 16:
        raise AttributeError('Provider metadata exceeds the scoped view')
    if value is None or type(value) in (str, bytes, int, float, bool):
        return value
    if isinstance(value, PurePath):
        return PurePath(value)
    if isinstance(value, (tuple, list, set, frozenset)):
        return tuple(_metadata(item, depth=depth + 1) for item in value)
    if isinstance(value, Mapping):
        return immutable({str(key): _metadata(item, depth=depth + 1) for key, item in value.items()})
    raise AttributeError('Mutable provider internals are outside command access')


def _detached(value):
    # The fixed portable vocabulary excludes streams, contexts and arbitrary
    # objects returned by a custom adapter as disguised mutation capabilities.
    try:
        return restore_tree(canonical_tree(value))
    except (ValueError, TypeError) as error:
        raise ExecutionFailure('provider.undeclared', context={'subject': 'provider.result'}) from error


class _Lease:
    __slots__ = ('_active', '_reconciling', '_grant', '_replay', '_register')

    def __init__(self, active, reconciling, kinds, register, *, authorize, replay=False):
        self._active, self._reconciling, self._replay = active, reconciling, replay
        candidates = tuple(grant for grant in active() | (reconciling() if replay else frozenset())
                           if grant.kind in kinds)
        if not candidates:
            raise ExecutionFailure('effect.inactive_authority')
        matches = tuple(grant for grant in candidates if authorize(grant))
        if len(matches) != 1:
            raise ExecutionFailure('effect.identity_conflict')
        self._grant, self._register = matches[0], register

    def current(self):
        current = self._active() | (self._reconciling() if self._replay else frozenset())
        for grant in current:
            if grant == self._grant:
                return grant
        raise ExecutionFailure('effect.inactive_authority')

    def check(self):
        self.current()

    def commit(self, method, args, kwargs):
        if not permits_commit(self.current(), method, args, kwargs):
            raise ExecutionFailure('effect.identity_conflict')

    def register(self, callback):
        self.check()
        if self._register is None:
            raise ExecutionFailure('effect.inactive_authority')
        return self._register(self._grant, callback)

    def complete(self, operation):
        """Keep one admitted complete operation alive through physical return."""
        done, failures = Event(), []
        def finish(error):
            done.wait()
            if failures:
                raise failures[0]
        release = self.register(finish)
        try:
            return operation()
        except BaseException as error:
            failures.append(error)
            raise
        finally:
            done.set()
            release()


class _ScopedStream(_Opaque):
    __slots__ = ('_stream', '_lease', '_closed', '_digest', '_size', '_position', '_lock', '_guard', '_release')
    _READS = frozenset(('read', 'read1', 'readall', 'readinto', 'readinto1', 'readline', 'readlines',
                       'seek', 'tell', 'seekable', 'readable', 'writable', 'isatty'))
    _WRITES = frozenset(('write', 'writelines', 'truncate', 'flush'))

    def __init__(self, stream, lease=None, lock=None, *, guard=lambda: None, register=None):
        _set(self, '_stream', stream)
        _set(self, '_lease', lease)
        _set(self, '_closed', False)
        _set(self, '_digest', sha256() if lease is not None else None)
        _set(self, '_size', 0)
        _set(self, '_position', 0)
        _set(self, '_lock', lock or RLock())
        _set(self, '_guard', guard)
        _set(self, '_release', None if register is None else register(lambda _: _get(self, '_finish')()))

    def __getattr__(self, name):
        if name.startswith('_'):
            raise AttributeError(name)
        stream = _get(self, '_stream')
        if name in _ScopedStream._READS:
            def read(*args, **kwargs):
                with _get(self, '_lock'):
                    if _get(self, '_closed'):
                        raise ValueError('I/O operation on closed file')
                    _get(self, '_guard')()
                    if name == 'writable' and _get(self, '_lease') is None:
                        return False
                    result = getattr(stream, name)(*args, **kwargs)
                    if _get(self, '_lease') is not None:
                        if name == 'seek':
                            _set(self, '_position', result if type(result) is int else None)
                        elif name in {'read', 'read1', 'readall', 'readline'}:
                            position = _get(self, '_position')
                            _set(self, '_position', position + len(result) if position is not None else None)
                        elif name in {'readinto', 'readinto1'}:
                            position = _get(self, '_position')
                            _set(self, '_position', position + result if position is not None and type(result) is int else None)
                        elif name == 'readlines':
                            position = _get(self, '_position')
                            _set(self, '_position', position + sum(map(len, result)) if position is not None else None)
                    return result
            return read
        if name in _ScopedStream._WRITES:
            def mutation(*args, **kwargs):
                with _get(self, '_lock'):
                    _get(self, '_guard')()
                    lease = _get(self, '_lease')
                    if lease is None:
                        if name == 'flush':
                            # TextIOWrapper flushes its binary buffer on close,
                            # including read-only streams. This view has no
                            # writable buffer and never forwards that operation.
                            if args or kwargs:
                                raise TypeError('flush() takes no arguments')
                            if _get(self, '_closed') or getattr(stream, 'closed', False):
                                raise ValueError('I/O operation on closed file')
                            return None
                        raise ExecutionFailure('effect.inactive_authority')
                    grant = lease.current()
                    if name == 'flush':
                        return stream.flush(*args, **kwargs)
                    size = _get(self, '_size')
                    if name == 'truncate':
                        if (args[0] if args else kwargs.get('size', _get(self, '_position'))) != size:
                            raise ExecutionFailure('effect.identity_conflict')
                        return stream.truncate(size)
                    if name == 'writelines':
                        for item in args[0] if args else kwargs['lines']:
                            self.write(item)
                        return None
                    data = args[0] if args else kwargs['data']
                    if (not isinstance(data, (bytes, bytearray, memoryview))
                            or _get(self, '_position') != size
                            or size + len(data) > getattr(getattr(grant.intent, 'identity', None), 'size', -1)):
                        raise ExecutionFailure('effect.identity_conflict')
                    written = stream.write(data)
                    if type(written) is not int or not 0 <= written <= len(data):
                        raise ExecutionFailure('effect.identity_conflict')
                    _get(self, '_digest').update(memoryview(data)[:written])
                    _set(self, '_size', size + written)
                    _set(self, '_position', size + written)
                    return written
            return mutation
        if name == 'closed':
            return bool(_get(self, '_closed') or getattr(stream, 'closed', False))
        if name in {'name', 'mode', 'encoding', 'errors', 'newlines'}:
            _get(self, '_guard')()
            return _metadata(getattr(stream, name))
        raise AttributeError(name)

    def _finish(self):
        with _get(self, '_lock'):
            if not _get(self, '_closed'):
                _set(self, '_closed', True)
                close = getattr(_get(self, '_stream'), 'close', None)
                try:
                    if callable(close):
                        return close()
                finally:
                    release = _get(self, '_release')
                    if release is not None:
                        release()

    def _identity(self):
        return ByteIdentity(_get(self, '_digest').hexdigest(), _get(self, '_size'))

    def close(self):
        with _get(self, '_lock'):
            if _get(self, '_closed') or getattr(_get(self, '_stream'), 'closed', False):
                return None
            lease = _get(self, '_lease')
            if lease is not None:
                lease.check()
            return _get(self, '_finish')()

    def __enter__(self):
        with _get(self, '_lock'):
            _get(self, '_guard')()
            lease = _get(self, '_lease')
            if lease is not None:
                lease.check()
            _get(self, '_stream').__enter__()
            return self

    def __exit__(self, *exc):
        with _get(self, '_lock'):
            if _get(self, '_closed') or getattr(_get(self, '_stream'), 'closed', False):
                return None
            lease = _get(self, '_lease')
            if lease is not None:
                lease.check()
            try:
                return _get(self, '_stream').__exit__(*exc)
            finally:
                _get(self, '_finish')()

    def __iter__(self):
        return self

    def __next__(self):
        with _get(self, '_lock'):
            if _get(self, '_closed'):
                raise ValueError('I/O operation on closed file')
            _get(self, '_guard')()
            lease = _get(self, '_lease')
            if lease is not None:
                lease.check()
            result = next(_get(self, '_stream'))
            position = _get(self, '_position')
            _set(self, '_position', position + len(result) if position is not None else None)
            return result


class _ScopedStage(_Opaque):
    __slots__ = ('_stage', '_lease', '_stream', '_method', '_lock')

    def __init__(self, stage, lease, method, lock):
        _set(self, '_stage', stage)
        _set(self, '_lease', lease)
        _set(self, '_method', method)
        _set(self, '_lock', lock)
        _set(self, '_stream', _ScopedStream(stage.stream, lease, lock) if hasattr(stage, 'stream') else None)

    @property
    def stream(self):
        stream = _get(self, '_stream')
        if stream is None:
            raise AttributeError('stream')
        return stream

    def __getattr__(self, name):
        stage = _get(self, '_stage')
        if name == 'location':
            lease = _get(self, '_lease')
            lease.check()
            location = stage.location
            if callable(location):
                def locate(*args, **kwargs):
                    lease.check()
                    return _metadata(location(*args, **kwargs))
                return locate
            return _metadata(location)
        if name == 'commit':
            def commit(*args, **kwargs):
                with _get(self, '_lock'):
                    lease = _get(self, '_lease')
                    lease.commit(_get(self, '_method'), args, kwargs)
                    stream = _get(self, '_stream')
                    if stream is None or _get(stream, '_identity')() != lease.current().intent.identity:
                        raise ExecutionFailure('effect.identity_conflict')
                    return _detached(stage.commit(*args, **kwargs))
            return commit
        raise AttributeError(name)


class _ScopedManager(_Opaque):
    __slots__ = ('_factory', '_manager', '_lease', '_method', '_stage', '_release', '_entered', '_closed', '_activate', '_deactivate', '_lock')

    def __init__(self, factory, lease, method, activate=None):
        for name, value in (('_factory', factory), ('_manager', None), ('_lease', lease), ('_method', method),
                ('_stage', None), ('_release', None), ('_entered', False), ('_closed', False),
                ('_activate', activate), ('_deactivate', None), ('_lock', RLock())):
            _set(self, name, value)

    def __enter__(self):
        with _get(self, '_lock'):
            return _get(self, '_enter')()

    def _enter(self):
        if _get(self, '_entered') or _get(self, '_closed'):
            raise ExecutionFailure('effect.inactive_authority')
        lease = _get(self, '_lease')
        release = lease.register(lambda error: _get(self, '_finish')(error))
        _set(self, '_release', release)
        try:
            manager = _get(self, '_factory')()
            _set(self, '_manager', manager)
            value = manager.__enter__()
            _set(self, '_entered', True)
            stage = None if value is None else _ScopedStage(value, lease, _get(self, '_method'), _get(self, '_lock'))
            _set(self, '_stage', stage)
            activate = _get(self, '_activate')
            if activate is not None:
                _set(self, '_deactivate', activate(_get(self, '_lock')))
            return stage
        except BaseException as error:
            try:
                _get(self, '_finish')(error)
            finally:
                release()
            raise

    def _finish(self, error=None):
        with _get(self, '_lock'):
            return _get(self, '_finish_locked')(error)

    def _finish_locked(self, error=None):
        if _get(self, '_closed'):
            return None
        _set(self, '_closed', True)
        try:
            deactivate = _get(self, '_deactivate')
            manager = _get(self, '_manager')
            try:
                if deactivate is not None:
                    deactivate()
            finally:
                if manager is not None:
                    result = manager.__exit__(
                        type(error) if error is not None else None, error,
                        error.__traceback__ if error is not None else None)
            return result if manager is not None else None
        finally:
            stage = _get(self, '_stage')
            try:
                if stage is not None and _get(stage, '_stream') is not None:
                    _get(_get(stage, '_stream'), '_finish')()
            finally:
                release = _get(self, '_release')
                if release is not None:
                    release()

    def __exit__(self, exc_type, error, traceback):
        with _get(self, '_lock'):
            if _get(self, '_closed'):
                return None
            _get(self, '_lease').check()
            return _get(self, '_finish')(error)


class ScopedProvider(_Opaque):
    __slots__ = ('_role', '_provider', '_contract', '_active', '_reconciling', '_register', '_declared_effects',
                 '_selection', '_guards', '_guard_lock', '_file_offer', '_declared_reads', '_read_checks',
                 '_listed_paths', '_checkpoint', '_resources', '_canonical_reads')

    def __init__(self, role, provider, *, active_claims, reconciling_claims, register_finalizer, declared_effects,
                 selection, declared_reads, file_offer, read_checks, checkpoint, resources, canonical_reads):
        supplied = getattr(provider, 'command_access', None) if role not in _CONTRACTS else None
        if supplied is not None and not isinstance(supplied, ProviderAccess):
            raise StratboxValueError('provider.capability_missing')
        for name, value in (('_role', role), ('_provider', provider),
                ('_contract', _CONTRACTS.get(role, supplied or ProviderAccess())),
                ('_active', active_claims), ('_reconciling', reconciling_claims),
                ('_register', register_finalizer), ('_declared_effects', declared_effects), ('_selection', selection),
                ('_file_offer', file_offer), ('_declared_reads', declared_reads), ('_read_checks', read_checks),
                ('_checkpoint', checkpoint), ('_resources', resources), ('_canonical_reads', canonical_reads)):
            _set(self, name, value)
        _set(self, '_guards', {})
        _set(self, '_guard_lock', RLock())
        _set(self, '_listed_paths', set() if role == 'filestore' and {'stat', 'enumerate'} <= read_checks.keys() else None)

    def _guarded(self, grant, path):
        with _get(self, '_guard_lock'):
            return bool(_get(self, '_guards').get((grant.effect_id, grant.lease_id, str(PurePath(path)))))

    def _activate_guard(self, lease, path, resource_lock):
        grant = lease.current()
        key = grant.effect_id, grant.lease_id, str(PurePath(path))
        guards, lock, token = _get(self, '_guards'), _get(self, '_guard_lock'), object()
        with lock:
            guards.setdefault(key, {})[token] = resource_lock
        def release():
            with lock:
                retained = guards.get(key)
                if retained is not None:
                    retained.pop(token, None)
                    if not retained:
                        guards.pop(key, None)
        return release

    def _guarded_operation(self, lease, operation):
        grant = lease.current()
        key = grant.effect_id, grant.lease_id, str(PurePath(grant.intent.source).parent)
        guards, lock = _get(self, '_guards'), _get(self, '_guard_lock')
        with lock:
            retained = next(iter(guards.get(key, {}).items()), None)
        if retained is None:
            raise ExecutionFailure('effect.identity_conflict')
        token, resource_lock = retained
        # Guard acquisition order is always resource -> short registry lock.
        # The registry is never held during a provider operation or lock wait.
        with resource_lock:
            lease.check()
            with lock:
                if token not in guards.get(key, {}):
                    raise ExecutionFailure('effect.identity_conflict')
            return operation()

    def _supports_file_read(self, operation):
        _get(self, '_checkpoint')()
        if not isinstance(operation, str) or operation not in _get(self, '_declared_reads'):
            raise file_access_failure(operation, undeclared=True)
        return operation in _get(self, '_file_offer').operations

    def _file_read(self, name, operation):
        if operation not in _get(self, '_declared_reads'):
            def undeclared(*args, **kwargs):
                raise file_access_failure(operation, undeclared=True)
            return undeclared
        offer = _get(self, '_file_offer')
        provider = _get(self, '_provider')
        check = _get(self, '_read_checks').get(operation)
        if operation not in offer.operations:
            def unavailable(*args, **kwargs):
                raise file_access_failure(operation)
            return unavailable
        if operation == 'scope':
            from stratbox.core.materials.references import provider_scope_coordinate
            def storage_scope(location):
                _get(self, '_checkpoint')()
                if check is not None:
                    check(location)
                return fingerprint(provider_scope_coordinate(provider, location,
                    has_storage_scope='storage_scope' in offer.methods))
            return storage_scope
        if operation == 'read':
            method = 'open_read' if 'open_read' in offer.methods else 'open'
            def open_read(location):
                _get(self, '_checkpoint')()
                if check is not None:
                    check(location)
                opener = getattr(provider, method, None)
                if not callable(opener):
                    raise file_access_failure(operation)
                stream = opener(location) if method == 'open_read' else opener(location, 'rb')
                resources = _get(self, '_resources')
                return resources.stream(stream) if resources is not None else _ScopedStream(stream)
            return open_read
        if name not in offer.methods:
            raise AttributeError(name)
        if operation == 'validate_layout':
            def validate_layout(namespace, locations, *, policy):
                _get(self, '_checkpoint')()
                check_file_layout(offer, policy)
                validate = getattr(provider, name, None)
                if not callable(validate):
                    raise file_access_failure(operation)
                return checked_file_result(name, operation, validate(namespace, locations, policy=policy))
            return validate_layout
        def read(*args, **kwargs):
            _get(self, '_checkpoint')()
            path = argument(args, kwargs, 0, 'path')
            if check is not None:
                subject = (argument(args, kwargs, 0, 'effect_id'), argument(args, kwargs, 1, 'intent')
                           ) if operation == 'observe_transition' else path
                check(subject)
            listed = _get(self, '_listed_paths')
            if listed is not None and operation == 'stat' and str(path).replace('\\', '/') not in listed:
                raise file_access_failure(operation, undeclared=True)
            method = getattr(provider, name, None)
            if not callable(method):
                raise file_access_failure(operation)
            result = checked_file_result(name, operation, method(*args, **kwargs))
            if listed is None or operation != 'enumerate':
                return result

            from stratbox.core.storage.filestore.paths import child_path

            def observed():
                for item in result:
                    _get(self, '_checkpoint')()
                    try:
                        child = child_path(str(path), item if name == 'listdir' else item['filename'])
                    except ValueError as error:
                        raise ExecutionFailure('storage.list_protocol') from error
                    if name != 'listdir' and str(PurePath(item['path'])) != str(PurePath(child)):
                        raise ExecutionFailure('storage.list_protocol')
                    listed.add(child)
                    yield item
            return observed()
        return read

    def _file_attribute(self, name):
        if name == 'supports_read':
            return _get(self, '_supports_file_read')
        operation = FILE_READ_OPERATIONS.get(name)
        if operation is not None:
            return _get(self, '_file_read')(name, operation)
        offer = _get(self, '_file_offer')
        if name == 'immutable_replay':
            from stratbox.core.storage.filestore import LocalFileStore
            return (isinstance(_get(self, '_provider'), LocalFileStore)
                and 'stage_content' in offer.methods and offer.metadata.get('immutable_content') is True)
        if name in {'provider_id', 'scope_id', 'immutable_content'}:
            if 'scope' not in _get(self, '_declared_reads'):
                raise file_access_failure('scope', undeclared=True)
            if name in offer.metadata:
                return offer.metadata[name]
            raise AttributeError(name)
        declared = _get(self, '_declared_effects')
        if name in FILE_MUTATIONS and (declared is None or 'storage.write' in declared):
            if name not in offer.methods:
                raise AttributeError(name)
            value = getattr(_get(self, '_provider'), name, None)
            if not callable(value):
                raise AttributeError(name)
            return _get(self, '_mutation')(name, value)
        def undeclared(*args, **kwargs):
            raise file_access_failure(name, undeclared=True)
        return undeclared

    def _mutation(self, name, value):
        role, provider, contract = _get(self, '_role'), _get(self, '_provider'), _get(self, '_contract')
        def mutate(*args, **kwargs):
            _get(self, '_checkpoint')()
            lease = _Lease(_get(self, '_active'), _get(self, '_reconciling'),
                contract.mutations[name], _get(self, '_register'),
                authorize=lambda grant: permits(grant, role, name, args, kwargs, provider,
                    _get(self, '_selection'), guarded=_get(self, '_guarded')),
                replay=name in contract.reconcilable_methods)
            if name in {'stage_write', 'stage_content', 'guard_directory'}:
                activate = (lambda lock: _get(self, '_activate_guard')(lease,
                    args[0] if args else kwargs['path'], lock)) if name == 'guard_directory' else None
                return _ScopedManager(lambda: value(*args, **kwargs), lease, name, activate)
            if name in {'remove_expected', 'rename_expected'}:
                return _get(self, '_guarded_operation')(lease,
                    lambda: lease.complete(lambda: _detached(value(*args, **kwargs))))
            return lease.complete(lambda: _detached(value(*args, **kwargs)))
        return mutate

    def __getattr__(self, name):
        if name.startswith('_') or name in {'provider', 'store', 'root', 'directory', 'path', 'command_access'}:
            raise AttributeError(name)
        _get(self, '_checkpoint')()
        role, provider, contract = _get(self, '_role'), _get(self, '_provider'), _get(self, '_contract')
        if role == 'filestore':
            return _get(self, '_file_attribute')(name)
        if role in {'transfer', 'universe', 'record_store'}:
            check = _get(self, '_read_checks').get(name)
            if check is None or name not in _get(self, '_declared_reads'):
                raise AttributeError(name)
            invoke = getattr(provider, name)
            if name in contract.mutations:
                if not contract.mutations[name] & (_get(self, '_declared_effects') or frozenset()):
                    raise AttributeError(name)
                invoke = _get(self, '_mutation')(name, invoke)

            def bound(request, *args):
                _get(self, '_checkpoint')()
                check(request)
                if role == 'transfer':
                    if len(args) != 1 or args[0] not in {'files', 'zip'}:
                        raise ExecutionFailure('provider.undeclared', context={'subject': name})
                elif role == 'record_store' and name == 'commit':
                    if len(args) != 1:
                        raise ExecutionFailure('provider.undeclared', context={'subject': name})
                elif args:
                    raise ExecutionFailure('provider.undeclared', context={'subject': name})
                result = invoke(request, *args)
                return result if name in contract.mutations else _detached(result)
            return bound
        if role in {'dataset_reader', 'dataset_writer'} and name not in contract.mutations:
            return _get(self, '_dataset_attribute')(name)
        if role in CANONICAL_ACCESS_ROLES and name not in contract.mutations:
            return _get(self, '_canonical_attribute')(name)
        value = getattr(provider, name)
        if not callable(value):
            return _metadata(value)
        if role == 'archive_reader' and name == 'open':
            from stratbox.core.runtime.archive_access import ScopedArchiveManager
            def open_archive(stream, *, limits):
                _get(self, '_checkpoint')()
                return ScopedArchiveManager(value(stream, limits=limits), limits, resources=_get(self, '_resources'))
            return open_archive
        if name in contract.read_methods:
            def read(*args, **kwargs):
                _get(self, '_checkpoint')()
                if role == 'http':
                    read_request(args, kwargs)
                result = value(*args, **kwargs)
                if name == 'open_read':
                    return _ScopedStream(result)
                return _detached(result) if role not in _CONTRACTS else result
            return read
        declared = _get(self, '_declared_effects')
        if name in contract.mutations and (declared is None or contract.mutations[name] & declared):
            return _get(self, '_mutation')(name, value)
        def undeclared(*args, **kwargs):
            raise ExecutionFailure('provider.undeclared', context={'subject': role + '.' + name})
        return undeclared

    def _canonical_attribute(self, name):
        checks = _get(self, '_canonical_reads')
        if name not in checks:
            raise AttributeError(name)
        value = getattr(_get(self, '_provider'), name)
        if not callable(value):
            raise AttributeError(name)
        verify, observe = checks[name]

        def read(*args, **kwargs):
            checkpoint = _get(self, '_checkpoint')
            checkpoint()
            if verify is not None:
                verify(args, kwargs)
            if name == 'processing_evidence':
                kwargs['checkpoint'] = checkpoint
            result = value(*args, **kwargs)
            if observe is not None:
                observe(result, args, kwargs)
            return result
        return read

    def _dataset_attribute(self, name):
        provider, role = _get(self, '_provider'), _get(self, '_role')
        declared = _get(self, '_declared_reads')
        if name in {'provider_id', 'scope_id'} and 'storage_scope' in declared:
            return _metadata(getattr(provider, name))
        if name not in declared:
            def undeclared(*args, **kwargs):
                raise ExecutionFailure('provider.undeclared', context={'subject': role + '.' + name})
            return undeclared
        method = getattr(provider, name)
        if not callable(method):
            raise AttributeError(name)
        check = _get(self, '_read_checks').get(name)
        def read(*args, **kwargs):
            _get(self, '_checkpoint')()
            if check is not None:
                check(argument(args, kwargs, 0, 'reference' if name == 'query' else 'destination'))
            return method(*args, **kwargs)
        return read


class _CallableHTTP(ScopedProvider):
    __slots__ = ()

    def __call__(self, *args, **kwargs):
        _get(self, '_checkpoint')()
        read_request(args, kwargs)
        return _get(self, '_provider')(*args, **kwargs)


class BoundHTTPProvider(_Opaque):
    __slots__ = ('_operations', '_declared', 'accounts_http_budget')

    def __init__(self, adapter, offer, requirements, inputs, *, checkpoint, remaining, budget,
                 routed_only=False, scope_digest=None, exact_destination=False):
        _set(self, '_operations', http_operations(adapter, offer, requirements, inputs,
            checkpoint=checkpoint, remaining=remaining, budget=budget,
            routed_only=routed_only, scope_digest=scope_digest, exact_destination=exact_destination))
        _set(self, '_declared', frozenset(item.operation for item in requirements))
        _set(self, 'accounts_http_budget', getattr(adapter, 'accounts_http_budget', False) is True)

    def __getattr__(self, name):
        if name.startswith('_'):
            raise AttributeError(name)
        operations = _get(self, '_operations')
        if name in operations:
            return operations[name]
        if name in _get(self, '_declared'):
            raise AttributeError(name)

        def undeclared(*args, **kwargs):
            raise ExecutionFailure('provider.undeclared', context={'subject': 'http.' + name})
        return undeclared


class _ScopedFileStore(ScopedProvider, QualifiedFileScope):
    __slots__ = ()


def scoped_provider(role, provider, *, active_claims, reconciling_claims=lambda: frozenset(),
                    register_finalizer=None, declared_effects=None, selection=None,
                    declared_reads=frozenset(), file_offer=None, read_checks=None,
                    checkpoint=lambda: None, resources=None, canonical_reads=None):
    """Expose declared, argument-bound operations and owner-finalized stages."""
    selected = ScopedProvider
    if role == 'filestore':
        selected = _ScopedFileStore
        if file_offer is None:
            file_offer = FileOffer.snapshot(provider)
    elif role == 'http' and callable(provider):
        selected = _CallableHTTP
    return selected(role, provider, active_claims=active_claims, reconciling_claims=reconciling_claims,
        register_finalizer=register_finalizer,
        declared_effects=None if declared_effects is None else frozenset(declared_effects), selection=selection,
        declared_reads=frozenset(declared_reads), file_offer=file_offer, read_checks=read_checks or {},
        checkpoint=checkpoint, resources=resources, canonical_reads=canonical_reads or {})
