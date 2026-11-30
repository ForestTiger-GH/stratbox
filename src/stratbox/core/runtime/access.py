"""Occurrence-scoped provider operations with revocable mutation authority.

Provider discovery and binding select trusted adapters. Commands receive this
method contract, while external mutations require the same occurrence's live
Effects claim. Returned writers keep that lease and cannot outlive it.
"""
from __future__ import annotations

from collections.abc import Mapping
from dataclasses import dataclass, field
from pathlib import PurePath
from types import MappingProxyType

from stratbox.shared.data.codecs.immutable import immutable
from stratbox.shared.errors.failures import ExecutionFailure
from stratbox.shared.errors import StratboxValueError


@dataclass(frozen=True, slots=True)
class ProviderAccess:
    """Declare read methods and the effect kinds authorizing each mutation."""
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


_FILE_READS = ('read_bytes open_read exists is_file is_dir stat listdir iter_names walk list '
               'current_revision storage_scope directory_identity inspect_file inspect_file_budgeted '
               'validate_named_destination inspect_named_transition checked_file_path')
_FILE_WRITES = ('stage_write stage_content open_write write_bytes create_if_absent replace_if_revision '
                'create_immutable copy move delete remove rmdir rmtree rename makedirs remove_expected '
                'rename_expected record_named_transition apply_named_mutation guard_directory')
_FILE = _access(_FILE_READS, {**{name: frozenset(('storage.write',)) for name in _FILE_WRITES.split()},
                            'compare_and_set': frozenset(('publication.write',))})
_CONTRACTS = MappingProxyType({
    'filestore': _FILE,
    'dataset_reader': _access('query storage_scope'),
    'dataset_writer': _access('query storage_scope', 'ingest', effect='dataset.write'),
    'datasets': _access('query storage_scope', 'ingest', effect='dataset.write'),
    'notification': _access('lookup storage_scope', 'deliver send', effect='notification.deliver'),
    'notification_state': _access('checkpoint preparation_basis pending intent recovery_metadata',
        'prepare acknowledge register', effect='notification.state', replay=('prepare', 'acknowledge')),
    'source_state': _access('read checkpoint has_source_use has_acquisition_evidence '
                          'has_validation_certificate retained_references storage_usage recovery_metadata'),
    'effect_state': _access('get page usage recovery_metadata'),
    'http': _access('exchange exchange_into fetch request send'),
    'seasonal_adjustment': _access('adjust'),
    'secrets': _access('get_secret'),
})


def _metadata(value, *, depth=0):
    if depth > 16:
        raise AttributeError('Provider metadata exceeds the scoped view')
    if value is None or type(value) in (str, bytes, int, float, bool):
        return value
    if isinstance(value, (tuple, list, set, frozenset)):
        return tuple(_metadata(item, depth=depth + 1) for item in value)
    if isinstance(value, Mapping):
        return immutable({str(key): _metadata(item, depth=depth + 1) for key, item in value.items()})
    raise AttributeError('Mutable provider internals are outside command access')


class _Lease:
    __slots__ = ('_active', '_reconciling', '_claims', '_replay')

    def __init__(self, active, reconciling, kinds, *, replay=False):
        self._active, self._reconciling, self._replay = active, reconciling, replay
        current = active() | (reconciling() if replay else frozenset())
        self._claims = frozenset(item for item in current if item[1] in kinds)
        self.check()

    def check(self):
        current = self._active() | (self._reconciling() if self._replay else frozenset())
        if not self._claims & current:
            raise ExecutionFailure('effect.inactive_authority')


class _ScopedStream:
    __slots__ = ('_stream', '_lease')
    _READS = frozenset(('read', 'read1', 'readall', 'readinto', 'readinto1', 'readline', 'readlines',
                       'seek', 'tell', 'seekable', 'readable', 'writable', 'isatty'))
    _WRITES = frozenset(('write', 'writelines', 'truncate', 'flush'))

    def __init__(self, stream, lease=None):
        self._stream, self._lease = stream, lease

    def __getattr__(self, name):
        if name.startswith('_'):
            raise AttributeError(name)
        if name in self._READS:
            return getattr(self._stream, name)
        if name in self._WRITES:
            def mutation(*args, **kwargs):
                if self._lease is None:
                    raise ExecutionFailure('effect.inactive_authority')
                self._lease.check()
                return getattr(self._stream, name)(*args, **kwargs)
            return mutation
        if name in {'closed', 'name', 'mode', 'encoding', 'errors', 'newlines'}:
            return _metadata(getattr(self._stream, name))
        raise AttributeError(name)

    def close(self):
        return self._stream.close()

    def __enter__(self):
        if self._lease is not None:
            self._lease.check()
        self._stream.__enter__()
        return self

    def __exit__(self, *exc):
        return self._stream.__exit__(*exc)

    def __iter__(self):
        return self

    def __next__(self):
        return next(self._stream)


class _ScopedStage:
    __slots__ = ('_stage', '_lease', '_stream')

    def __init__(self, stage, lease):
        self._stage, self._lease = stage, lease
        self._stream = _ScopedStream(stage.stream, lease) if hasattr(stage, 'stream') else None

    @property
    def stream(self):
        if self._stream is None:
            raise AttributeError('stream')
        return self._stream

    def __getattr__(self, name):
        if name == 'location':
            return self._stage.location
        if name == 'commit':
            def commit(*args, **kwargs):
                self._lease.check()
                return self._stage.commit(*args, **kwargs)
            return commit
        raise AttributeError(name)


class _ScopedManager:
    __slots__ = ('_manager', '_lease')

    def __init__(self, manager, lease):
        self._manager, self._lease = manager, lease

    def __enter__(self):
        self._lease.check()
        value = self._manager.__enter__()
        return None if value is None else _ScopedStage(value, self._lease)

    def __exit__(self, *exc):
        return self._manager.__exit__(*exc)


class ScopedProvider:
    __slots__ = ('_role', '_provider', '_contract', '_active', '_reconciling')

    def __init__(self, role, provider, *, active_claims, reconciling_claims):
        self._role, self._provider = role, provider
        supplied = getattr(provider, 'command_access', None)
        if supplied is not None and not isinstance(supplied, ProviderAccess):
            raise StratboxValueError('provider.capability_missing')
        # Built-in role meaning is fixed; extension roles opt into their own
        # explicit public method contract instead of receiving arbitrary calls.
        self._contract = _CONTRACTS.get(role, supplied or ProviderAccess())
        self._active, self._reconciling = active_claims, reconciling_claims

    def __getattr__(self, name):
        if name.startswith('_') or name in {'provider', 'store', 'root', 'directory', 'path', 'command_access'}:
            raise AttributeError(name)
        value = getattr(self._provider, name)
        if not callable(value):
            return _metadata(value)
        if self._role == 'filestore' and name == 'open':
            def open_material(location, mode='rb'):
                if mode not in {'r', 'rb'}:
                    lease = _Lease(self._active, self._reconciling, frozenset(('storage.write',)))
                    return _ScopedStream(value(location, mode), lease)
                return _ScopedStream(value(location, mode))
            return open_material
        if name in self._contract.read_methods:
            def read(*args, **kwargs):
                result = value(*args, **kwargs)
                if name == 'open_read':
                    return _ScopedStream(result)
                if name == 'checked_file_path':
                    return PurePath(result)
                return result
            return read
        if name in self._contract.mutations:
            def mutate(*args, **kwargs):
                lease = _Lease(self._active, self._reconciling, self._contract.mutations[name],
                               replay=name in self._contract.reconcilable_methods)
                result = value(*args, **kwargs)
                if name in {'stage_write', 'stage_content', 'guard_directory'}:
                    return _ScopedManager(result, lease)
                if name == 'open_write':
                    return _ScopedStream(result, lease)
                return result
            return mutate
        def undeclared(*args, **kwargs):
            raise ExecutionFailure('provider.undeclared', context={'subject': self._role + '.' + name})
        return undeclared


class _CallableHTTP(ScopedProvider):
    __slots__ = ()

    def __call__(self, *args, **kwargs):
        return self._provider(*args, **kwargs)


def scoped_provider(role, provider, *, active_claims, reconciling_claims=lambda: frozenset()):
    """Build a declared-role view; the caller owns provider identity binding."""
    selected = _CallableHTTP if role == 'http' and callable(provider) else ScopedProvider
    return selected(role, provider, active_claims=active_claims, reconciling_claims=reconciling_claims)
