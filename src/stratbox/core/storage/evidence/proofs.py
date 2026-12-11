"""Share immutable proof bodies independently of accepted-use occurrences.

Planning is pure: it returns content-addressed bodies for the ledger owner to
publish before its transaction. Reading expands only those named proof fields,
with one aggregate byte budget for their complete manifest traversal.
"""
from __future__ import annotations

from collections import OrderedDict
from collections.abc import Mapping
from dataclasses import dataclass, fields, is_dataclass
from datetime import date, datetime, time, timedelta, timezone
from decimal import Decimal
import sys

from stratbox.shared.data.codecs.immutable import immutable
from stratbox.shared.data.codecs.registry import standard_type_registry
from stratbox.shared.data.state_evidence import ObjectRef
from stratbox.shared.errors import StratboxRuntimeError, StratboxValueError


AUTHORITY_FIELD = 'authority_witnesses'
_FIELDS = (
    'source_uses', 'trusted_source_uses', 'assessment', 'processing_basis',
    'certificate_ids', 'trusted_validation_certificates', 'certificate_dependencies',
    'component_bindings', 'authority_reads', 'authority_queries', 'dependency_uses',
    'input_bindings', 'structural_binding', 'basis_uses', 'qualification_claims', 'change_receipts',
    'required_input_qualifications', AUTHORITY_FIELD,
)
PROOF_FIELDS = frozenset(_FIELDS)
_FANOUT = 128
_MAX_DEPTH = 8
_VALUE = 'proof.value'
_SEQUENCE = 'proof.sequence'
_BRANCH = 'proof.branch'
_CACHE_NODES = 100000


def _identity_key(value):
    """A bounded lookup hint; exact identity comparison resolves collisions."""
    signature, nodes = 1469598103934665603, 0
    def visit(item, depth=0):
        nonlocal signature, nodes
        nodes += 1
        if nodes > _CACHE_NODES or depth > 128:
            return False
        if type(item) is tuple:
            signature = ((signature ^ len(item)) * 1099511628211) & ((1 << 64) - 1)
            for part in item:
                if not visit(part, depth + 1):
                    return False
            signature = ((signature ^ 0xff) * 1099511628211) & ((1 << 64) - 1)
        else:
            signature = ((signature ^ id(item)) * 1099511628211) & ((1 << 64) - 1)
        return True
    return (type(value), signature) if visit(value) else None


def _same_identity(left, right):
    if left is right:
        return True
    return (type(left) is tuple and type(right) is tuple and len(left) == len(right)
        and all(_same_identity(a, b) for a, b in zip(left, right)))


def _scalar_key(value):
    """Content lookup only for compiler-owned tuples of exact scalar tokens."""
    signature, nodes = 1469598103934665603, 0
    def visit(item, depth=0):
        nonlocal signature, nodes
        nodes += 1
        if nodes > _CACHE_NODES or depth > 128:
            return False
        if type(item) is tuple:
            signature = ((signature ^ len(item)) * 1099511628211) & ((1 << 64) - 1)
            for part in item:
                if not visit(part, depth + 1):
                    return False
            signature = ((signature ^ 0xff) * 1099511628211) & ((1 << 64) - 1)
        elif item is None or type(item) in {str, int, bool}:
            signature = ((signature ^ hash((type(item), item))) * 1099511628211) & ((1 << 64) - 1)
        else:
            return False
        return True
    return ('scalar_tokens', type(value), signature) if visit(value) else None


def _same_scalars(left, right):
    if type(left) is tuple and type(right) is tuple:
        return len(left) == len(right) and all(_same_scalars(a, b) for a, b in zip(left, right))
    return type(left) is type(right) and (left is None or type(left) in {str, int, bool}) and left == right


def _immutable_size(value, maximum):
    """Prove deep immutability and charge the complete retained input graph.

    A frozen dataclass may contain a mutable coverage/evidence mapping. Such a
    value never receives an identity memo. Mapping proxies are also excluded:
    their backing dictionaries may still belong to somebody else.
    """
    registry = standard_type_registry()
    pending, seen, size = [(value, 0)], set(), 0
    while pending:
        item, depth = pending.pop()
        if id(item) in seen:
            continue
        if depth > 128 or len(seen) >= _CACHE_NODES:
            return None
        seen.add(id(item))
        kind = type(item)
        if item is None or kind in {str, int, bool, float, bytes, Decimal, date, timedelta}:
            children = ()
        elif kind in {datetime, time} and (item.tzinfo is None or type(item.tzinfo) is timezone):
            children = ()
        elif kind in {tuple, frozenset}:
            children = item
        elif (is_dataclass(item) and not isinstance(item, type) and kind in registry.by_class
                and kind.__dataclass_params__.frozen):
            children = (getattr(item, field.name) for field in fields(item))
            if hasattr(item, '__dict__'):
                size += sys.getsizeof(item.__dict__)
        else:
            return None
        size += sys.getsizeof(item)
        if size > maximum:
            return None
        for child in children:
            if len(pending) >= _CACHE_NODES:
                return None
            pending.append((child, depth + 1))
    return size


@dataclass(frozen=True, slots=True)
class _PlannedProof:
    kind: str
    value: object
    ref: ObjectRef
    raw: bytes


@dataclass(frozen=True, slots=True)
class _Memo:
    value: object
    root: ObjectRef
    bodies: tuple[_PlannedProof, ...]
    size: int


class ProofPlanner:
    """Bounded owner-local reuse of immutable proof encoding, without authority.

    The journal serializes this planner under its owner lock. Cache entries
    retain exact immutable input objects, so Python id reuse cannot match an
    old proof. A small streaming tuple signature avoids copied leaf-id vectors;
    every hit also checks the original tuple structure by identity alone.
    """
    def __init__(self, objects, *, max_entries=1024, max_objects=4096, max_bytes=16 * 1024**2):
        if any(type(limit) is not int or limit < 1 for limit in (max_entries, max_objects, max_bytes)):
            raise StratboxValueError('evidence.query_invalid')
        self.objects = objects
        self.max_entries = min(max_entries, objects.max_objects)
        self.max_objects = min(max_objects, objects.max_objects)
        self.max_bytes = min(max_bytes, objects.max_bytes)
        self._memo, self._bytes, self._objects = OrderedDict(), 0, 0
        self._hits = self._misses = self._evictions = self._encoded_bytes = 0

    def clear(self):
        self._memo.clear()
        self._bytes = self._objects = 0

    def usage(self):
        return dict(entries=len(self._memo), objects=self._objects, bytes=self._bytes,
            max_entries=self.max_entries, max_objects=self.max_objects, max_bytes=self.max_bytes,
            hits=self._hits, misses=self._misses, evictions=self._evictions,
            encoded_bytes=self._encoded_bytes)

    def _forget(self, key):
        previous = self._memo.pop(key, None)
        if previous is not None:
            self._bytes -= previous.size
            self._objects -= len(previous.bodies)

    def describe(self, original, *, scalar_tokens=False):
        key_for = _scalar_key if scalar_tokens else _identity_key
        same = _same_scalars if scalar_tokens else _same_identity
        key = key_for(original)
        cached = self._memo.get(key) if key is not None else None
        if cached is not None and same(original, cached.value):
            self._hits += 1
            self._memo.move_to_end(key)
            return cached.root, cached.bodies
        self._misses += 1
        retained_size = _immutable_size(original, self.max_bytes) if key is not None else None
        value = original if retained_size is not None else immutable(original)
        planned, local = {}, {}

        def add(kind, body):
            identity = key_for(body) if retained_size is not None else None
            previous = local.get((kind, identity)) if identity is not None else None
            if previous is not None and same(body, previous.value):
                return previous.ref
            ref, raw = self.objects.prepare_object(kind, body)
            self._encoded_bytes += len(raw)
            if ref not in planned:
                if len(planned) >= self.objects.max_objects:
                    raise StratboxRuntimeError('evidence.capacity_exhausted')
                # Mutable nested dataclass fields are detached by decoding the
                # captured immutable envelope, not by trusting frozen=True.
                captured = body if retained_size is not None else self.objects._decode_object(ref, raw)
                planned[ref] = _PlannedProof(kind, captured, ref, raw)
            if identity is not None:
                local[(kind, identity)] = planned[ref]
            return ref

        if not isinstance(value, tuple) or len(value) <= _FANOUT:
            root = add(_VALUE, value)
        else:
            refs = tuple(add(_VALUE, value[offset:offset + _FANOUT])
                for offset in range(0, len(value), _FANOUT))
            depth = 0
            while len(refs) > _FANOUT:
                if depth >= _MAX_DEPTH:
                    raise StratboxValueError('evidence.object_limit')
                refs = tuple(add(_BRANCH, refs[offset:offset + _FANOUT])
                    for offset in range(0, len(refs), _FANOUT))
                depth += 1
            root = add(_SEQUENCE, immutable({'count':len(value), 'depth':depth, 'chunks':refs}))
        bodies = tuple(planned.values())
        if retained_size is not None:
            # Charge retained input graphs, encoded staging bytes, generated
            # chunk/branch containers and conservative per-object bookkeeping.
            size = retained_size + 512 + sum(len(body.raw) + 1024 + sys.getsizeof(body.value)
                + (512 + sys.getsizeof(body.value['chunks']) if body.kind == _SEQUENCE else 0)
                for body in bodies)
            if size <= self.max_bytes and len(bodies) <= self.max_objects:
                self._forget(key)
                while self._memo and (len(self._memo) >= self.max_entries
                        or self._bytes + size > self.max_bytes or self._objects + len(bodies) > self.max_objects):
                    self._evictions += 1
                    self._forget(next(iter(self._memo)))
                self._memo[key] = _Memo(original, root, bodies, size)
                self._bytes += size
                self._objects += len(bodies)
        return root, bodies

    def record(self, original):
        if not isinstance(original, Mapping) or 'proof_refs' in original:
            raise StratboxValueError('evidence.manifest_invalid')
        # Extract proof fields before freezing the small occurrence envelope;
        # freezing each complete record would destroy shared tuple identities.
        compact = dict(immutable({name:value for name, value in original.items() if name not in _FIELDS}))
        planned, proof_refs = {}, {}
        for name in _FIELDS:
            if name not in original:
                continue
            root, bodies = self.describe(original[name], scalar_tokens=name == AUTHORITY_FIELD)
            proof_refs[name] = root
            for body in bodies:
                if body.ref not in planned:
                    if len(planned) >= self.objects.max_objects:
                        raise StratboxRuntimeError('evidence.capacity_exhausted')
                    planned[body.ref] = body
        if proof_refs:
            compact['proof_refs'] = immutable(proof_refs)
        return compact, tuple(planned.values())

    def publish(self, planned):
        for body in planned:
            self.objects.publish_prepared(body.ref, body.raw)

    @staticmethod
    def expand(compact, planned, *, max_bytes):
        class PreparedObjects:
            def __init__(self):
                self.values = {body.ref:body.value for body in planned}
            def get(self, ref, *, max_bytes=None):
                if ref not in self.values or max_bytes is not None and ref.size > max_bytes:
                    raise StratboxValueError('evidence.manifest_invalid')
                return self.values[ref]
        return expand_record(compact, PreparedObjects(), max_bytes=max_bytes)


def plan_record(original: Mapping, objects):
    """Return a compact record and deduplicated child-before-parent bodies.

The supplied store's ``prepare_object`` method captures each exact envelope; this
function never writes to it. Small vectors share the same object representation
as leaves of larger vectors, so an unchanged prefix can remain shared as a
proof set grows. Accepted-use references remain data, never traversal targets.
"""
    compact, planned = ProofPlanner(objects).record(original)
    return compact, tuple((body.kind, body.value, body.ref) for body in planned)


class _ProofReader:
    def __init__(self, objects, maximum):
        if type(maximum) is not int or maximum < 0:
            raise StratboxValueError('evidence.query_invalid')
        self.objects, self.remaining, self.cache = objects, maximum, {}

    def read(self, ref, kind):
        if not isinstance(ref, ObjectRef) or ref.kind != kind:
            raise StratboxValueError('evidence.manifest_invalid')
        if ref.size > self.remaining:
            raise StratboxValueError('evidence.object_limit')
        # Charge every traversal, including an identical leaf reused several
        # times. A tiny shared tree cannot amplify into an unbounded result.
        self.remaining -= ref.size
        if ref not in self.cache:
            self.cache[ref] = self.objects.get(ref, max_bytes=max(1, ref.size))
        return self.cache[ref]

    def manifest(self, ref):
        manifest = self.read(ref, _SEQUENCE)
        if (not isinstance(manifest, Mapping) or set(manifest) != {'count', 'depth', 'chunks'}
                or type(manifest['count']) is not int or manifest['count'] < 0
                or type(manifest['depth']) is not int or not 0 <= manifest['depth'] <= _MAX_DEPTH
                or not isinstance(manifest['chunks'], tuple) or len(manifest['chunks']) > _FANOUT):
            raise StratboxValueError('evidence.manifest_invalid')
        return manifest

    def sequence(self, ref):
        manifest = self.manifest(ref)
        result = []

        def visit(part, depth):
            items = self.read(part, _BRANCH if depth else _VALUE)
            if not isinstance(items, tuple) or not 1 <= len(items) <= _FANOUT:
                raise StratboxValueError('evidence.manifest_invalid')
            if depth:
                for child in items:
                    visit(child, depth - 1)
            else:
                if len(result) + len(items) > manifest['count']:
                    raise StratboxValueError('evidence.manifest_invalid')
                result.extend(items)

        for chunk in manifest['chunks']:
            visit(chunk, manifest['depth'])
        if len(result) != manifest['count']:
            raise StratboxValueError('evidence.manifest_invalid')
        return tuple(result)

    def item(self, ref, ordinal):
        if type(ordinal) is not int or ordinal < 0 or not isinstance(ref, ObjectRef):
            raise StratboxValueError('evidence.manifest_invalid')
        if ref.kind == _VALUE:
            values = self.read(ref, _VALUE)
            if not isinstance(values, tuple) or len(values) > _FANOUT or ordinal >= len(values):
                raise StratboxValueError('evidence.manifest_invalid')
            return values[ordinal]
        manifest = self.manifest(ref)
        count, depth = manifest['count'], manifest['depth']
        span = _FANOUT ** (depth + 1)
        if (count <= _FANOUT or ordinal >= count or count > span * _FANOUT
                or depth > 0 and count <= span
                or len(manifest['chunks']) != (count + span - 1) // span):
            raise StratboxValueError('evidence.manifest_invalid')
        position, ordinal = divmod(ordinal, span)
        part = manifest['chunks'][position]
        count = min(span, count - position * span)
        for level in range(depth, 0, -1):
            children = self.read(part, _BRANCH)
            span = _FANOUT ** level
            if not isinstance(children, tuple) or len(children) != (count + span - 1) // span:
                raise StratboxValueError('evidence.manifest_invalid')
            position, ordinal = divmod(ordinal, span)
            part = children[position]
            count = min(span, count - position * span)
        values = self.read(part, _VALUE)
        if not isinstance(values, tuple) or len(values) != count or ordinal >= len(values):
            raise StratboxValueError('evidence.manifest_invalid')
        return values[ordinal]


def proof_item(ref, ordinal, objects, *, max_bytes):
    """Read one exact position through a bounded fixed-fanout proof path."""
    return _ProofReader(objects, max_bytes).item(ref, ordinal)


class IndexedProofReader:
    """One bounded active proof path, shared across exact item selections.

    A structural position is a logical occurrence. Moving to another leaf
    charges that occurrence even when both positions name the same ObjectRef.
    Sequential items in the active leaf do not request the path again. The
    caller independently bounds returned items and scans; this reader retains
    only one leaf and at most one fixed-fanout prefix per supported depth.
    Leaves must be deeply immutable canonical metadata tuples. This accessor
    never retains a caller-mutable scientific value as a reusable leaf.
    """
    def __init__(self, ref, objects, *, max_bytes, owner=None, max_items=10000):
        if (type(max_bytes) is not int or max_bytes < 0
                or type(max_items) is not int or not 1 <= max_items <= 10000):
            raise StratboxValueError('evidence.query_invalid')
        if not isinstance(ref, ObjectRef) or ref.kind not in {_VALUE, _SEQUENCE}:
            raise StratboxValueError('evidence.manifest_invalid')
        self.ref, self.objects = ref, objects
        self.owner = objects if owner is None else owner
        self.remaining, self.prefixes, self.leaf, self.shape = max_bytes, [], None, None
        self.max_items, self.items_read = max_items, 0

    def _read(self, ref, kind):
        if not isinstance(ref, ObjectRef) or ref.kind != kind:
            raise StratboxValueError('evidence.manifest_invalid')
        if ref.size > self.remaining:
            raise StratboxValueError('evidence.object_limit')
        self.remaining -= ref.size
        before = self.owner._object_stamp(ref)
        if before is None:
            raise StratboxValueError('evidence.object_missing')
        value = self.objects.get(ref, max_bytes=ref.size)
        after = self.owner._object_stamp(ref)
        if after is None or not self.owner._same_stamp(before, after):
            raise StratboxValueError('evidence.object_corrupt')
        return ref, value, after

    def _reuse(self, entry):
        ref, value, previous = entry
        current = self.owner._object_stamp(ref)
        if current is None:
            raise StratboxValueError('evidence.object_missing')
        if not self.owner._same_stamp(previous, current):
            raise StratboxValueError('evidence.object_corrupt')
        return value

    def _prefix(self, level, key, ref, kind):
        if level < len(self.prefixes) and self.prefixes[level][:2] == (key, ref):
            return self._reuse(self.prefixes[level][1:])
        del self.prefixes[level:]
        self.leaf = None
        entry = self._read(ref, kind)
        self.prefixes.append((key, *entry))
        return entry[1]

    def _leaf(self, key, ref):
        if self.leaf is not None and self.leaf[:2] == (key, ref):
            return self._reuse(self.leaf[1:])
        entry = self._read(ref, _VALUE)
        if not isinstance(entry[1], tuple) or _immutable_size(entry[1], self.owner.max_bytes) is None:
            raise StratboxValueError('evidence.manifest_invalid')
        self.leaf = (key, *entry)
        return entry[1]

    def item(self, ordinal):
        if self.items_read >= self.max_items:
            raise StratboxValueError('evidence.scan_limit')
        self.items_read += 1
        if type(ordinal) is not int or ordinal < 0:
            raise StratboxValueError('evidence.manifest_invalid')
        if self.ref.kind == _VALUE:
            values = self._leaf((), self.ref)
            if not isinstance(values, tuple) or len(values) > _FANOUT or ordinal >= len(values):
                raise StratboxValueError('evidence.manifest_invalid')
            return values[ordinal]
        manifest = self._prefix(0, (), self.ref, _SEQUENCE)
        if self.shape is None:
            if (not isinstance(manifest, Mapping) or set(manifest) != {'count', 'depth', 'chunks'}
                    or type(manifest['count']) is not int or manifest['count'] < 0
                    or type(manifest['depth']) is not int or not 0 <= manifest['depth'] <= _MAX_DEPTH
                    or not isinstance(manifest['chunks'], tuple) or len(manifest['chunks']) > _FANOUT):
                raise StratboxValueError('evidence.manifest_invalid')
            count, depth, chunks = manifest['count'], manifest['depth'], manifest['chunks']
            span = _FANOUT ** (depth + 1)
            if (count <= _FANOUT or count > span * _FANOUT or depth > 0 and count <= span
                    or len(chunks) != (count + span - 1) // span):
                raise StratboxValueError('evidence.manifest_invalid')
            self.shape = count, depth, chunks, span
        count, depth, chunks, span = self.shape
        if ordinal >= count:
            raise StratboxValueError('evidence.manifest_invalid')
        position, ordinal = divmod(ordinal, span)
        part, path = chunks[position], (position,)
        count = min(span, count - position * span)
        for level in range(depth, 0, -1):
            children = self._prefix(depth - level + 1, path, part, _BRANCH)
            span = _FANOUT ** level
            if not isinstance(children, tuple) or len(children) != (count + span - 1) // span:
                raise StratboxValueError('evidence.manifest_invalid')
            position, ordinal = divmod(ordinal, span)
            part = children[position]
            count = min(span, count - position * span)
            path = (*path, position)
        values = self._leaf(path, part)
        if not isinstance(values, tuple) or len(values) != count or ordinal >= len(values):
            raise StratboxValueError('evidence.manifest_invalid')
        return values[ordinal]


class ProofReadCache:
    """Call-local verified decoding; each logical reader keeps its byte charge."""
    def __init__(self, objects, *, max_entries=1024, max_bytes=16 * 1024**2):
        self.objects = objects
        self.max_entries = min(max_entries, objects.max_objects)
        self.max_bytes = min(max_bytes, objects.max_bytes)
        self.cache, self.bytes = OrderedDict(), 0

    def get(self, ref, *, max_bytes=None):
        if max_bytes is not None and ref.size > max_bytes:
            raise StratboxValueError('evidence.object_limit')
        stamp = self.objects._object_stamp(ref)
        if stamp is None:
            raise StratboxValueError('evidence.object_missing')
        previous = self.cache.get(ref)
        if previous is not None and self.objects._same_stamp(previous[0], stamp):
            self.cache.move_to_end(ref)
            return previous[1]
        if previous is not None:
            self.bytes -= self.cache.pop(ref)[2]
        value = self.objects.get(ref, max_bytes=max_bytes)
        after = self.objects._object_stamp(ref)
        if after is None or not self.objects._same_stamp(stamp, after):
            raise StratboxValueError('evidence.object_corrupt')
        size = _immutable_size(value, self.max_bytes)
        if isinstance(value, Mapping) and len(value) <= _FANOUT:
            # Manifest mappings are privately detached here. Cache only when
            # every key/value is already deeply immutable; no mutable alias is
            # exposed between successive generator yields.
            parts = [_immutable_size(part, self.max_bytes)
                for pair in value.items() for part in pair]
            if all(part is not None for part in parts):
                size = sys.getsizeof(value) + 512 + sum(parts)
                value = immutable(value)
        if size is not None:
            size += ref.size + 1024
            if size <= self.max_bytes:
                while self.cache and (len(self.cache) >= self.max_entries or self.bytes + size > self.max_bytes):
                    _, removed = self.cache.popitem(last=False)
                    self.bytes -= removed[2]
                self.cache[ref] = (after, value, size)
                self.bytes += size
        return value


def expand_record(compact: Mapping, objects, *, max_bytes, report_bytes=False):
    """Restore named proof fields within a total encoded-proof byte allowance.

The compact record has already been read by its owner; ``max_bytes`` applies to
the additional proof reads. Duplicate references may reuse decoded objects, but
each logical traversal still consumes the budget. The internal ``proof_refs``
map is omitted from the returned rich metadata.
"""
    if not isinstance(compact, Mapping):
        raise StratboxValueError('evidence.manifest_invalid')
    result = dict(compact)
    proof_refs = result.pop('proof_refs', {})
    if (not isinstance(proof_refs, Mapping) or set(proof_refs) - set(_FIELDS)
            or any(name in result for name in proof_refs)):
        raise StratboxValueError('evidence.manifest_invalid')
    reader = _ProofReader(objects, max_bytes)
    for name, ref in proof_refs.items():
        if not isinstance(ref, ObjectRef) or ref.kind not in {_VALUE, _SEQUENCE}:
            raise StratboxValueError('evidence.manifest_invalid')
        result[name] = reader.sequence(ref) if ref.kind == _SEQUENCE else reader.read(ref, _VALUE)
    return (result, max_bytes - reader.remaining) if report_bytes else result
