"""Revoke temporary reader and writer handles with their command invocation."""
from threading import Event, Lock, RLock

from stratbox.core.runtime.access import _Opaque, _ScopedStream, _get, _set
from stratbox.shared.errors.failures import ExecutionFailure


class InvocationResources:
    """Track only open resources so explicit close also releases the registration."""

    def __init__(self):
        self._closed = Event()
        self._lock = Lock()
        self._cleanups = {}

    def check(self):
        if self._closed.is_set():
            raise ExecutionFailure('provider.undeclared', context={'subject': 'command.context'})

    def add(self, cleanup):
        with self._lock:
            self.check()
            token = object()
            self._cleanups[token] = cleanup

        def release():
            with self._lock:
                self._cleanups.pop(token, None)
        return release

    def close(self, error=None):
        with self._lock:
            self._closed.set()
            cleanups = tuple(reversed(self._cleanups.values()))
            self._cleanups.clear()
        failure = error
        for cleanup in cleanups:
            try:
                cleanup(failure)
            except BaseException as cleanup_error:
                if failure is None:
                    failure = cleanup_error
        if error is None and failure is not None:
            raise failure

    def stream(self, stream):
        try:
            return _ScopedStream(stream, guard=self.check, register=self.add)
        except BaseException:
            stream.close()
            raise

    def reader(self, manager):
        return _InvocationReader(manager, self)

    def budget(self, meter):
        return _InvocationBudget(meter, self.check)

    def builder(self, builder, seal):
        try:
            return _InvocationBuilder(builder, self, seal)
        except BaseException:
            builder.close()
            raise


class _InvocationReader(_Opaque):
    __slots__ = ('_manager', '_scope', '_stream', '_release', '_closed')

    def __init__(self, manager, scope):
        for key, value in (('_manager', manager), ('_scope', scope), ('_stream', None),
                           ('_release', None), ('_closed', False)):
            _set(self, key, value)

    def __enter__(self):
        scope, manager = _get(self, '_scope'), _get(self, '_manager')
        scope.check()
        if _get(self, '_stream') is not None or _get(self, '_closed'):
            raise ValueError('Reader context has already been used')
        raw = manager.__enter__()
        stream = _ScopedStream(raw, guard=scope.check)
        _set(self, '_stream', stream)
        try:
            _set(self, '_release', scope.add(_get(self, '_close')))
        except BaseException as error:
            _get(self, '_close')(error)
            raise
        return stream

    def _close(self, error=None):
        if _get(self, '_closed'):
            return None
        stream = _get(self, '_stream')
        with _get(stream, '_lock'):
            if _get(self, '_closed'):
                return None
            _set(self, '_closed', True)
            _set(stream, '_closed', True)
            release = _get(self, '_release')
            try:
                return _get(self, '_manager').__exit__(type(error) if error is not None else None, error,
                                                     error.__traceback__ if error is not None else None)
            finally:
                if release is not None:
                    release()

    def __exit__(self, exc_type, error, traceback):
        return _get(self, '_close')(error)


class _InvocationBuilder(_Opaque):
    __slots__ = ('_builder', '_scope', '_seal', '_release', '_closed', '_lock')
    _operations = frozenset({
        'read', 'write', 'seek', 'tell', 'seekable', 'readable', 'writable', 'flush', 'truncate',
    })

    def __init__(self, builder, scope, seal):
        for key, value in (('_builder', builder), ('_scope', scope), ('_seal', seal),
                           ('_closed', False), ('_lock', RLock())):
            _set(self, key, value)
        _set(self, '_release', scope.add(lambda _: self.close()))

    def __getattr__(self, name):
        if name not in _InvocationBuilder._operations:
            raise AttributeError(name)

        def invoke(*args, **kwargs):
            with _get(self, '_lock'):
                _get(self, '_scope').check()
                return getattr(_get(self, '_builder'), name)(*args, **kwargs)
        return invoke

    @property
    def stream(self):
        _get(self, '_scope').check()
        return self

    def seal(self, **properties):
        with _get(self, '_lock'):
            _get(self, '_scope').check()
            result = _get(self, '_builder').seal(**properties)
            _get(self, '_seal')(result)
            return result

    def close(self):
        with _get(self, '_lock'):
            if not _get(self, '_closed'):
                _set(self, '_closed', True)
                try:
                    _get(self, '_builder').close()
                finally:
                    _get(self, '_release')()

    def __enter__(self):
        _get(self, '_scope').check()
        return self

    def __exit__(self, *exc):
        self.close()


class _InvocationBudget(_Opaque):
    __slots__ = ('_meter', '_check')
    _operations = frozenset({
        'account_output', 'charge', 'check', 'checkpoint', 'remaining', 'seconds_left', 'usage', 'used',
    })

    def __init__(self, meter, check):
        _set(self, '_meter', meter)
        _set(self, '_check', check)

    @property
    def limits(self):
        _get(self, '_check')()
        return _get(self, '_meter').limits

    def __getattr__(self, name):
        if name not in _InvocationBudget._operations:
            raise AttributeError(name)
        operation = getattr(_get(self, '_meter'), name)
        check = _get(self, '_check')

        def invoke(*args, **kwargs):
            check()
            return operation(*args, **kwargs)
        return invoke
