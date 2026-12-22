"""Scoped host leases for verified files and verified temporary ZIPs."""
from __future__ import annotations

from contextlib import contextmanager, nullcontext
from dataclasses import asdict, dataclass
from hashlib import sha256
from io import BytesIO
from math import isfinite
from threading import RLock, Timer
from time import monotonic
from uuid import uuid4

from stratbox.core.formats.archives.members import ArchiveError
from stratbox.core.formats.archives.store import ArchiveWriteLimits, encode_zip
from stratbox.core.storage.space.files import _open_source
from stratbox.shared.identity import ByteIdentity, canonical_manifest_bytes
from .scratch import Scratch
from .selection import (MAX_BYTES, MAX_MEMBERS, Folder, FrozenSelection, archive_entries,
                        folder, resolve_selection)

_CHUNK = 1024 * 1024


@dataclass(frozen=True, slots=True)
class OfferDescriptor:
    offer_id: str
    selection_digest: str
    package_digest: str
    mode: str
    count: int
    input_bytes: int
    output_bytes: int
    status: str = 'ready'


def _copy(source, target, identity, checkpoint):
    digest, size = sha256(), 0
    while True:
        checkpoint()
        block = source.read(min(_CHUNK, identity.size - size + 1))
        if not block:
            break
        size += len(block)
        if size > identity.size or (target is not None and target.write(block) != len(block)):
            raise ArchiveError('archive.source_changed')
        digest.update(block)
    if ByteIdentity(digest.hexdigest(), size) != identity:
        raise ArchiveError('archive.source_changed')


class TransferSession:
    """One-use capability for a single authorized selection and a single packaging policy."""
    provider_id = 'space.transfer'

    def __init__(self, selection, auxiliary, store, scratch, mode, compression, limits, output_limit,
                 checkpoint, progress, gate):
        self._gate = gate
        self.scope_id = uuid4().hex
        self.run_id = self.scope_id
        self.selection, self.auxiliary, self.store = selection, auxiliary, store
        self.scratch, self.mode, self.compression = scratch, mode, compression
        self.limits, self.output_limit = limits, output_limit
        self.checkpoint, self.progress = checkpoint, progress
        self.error = self.descriptor = self.payloads = None
        self._lock, self._used = RLock(), False

    def _open(self, ref):
        from .membership import Borrowed, Companion
        if isinstance(ref, (Borrowed, Companion)):
            return BytesIO(ref.bytes())
        if ref is None:
            return BytesIO(self.auxiliary)
        return self.store.open_stream(ref, fallback=True)

    def _stage(self):
        entries = self.selection.entries
        if self.mode == 'zip':
            with (self.scratch.path / 'selection.zip').open('x+b') as sink:
                evidence = encode_zip(entries, sink, open_member=self._open, compression=self.compression,
                    limits=self.limits, max_output_bytes=self.output_limit, checkpoint=self.checkpoint,
                    progress=self.progress)
            return (('selection.zip', evidence.identity),)
        if self.selection.size > self.output_limit:
            raise ArchiveError('archive.output_limit')
        if self.progress is not None:
            self.progress(0)
        for index, entry in enumerate(entries, 1):
            self.checkpoint()
            path = self.scratch.path / entry.name
            path.parent.mkdir(parents=True, exist_ok=True)
            with self._open(entry.source) as stream, path.open('xb') as output:
                _copy(stream, output, entry.identity, self.checkpoint)
            with _open_source(path) as (source, _):
                _copy(source, None, entry.identity, self.checkpoint)
            if self.progress is not None:
                self.progress(index)
        return tuple((item.name, item.identity) for item in entries)

    def prepare(self, selection_digest, mode):
        with self._lock:
            if self._used or selection_digest != self.selection.digest or mode != self.mode:
                raise ValueError('Unbound transfer selection or repeated preparation.')
            self._used = True
        try:
            with self._gate:
                self.checkpoint()
                self.payloads = self._stage()
                size = self.scratch.verify(self.payloads, self.output_limit)
                if self.mode == 'zip' and not 0 < size <= MAX_BYTES:
                    raise ArchiveError('archive.output_limit')
                self.checkpoint()
            policy = [selection_digest, mode, self.compression if mode == 'zip' else None,
                      [(name, unit.sha256, unit.size) for name, unit in self.payloads]]
            self.descriptor = OfferDescriptor(self.scope_id, selection_digest,
                sha256(canonical_manifest_bytes(policy)).hexdigest(), mode, len(self.selection.entries),
                self.selection.size, size)
            return asdict(self.descriptor)
        except BaseException as exc:
            self.error = exc
            raise


def _prepare(space, provider):
    """Keep live resources on the host side of the operation boundary."""
    digest = provider.selection.digest
    if not hasattr(space, '_new_box'):
        # The standalone store API accepts a minimal holder without a managed run owner.
        return provider.prepare(digest, provider.mode)
    from ..session import current_run
    run = current_run(space)
    if run is not None:
        with run.open_box(extra_providers={'transfer': provider}) as box:
            plan = box.prepare('operation.delivery.' + provider.mode, inputs={'selection': digest})

            def verified(result):
                provider.run_id = result.run_id
                descriptor = dict(result.output('offer'))
                if provider.descriptor is None or descriptor != asdict(provider.descriptor):
                    raise ValueError('Unbound transfer descriptor.')
                return descriptor

            try:
                return run.record_prepared(box, plan, 'delivery', verified)
            except BaseException:
                if provider.error is not None:
                    raise provider.error
                raise
    with space._new_box(extra_providers={'transfer': provider}) as box:
        handle = box.submit('operation.delivery.' + provider.mode, inputs={'selection': digest})
        provider.run_id = handle.run_id
        result = None
        try:
            result = handle.result()
            result.require()
            descriptor = dict(result.output('offer'))
            if provider.descriptor is None or descriptor != asdict(provider.descriptor):
                raise ValueError('Unbound transfer descriptor.')
            return descriptor
        except BaseException:
            if provider.error is not None:
                raise provider.error
            raise
        finally:
            if result is not None:
                result.close()


class Download:
    """A host capability, independent of the action result and of the source writer."""

    def __init__(self, provider, root, deadline, checkpoint):
        self.descriptor = provider.descriptor
        self.run_id = provider.run_id
        self.compression = provider.compression if self.descriptor.mode == 'zip' else None
        self.selection = provider.selection
        self._payloads = dict(provider.payloads)
        self._scratch = provider.scratch
        self._root, self._deadline, self._checkpoint = root, deadline, checkpoint
        self._lock, self._streams, self._consumed = RLock(), set(), set()
        self._state, self._closed = 'offered', False
        self.paths = tuple(self._scratch.path / name for name in self._payloads)
        self._timer = Timer(max(0, deadline - monotonic()), self._finish, args=('expired',))
        self._timer.daemon = True
        self._timer.start()

    @property
    def members(self):
        return self.selection.members

    @property
    def sources(self):
        return self.selection.sources

    @property
    def size(self):
        return self.descriptor.output_bytes

    @property
    def path(self):
        if len(self.paths) != 1:
            raise ValueError('Use paths for a multi-file offer.')
        return self.paths[0]

    @property
    def sha256(self):
        if len(self.paths) != 1:
            raise ValueError('Use identities for a multi-file offer.')
        return next(iter(self._payloads.values())).sha256

    @property
    def identities(self):
        return dict(self._payloads)

    @property
    def state(self):
        return self._state

    @property
    def closed(self):
        return self._closed

    @property
    def consumed(self):
        return tuple(name for name in self._payloads if name in self._consumed)

    def _check(self):
        if self._closed or monotonic() >= self._deadline:
            raise ValueError('The download lease has ended.')
        self._checkpoint()

    def chunks(self, name=None):
        """Observe full, hash-checked consumption separately from host acknowledgement."""
        if name is None and len(self.paths) == 1:
            name = next(iter(self._payloads))
        identity = self._payloads[name]
        path = self._scratch.path / name
        digest, total = sha256(), 0
        with self._lock:
            self._check()
            if path.resolve(strict=True) != path:
                raise ValueError('A staged path changed.')
            stream = path.open('rb')
            self._streams.add(stream)
        try:
            while True:
                with self._lock:
                    self._check()
                    block = stream.read(min(_CHUNK, identity.size - total + 1))
                if not block:
                    break
                total += len(block)
                if total > identity.size:
                    raise ValueError('A staged file changed.')
                digest.update(block)
                yield block
            if ByteIdentity(digest.hexdigest(), total) != identity:
                raise ValueError('A staged file changed.')
            with self._lock:
                self._check()
                self._consumed.add(name)
                if len(self._consumed) == len(self._payloads):
                    self._state = 'consumed'
        finally:
            with self._lock:
                stream.close()
                self._streams.discard(stream)

    def plan_send(self, destination, **options):
        from .handoff import plan_send
        return plan_send(self, destination, **options)

    def send(self, destination, **options):
        """Request a durable, explicitly acknowledged handoff to an authorized provider."""
        from .handoff import send
        self._check()
        return send(self, destination, **options)

    def _finish(self, reason):
        with self._lock:
            if self._closed:
                return
            self._closed = True
            if reason != 'closed':
                self._state = reason
            self._timer.cancel()
            try:
                for stream in self._streams:
                    stream.close()
            finally:
                self._scratch.close()

    def close(self):
        self._finish('closed')

    def cancel(self):
        self._finish('cancelled')


@contextmanager
def offer(space, selection, *, operation='operation.delivery.files', compression='deflated',
          max_members=MAX_MEMBERS, max_bytes=MAX_BYTES, max_output_bytes=MAX_BYTES,
          max_scratch_bytes=MAX_BYTES, scratch=None, lifetime=3600, checkpoint=lambda: None,
          progress=None, **options):
    """Stage verified bytes under the writer gate, then release the gate before exposure."""
    if operation not in ('operation.delivery.files', 'operation.delivery.zip'):
        raise ValueError('Expected operation.delivery.files or operation.delivery.zip.')
    mode = operation.rsplit('.', 1)[1]
    if (type(lifetime) not in (int, float) or not isfinite(lifetime) or not 0 < lifetime <= 86400
            or any(type(amount) is not int or not 0 < amount <= MAX_BYTES
                   for amount in (max_output_bytes, max_scratch_bytes))):
        raise ArchiveError('archive.selection_invalid')
    deadline = monotonic() + lifetime

    def check():
        checkpoint()
        if getattr(space, '_closing', False):
            raise InterruptedError('The data space is closing.')
        if monotonic() >= deadline:
            raise TimeoutError('Transfer preparation timed out.')

    lease = external = None
    try:
        with getattr(space, '_gate', nullcontext()):
            check()
            frozen, auxiliary = resolve_selection(space, selection, max_members=max_members,
                max_bytes=max_bytes, checkpoint=check, **options)
            root = space.store.root
            external = Scratch.allocate(root, frozen.space_id, scratch, lifetime)
            from ..session import current_run
            # The managed writer already holds the space gate until Core returns. A worker
            # cannot reenter an RLock owned by the writer. Standalone offers lock as usual.
            gate = nullcontext() if current_run(space) else getattr(space, '_gate', nullcontext())
            provider = TransferSession(frozen, auxiliary, space.store, external, mode, compression,
                ArchiveWriteLimits(members=max_members, input_bytes=max_bytes),
                min(max_output_bytes, max_scratch_bytes), check, progress, gate)
        _prepare(space, provider)
        check()
        lease = Download(provider, root, deadline, checkpoint)
        try:
            yield lease
        except BaseException:
            lease._finish('interrupted')
            raise
    finally:
        if lease is not None:
            lease.close()
        elif external is not None:
            external.close()


def _collection_profile(selection, options):
    from stratbox.sdk.space.contracts import SpaceResult
    if (isinstance(selection, SpaceResult) and 'mode' not in options and 'goal' not in options
            and selection.manifest['task']['name'] in ('dbf_csv', 'cbr_originals')):
        options['mode'] = 'replay'
    return options


def export_zip(space, selection, **options):
    return offer(space, selection, operation='operation.delivery.zip', **_collection_profile(selection, options))


def export_files(space, selection, **options):
    return offer(space, selection, operation='operation.delivery.files', **_collection_profile(selection, options))
