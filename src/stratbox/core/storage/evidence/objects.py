"""Finite content-addressed objects with durable publish and verified reads.

The ledger serializes publication, root installation, reads and collection with
one owner lock. Uncommitted objects can become harmless orphans; a committed
reference always follows a durable object publication.
"""
from __future__ import annotations

from dataclasses import dataclass, fields, is_dataclass
from collections import OrderedDict
from collections.abc import Mapping
from hashlib import sha256
import json
import os
from pathlib import Path
import stat
import tempfile
import shutil

from stratbox.shared.data.codecs.canonical import canonical_tree
from stratbox.shared.data.codecs.portable import restore_tree
from stratbox.shared.data.state_evidence import ObjectRef
from stratbox.shared.errors import StratboxValueError, StratboxRuntimeError


_BINARY_KINDS = frozenset({'value.canonical', 'value.chunk'})
_BINARY_PREFIX = b'stratbox.object/1\n'


@dataclass(frozen=True, slots=True)
class _VerifiedObject:
    """Owner-local invalidation metadata, never a replacement content identity."""
    ref: ObjectRef
    epoch: object
    stamp: object
    children: tuple[ObjectRef, ...]
    metadata_bytes: int


def _object_bytes(kind, value):
    if kind in _BINARY_KINDS:
        if not isinstance(value, bytes):
            raise StratboxValueError('evidence.object_corrupt')
        # Binary scientific chunks retain their original bytes. Encoding them
        # as JSON hex strings would double every physical payload allocation.
        return _BINARY_PREFIX + kind.encode('ascii') + b'\n' + value
    return encode({'kind': kind, 'schema': 1, 'value': value})


def encode(value):
    return json.dumps(canonical_tree(value), sort_keys=True, separators=(',', ':'), ensure_ascii=True).encode()


def decode(raw):
    return restore_tree(json.loads(raw))


def references(value):
    """Walk admitted semantic values; never infer references from arbitrary text."""
    if isinstance(value, ObjectRef):
        yield value
    elif isinstance(value, Mapping):
        for key, item in value.items():
            yield from references(key)
            yield from references(item)
    elif isinstance(value, (tuple, list, set, frozenset)):
        for item in value:
            yield from references(item)
    elif is_dataclass(value) and not isinstance(value, type):
        for field in fields(value):
            yield from references(getattr(value, field.name))


def sync_directory(path):
    if os.name != 'nt':
        descriptor = os.open(path, os.O_RDONLY | getattr(os, 'O_DIRECTORY', 0))
        try:
            os.fsync(descriptor)
        finally:
            os.close(descriptor)


class ImmutableObjects:
    def __init__(self, directory, realm, *, max_object_bytes=64 * 1024**2,
                 max_bytes=512 * 1024**2, max_objects=100000, readonly=False, minimum_free_bytes=0,
                 staging_guard=None, max_verified_entries=4096, max_verified_bytes=4 * 1024**2):
        if any(type(value) is not int or value < 1 for value in
                (max_object_bytes, max_bytes, max_objects, max_verified_entries, max_verified_bytes)):
            raise StratboxValueError('evidence.query_invalid')
        self.directory = Path(directory) if directory is not None else None
        self.realm, self.max_object_bytes, self.max_bytes = realm, max_object_bytes, max_bytes
        self.max_objects, self.readonly = max_objects, readonly
        self.reserved_capacity = lambda: (0, 0)
        self.minimum_free_bytes = minimum_free_bytes
        self._memory, self._sizes, self._refs = {}, {}, {}
        # These tickets hold only bounded reference metadata and invalidation
        # stamps. A memory stamp borrows the bytes already owned by _memory;
        # collection drops its ticket before releasing those immutable bytes.
        # New owners, including reopened stores, always start without tickets.
        self._verification_epoch = object()
        self._verified, self._verified_bytes = OrderedDict(), 0
        self.max_verified_entries = min(max_objects, max_verified_entries)
        self.max_verified_bytes = max_verified_bytes
        if self.directory is not None:
            if self.directory.is_symlink():
                raise StratboxValueError('evidence.path_invalid')
            if not readonly:
                self.directory.mkdir(parents=True, exist_ok=True)
            if self.directory.exists():
                recovered_stages = 0
                for path in self.directory.iterdir():
                    if path.is_symlink() or not path.is_file():
                        raise StratboxValueError('evidence.path_invalid')
                    if path.name.startswith('.stage-'):
                        if staging_guard is not None and not readonly:
                            if recovered_stages >= 1:
                                raise StratboxRuntimeError('evidence.capacity_exhausted')
                            with staging_guard():
                                # This name can never be a canonical ObjectRef.
                                # The owner fence proves its writer is gone.
                                # An interrupted hard-link publication may
                                # leave this name and the final digest pointing
                                # to the same inode; preserve the digest name.
                                if path.is_symlink() or not path.is_file():
                                    raise StratboxValueError('evidence.path_invalid')
                                path.unlink()
                                sync_directory(self.directory)
                            recovered_stages += 1
                            continue
                        # Interrupted staging has no references and remains charged
                        # until bounded maintenance explicitly removes it.
                        self._sizes[path.name] = path.stat().st_size
                    elif len(path.name) == 64 and all(c in '0123456789abcdef' for c in path.name):
                        self._sizes[path.name] = path.stat().st_size
                    else:
                        raise StratboxValueError('evidence.path_invalid')
                    if len(self._sizes) > max_objects:
                        raise StratboxRuntimeError('evidence.capacity_exhausted')
        self.bytes_used = sum(self._sizes.values())
        if self.bytes_used > self.max_bytes:
            raise StratboxRuntimeError('evidence.capacity_exhausted')

    def _read(self, ref):
        if not isinstance(ref, ObjectRef):
            raise StratboxValueError('evidence.reference_invalid')
        if ref.realm != self.realm:
            raise StratboxValueError('evidence.realm_mismatch')
        if ref.size > self.max_object_bytes:
            raise StratboxValueError('evidence.object_limit')
        if self.directory is None:
            raw = self._memory.get(ref.digest)
            if raw is None:
                raise StratboxValueError('evidence.object_missing')
        else:
            path = self.directory / ref.digest
            try:
                descriptor = os.open(path, os.O_RDONLY | getattr(os, 'O_NOFOLLOW', 0))
            except FileNotFoundError as error:
                raise StratboxValueError('evidence.object_missing') from error
            except OSError as error:
                raise StratboxValueError('evidence.path_invalid') from error
            with os.fdopen(descriptor, 'rb') as stream:
                info = os.fstat(stream.fileno())
                if not stat.S_ISREG(info.st_mode):
                    raise StratboxValueError('evidence.path_invalid')
                if info.st_size != ref.size:
                    raise StratboxValueError('evidence.object_corrupt')
                raw = stream.read(ref.size + 1)
        if len(raw) != ref.size or sha256(raw).hexdigest() != ref.digest:
            raise StratboxValueError('evidence.object_corrupt')
        return raw

    def get(self, ref, *, max_bytes=None):
        if not isinstance(ref, ObjectRef):
            raise StratboxValueError('evidence.reference_invalid')
        if max_bytes is not None and (type(max_bytes) is not int or max_bytes < 1):
            raise StratboxValueError('evidence.query_invalid')
        if max_bytes is not None and ref.size > max_bytes:
            raise StratboxValueError('evidence.object_limit')
        raw = self._read(ref)
        return self._decode_object(ref, raw)

    @staticmethod
    def _decode_object(ref, raw):
        if ref.kind in _BINARY_KINDS:
            prefix = _BINARY_PREFIX + ref.kind.encode('ascii') + b'\n'
            if ref.schema != 1 or not raw.startswith(prefix):
                raise StratboxValueError('evidence.object_corrupt')
            return raw[len(prefix):]
        try:
            envelope = decode(raw)
            if (set(envelope) != {'kind', 'schema', 'value'} or envelope['kind'] != ref.kind
                    or envelope['schema'] != ref.schema):
                raise StratboxValueError('evidence.object_corrupt')
            return envelope['value']
        except (ValueError, TypeError, KeyError) as error:
            raise StratboxValueError('evidence.object_corrupt') from error

    def _object_stamp(self, ref):
        if not isinstance(ref, ObjectRef):
            raise StratboxValueError('evidence.reference_invalid')
        if ref.realm != self.realm:
            raise StratboxValueError('evidence.realm_mismatch')
        if ref.size > self.max_object_bytes:
            raise StratboxValueError('evidence.object_limit')
        if ref.digest not in self._sizes:
            return None
        if self._sizes[ref.digest] != ref.size:
            raise StratboxValueError('evidence.object_corrupt')
        if self.directory is None:
            raw = self._memory.get(ref.digest)
            if raw is None:
                raise StratboxValueError('evidence.object_missing')
            if not isinstance(raw, bytes) or len(raw) != ref.size:
                raise StratboxValueError('evidence.object_corrupt')
            return raw
        try:
            info = (self.directory / ref.digest).lstat()
        except FileNotFoundError as error:
            # The inventory retains externally removed objects. Only the
            # owner's successful collector removes their inventory entries.
            raise StratboxValueError('evidence.object_missing') from error
        except OSError as error:
            raise StratboxValueError('evidence.path_invalid') from error
        if not stat.S_ISREG(info.st_mode):
            raise StratboxValueError('evidence.path_invalid')
        if info.st_size != ref.size:
            raise StratboxValueError('evidence.object_corrupt')
        return (info.st_dev, info.st_ino, info.st_size, info.st_mtime_ns, info.st_ctime_ns)

    def _same_stamp(self, left, right):
        # A strong borrowed bytes reference prevents object-id reuse. It never
        # copies the payload or grants it a GC root of its own.
        return left is right if self.directory is None else left == right

    @staticmethod
    def _reference_cost(ref):
        # Conservative metadata charge for the reference, its scalar fields,
        # tuple/dictionary slots and ticket bookkeeping. Payload bytes remain
        # charged exactly once by the immutable-object owner.
        return 1024 + len(ref.kind) + len(ref.digest) + len(ref.realm)

    def _forget_verified(self, digest):
        previous = self._verified.pop(digest, None)
        if previous is not None:
            self._verified_bytes -= previous.metadata_bytes

    def _verified_children(self, ref, stamp):
        ticket = self._verified.get(ref.digest)
        if (ticket is not None and ticket.epoch is self._verification_epoch
                and ticket.ref == ref and self._same_stamp(ticket.stamp, stamp)):
            self._verified.move_to_end(ref.digest)
            return iter(ticket.children)
        self._forget_verified(ref.digest)
        # Both durable bytes and their object envelope are checked before a
        # ticket is installed. Public get/read never consult these tickets.
        value = self.get(ref)
        after = self._object_stamp(ref)
        if after is None or not self._same_stamp(stamp, after):
            raise StratboxValueError('evidence.object_corrupt')
        children, size = [], self._reference_cost(ref)
        for child in references(value):
            size += self._reference_cost(child)
            if size > self.max_verified_bytes:
                # A wide object still has a bounded full-verification path;
                # it cannot force an oversized ticket into the cache.
                return references(value)
            children.append(child)
        if size > self.max_verified_bytes:
            return iter(children)
        while self._verified and (len(self._verified) >= self.max_verified_entries
                or self._verified_bytes + size > self.max_verified_bytes):
            self._forget_verified(next(iter(self._verified)))
        ticket = _VerifiedObject(ref, self._verification_epoch, after, tuple(children), size)
        self._verified[ref.digest] = ticket
        self._verified_bytes += size
        return iter(ticket.children)

    def verify_owned_closure(self, roots, *, allow_collected=False):
        """Verify an internal publication closure using bounded live tickets.

        Stamps only invalidate prior SHA/schema verification. This entrance is
        for preparation and atomic root publication while the journal owner
        lock is held; canonical reads, integrity checks and recovery use get
        and closure and therefore freshly validate every body.
        """
        seen, active, complete = {}, set(), True

        def visit(ref, depth=0):
            nonlocal complete
            if not isinstance(ref, ObjectRef):
                raise StratboxValueError('evidence.reference_invalid')
            if depth > 128:
                raise StratboxValueError('evidence.object_limit')
            if ref.digest in active:
                raise StratboxValueError('evidence.manifest_invalid')
            if ref.digest in seen:
                if seen[ref.digest] != ref:
                    raise StratboxValueError('evidence.object_corrupt')
                return
            if len(seen) + len(active) >= self.max_objects:
                raise StratboxValueError('evidence.object_limit')
            stamp = self._object_stamp(ref)
            if stamp is None:
                if not allow_collected:
                    raise StratboxValueError('evidence.object_missing')
                complete = False
                seen[ref.digest] = ref
                return
            active.add(ref.digest)
            for child in self._verified_children(ref, stamp):
                visit(child, depth + 1)
            active.remove(ref.digest)
            seen[ref.digest] = ref

        for root in roots:
            visit(root)
        return complete

    def verification_usage(self):
        return {'entries':len(self._verified), 'metadata_bytes':self._verified_bytes,
            'max_entries':self.max_verified_entries, 'max_metadata_bytes':self.max_verified_bytes}

    def prepare_object(self, kind, value):
        """Capture one exact immutable envelope for planning and publication."""
        raw = _object_bytes(kind, value)
        if len(raw) > self.max_object_bytes:
            raise StratboxValueError('evidence.object_limit')
        return ObjectRef(kind, 1, sha256(raw).hexdigest(), len(raw), self.realm), raw

    def reference(self, kind, value):
        return self.prepare_object(kind, value)[0]

    def put(self, kind, value):
        ref, raw = self.prepare_object(kind, value)
        self.put_raw(ref, raw)
        return ref

    def publish_prepared(self, ref, raw):
        """Publish captured bytes or verify the unchanged owned object once.

        An existing object is checked by its exact reference and live ticket;
        rehashing an unused copy of the same prepared bytes adds no evidence.
        Only the owner's inventory miss permits create-only republication.
        """
        if self.readonly:
            raise StratboxValueError('evidence.readonly')
        stamp = self._object_stamp(ref)
        if stamp is None:
            self.put_raw(ref, raw)
        else:
            self._verified_children(ref, stamp)
        return ref

    def put_raw(self, ref, raw):
        if self.readonly:
            raise StratboxValueError('evidence.readonly')
        if not isinstance(ref, ObjectRef):
            raise StratboxValueError('evidence.reference_invalid')
        if not isinstance(raw, bytes):
            raise StratboxValueError('evidence.object_corrupt')
        if ref.realm != self.realm:
            raise StratboxValueError('evidence.realm_mismatch')
        if len(raw) != ref.size or sha256(raw).hexdigest() != ref.digest:
            raise StratboxValueError('evidence.object_corrupt')
        if len(raw) > self.max_object_bytes:
            raise StratboxValueError('evidence.object_limit')
        if ref.digest in self._sizes:
            if self._read(ref) != raw:
                raise StratboxValueError('evidence.object_corrupt')
            self._refs[ref.digest] = ref
            self._verified_children(ref, self._object_stamp(ref))
            return
        reserved_objects, reserved_bytes = self.reserved_capacity()
        if len(self._sizes) + reserved_objects >= self.max_objects or self.bytes_used + len(raw) + reserved_bytes > self.max_bytes:
            raise StratboxRuntimeError('evidence.capacity_exhausted')
        if self.directory is None:
            self._memory[ref.digest] = raw
        else:
            if shutil.disk_usage(self.directory).free < self.minimum_free_bytes + len(raw):
                raise StratboxRuntimeError('evidence.physical_capacity_exhausted')
            descriptor, name = tempfile.mkstemp(dir=self.directory, prefix='.stage-')
            temporary = Path(name)
            try:
                with os.fdopen(descriptor, 'wb') as stream:
                    stream.write(raw)
                    stream.flush()
                    os.fsync(stream.fileno())
                # Create-only publish: existing immutable bytes are never replaced.
                try:
                    os.link(temporary, self.directory / ref.digest)
                except FileExistsError:
                    if self._read(ref) != raw:
                        raise StratboxValueError('evidence.object_corrupt')
                temporary.unlink()
                sync_directory(self.directory)
            finally:
                temporary.unlink(missing_ok=True)
        self._sizes[ref.digest] = len(raw)
        self._refs[ref.digest] = ref
        self.bytes_used += len(raw)
        self._verified_children(ref, self._object_stamp(ref))

    def manifest(self, kind, items, *, chunk_size=128):
        """Fixed fanout chunks keep root documents bounded for large groups."""
        if type(chunk_size) is not int or not 2 <= chunk_size <= 128:
            raise StratboxValueError('evidence.query_invalid')
        refs, chunk, count = [], [], 0
        for item in items:
            count += 1
            if count > self.max_objects:
                raise StratboxRuntimeError('evidence.capacity_exhausted')
            chunk.append(item)
            if len(chunk) == chunk_size:
                refs.append(self.put(kind + '.chunk', tuple(chunk)))
                chunk = []
        if chunk:
            refs.append(self.put(kind + '.chunk', tuple(chunk)))
        # A tree handles manifests above one fanout without a wide root object.
        depth = 0
        while len(refs) > chunk_size:
            if depth >= 8:
                raise StratboxValueError('evidence.object_limit')
            refs = [self.put('manifest.branch', tuple(refs[i:i + chunk_size]))
                    for i in range(0, len(refs), chunk_size)]
            depth += 1
        return self.put(kind, {'count': count, 'depth': depth, 'chunks': tuple(refs)})

    def members(self, ref, *, max_read_bytes=None):
        maximum = self.max_bytes if max_read_bytes is None else max_read_bytes
        if type(maximum) is not int or maximum < 1:
            raise StratboxValueError('evidence.query_invalid')
        remaining = maximum
        def read(part, kind):
            nonlocal remaining
            if not isinstance(part, ObjectRef) or part.kind != kind:
                raise StratboxValueError('evidence.manifest_invalid')
            if part.size > remaining:
                raise StratboxValueError('evidence.object_limit')
            remaining -= part.size
            return self.get(part)
        if not isinstance(ref, ObjectRef):
            raise StratboxValueError('evidence.manifest_invalid')
        value = read(ref, ref.kind)
        if (not isinstance(value, Mapping) or set(value) != {'count', 'depth', 'chunks'}
                or type(value['count']) is not int or not 0 <= value['count'] <= self.max_objects
                or type(value['depth']) is not int or not 0 <= value['depth'] <= 8
                or not isinstance(value['chunks'], tuple) or len(value['chunks']) > 128):
            raise StratboxValueError('evidence.manifest_invalid')
        count = 0
        def walk(part, depth):
            items = read(part, 'manifest.branch' if depth else ref.kind + '.chunk')
            if not isinstance(items, tuple) or not 1 <= len(items) <= 128:
                raise StratboxValueError('evidence.manifest_invalid')
            if depth:
                for child in items:
                    yield from walk(child, depth - 1)
            else:
                yield from items
        for chunk in value['chunks']:
            for member in walk(chunk, value['depth']):
                count += 1
                if count > value['count']:
                    raise StratboxValueError('evidence.manifest_invalid')
                yield member
        if count != value['count']:
            raise StratboxValueError('evidence.manifest_invalid')

    def closure(self, roots):
        seen, active = {}, set()
        def visit(ref, depth=0):
            if depth > 128:
                raise StratboxValueError('evidence.object_limit')
            if ref.digest in active:
                raise StratboxValueError('evidence.manifest_invalid')
            if ref.digest in seen:
                if seen[ref.digest] != ref:
                    raise StratboxValueError('evidence.object_corrupt')
                return
            if len(seen) >= self.max_objects:
                raise StratboxValueError('evidence.object_limit')
            active.add(ref.digest)
            value = self.get(ref)
            for child in references(value):
                yield from visit(child, depth + 1)
            active.remove(ref.digest)
            seen[ref.digest] = ref
            yield ref
        for root in roots:
            yield from visit(root)

    def collect(self, protected, *, limit):
        if self.readonly:
            raise StratboxValueError('evidence.readonly')
        if type(limit) is not int or limit < 1:
            raise StratboxValueError('evidence.query_invalid')
        deleted, size = 0, 0
        for digest in tuple(self._sizes):
            if digest in protected:
                continue
            if deleted >= limit:
                break
            if self.directory is not None:
                path = self.directory / digest
                if path.is_symlink():
                    raise StratboxValueError('evidence.path_invalid')
                try:
                    descriptor = os.open(path,os.O_RDONLY | getattr(os,'O_NOFOLLOW',0))
                except OSError as error:
                    raise StratboxValueError('evidence.path_invalid') from error
                with os.fdopen(descriptor,'rb') as stream:
                    info = os.fstat(stream.fileno())
                    if not stat.S_ISREG(info.st_mode) or info.st_size != self._sizes[digest]:
                        raise StratboxValueError('evidence.object_corrupt')
                    if not digest.startswith('.stage-'):
                        observed = sha256()
                        while block := stream.read(65536):
                            observed.update(block)
                        if observed.hexdigest() != digest:
                            raise StratboxValueError('evidence.object_corrupt')
                    current = path.lstat()
                    if (current.st_dev,current.st_ino,current.st_size) != (info.st_dev,info.st_ino,info.st_size):
                        raise StratboxValueError('evidence.path_invalid')
                path.unlink()
            self._forget_verified(digest)
            if self.directory is None:
                self._memory.pop(digest, None)
            size += self._sizes.pop(digest)
            self._refs.pop(digest, None)
            deleted += 1
        self.bytes_used -= size
        if deleted and self.directory is not None:
            sync_directory(self.directory)
        return {'objects_deleted': deleted, 'bytes_reclaimed': size}
