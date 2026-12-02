"""Bounded private read reuse during one locked integrity-validation cut.

Every cached graph is defensively copied into frozen standard metadata. No
caller-owned proxy, mutable scientific buffer or custom codec result is trusted
as immutable. The cache is never a retention root or an authority decision.
"""
from collections import OrderedDict
from collections.abc import Mapping
from dataclasses import fields, is_dataclass
from datetime import date, datetime, time, timedelta, timezone
from decimal import Decimal
import json
import sys
from types import MappingProxyType

from stratbox.shared.data.codecs.identity import fingerprint
from stratbox.shared.data.codecs.registry import standard_type_registry
from stratbox.shared.data.state_evidence import ObjectRef
from stratbox.shared.errors import StratboxValueError
from .objects import references as object_references

_MISS = object()


def _private_frozen(value, maximum):
    registry = standard_type_registry()
    memo, active, nodes, size, references = {}, set(), 0, 0, set()
    def copy(item, depth=0):
        nonlocal nodes, size, references
        nodes += 1
        if nodes > 100000 or depth > 128 or size > maximum:
            return _MISS
        if id(item) in active:
            return _MISS
        if id(item) in memo:
            return memo[id(item)]
        kind = type(item)
        size += sys.getsizeof(item)
        if size > maximum:
            return _MISS
        if isinstance(item, ObjectRef):
            references.add(item)
        if item is None or kind in {str, int, bool, float, bytes, Decimal, date, timedelta}:
            result = item
        elif kind in {datetime, time} and (item.tzinfo is None or type(item.tzinfo) is timezone):
            result = item
        else:
            active.add(id(item))
            try:
                if isinstance(item, Mapping):
                    size += 64 + 48*len(item)
                    if size > maximum or 2*len(item) > 100000-nodes:
                        return _MISS
                    result = {}
                    for key, part in item.items():
                        copied_key = copy(key, depth+1)
                        if copied_key is _MISS:
                            return _MISS
                        copied_part = copy(part, depth+1)
                        if copied_part is _MISS:
                            return _MISS
                        result[copied_key] = copied_part
                    result = MappingProxyType(result)
                elif kind in {tuple, frozenset}:
                    if len(item) > 100000-nodes:
                        return _MISS
                    parts = []
                    for part in item:
                        copied_part = copy(part, depth+1)
                        if copied_part is _MISS:
                            return _MISS
                        parts.append(copied_part)
                    result = tuple(parts) if kind is tuple else frozenset(parts)
                elif (is_dataclass(item) and not isinstance(item, type) and kind in registry.by_class
                        and kind.__dataclass_params__.frozen):
                    declared = fields(item)
                    attributes = getattr(item, '__dict__', {})
                    if set(attributes)-{field.name for field in declared}:
                        return _MISS
                    size += sys.getsizeof(attributes)
                    if size > maximum or len(declared) > 100000-nodes:
                        return _MISS
                    result = object.__new__(kind)
                    for field in declared:
                        part = copy(getattr(item, field.name), depth+1)
                        if part is _MISS:
                            return _MISS
                        object.__setattr__(result, field.name, part)
                else:
                    return _MISS
            finally:
                active.remove(id(item))
        memo[id(item)] = result
        return result
    result = copy(value)
    return None if result is _MISS or size > maximum else (result, size, references)


class ValidationReads:
    """Private decoded copies; all logical reader budgets remain independent."""
    def __init__(self, objects, *, current_cut, max_entries=1024, max_bytes=16*1024**2):
        self.owner, self.current_cut, self.cut = objects, current_cut, current_cut()
        self.max_entries, self.maximum = min(max_entries, objects.max_objects), min(max_bytes, objects.max_bytes)
        self.entries, self.bytes = OrderedDict(), 0

    def __getattr__(self, name):
        return getattr(self.owner, name)

    def _stamp(self, ref):
        self._check_cut()
        stamp = self.owner._object_stamp(ref)
        if stamp is None:
            raise StratboxValueError('evidence.object_missing')
        return stamp

    def _check_cut(self):
        if self.current_cut() != self.cut:
            raise StratboxValueError('evidence.ledger_corrupt')

    def _get(self, key, ref):
        stamp = self._stamp(ref)
        entry = self.entries.get(key)
        if entry is not None:
            if not self.owner._same_stamp(entry[0], stamp):
                self.bytes -= self.entries.pop(key)[2]
                return _MISS
            self.entries.move_to_end(key)
            for child, previous in entry[3]:
                if not self.owner._same_stamp(previous, self._stamp(child)):
                    raise StratboxValueError('evidence.object_corrupt')
            return entry[1]
        return _MISS

    def _closure_stamps(self, roots):
        stamps, active, total = {}, set(), 0
        def visit(ref, depth=0):
            nonlocal total
            if ref in active:
                raise StratboxValueError('evidence.manifest_invalid')
            if ref in stamps:
                return True
            if depth > 128 or len(stamps) >= self.max_entries or total+ref.size > self.maximum:
                return False
            active.add(ref)
            before = self._stamp(ref)
            value = self.get(ref, max_bytes=ref.size)
            if not self.owner._same_stamp(before, self._stamp(ref)):
                raise StratboxValueError('evidence.object_corrupt')
            total += ref.size
            stamps[ref] = before
            for child in object_references(value):
                if not visit(child, depth+1):
                    return False
            active.remove(ref)
            return True
        if not all(visit(ref) for ref in roots):
            return None
        return tuple(stamps.items())

    def _memo_closure(self, roots):
        # ObjectRefs embedded in a typed value may be opaque metadata. Memo
        # admission must not turn them into new authoritative read edges.
        # Once admitted, the hit path still rejects any changed tracked child.
        try:
            closure = self._closure_stamps(roots)
        except StratboxValueError:
            self._check_cut()
            return None
        self._check_cut()
        return closure

    def _put(self, key, ref, value, *, verified_stamp, check_references=False, expected_identity=None):
        if not self.owner._same_stamp(verified_stamp, self._stamp(ref)):
            raise StratboxValueError('evidence.object_corrupt')
        frozen = _private_frozen(value, self.maximum)
        if frozen is None:
            return
        copied, size, references = frozen
        if expected_identity is not None and fingerprint(copied) != expected_identity:
            return
        closure = self._memo_closure(references) if check_references else ()
        if closure is None:
            return
        cost = size + ref.size + 1024 + sum(child.size+512 for child,_ in closure)
        if cost > self.maximum:
            return
        while self.entries and (len(self.entries) >= self.max_entries or self.bytes+cost > self.maximum):
            _, removed = self.entries.popitem(last=False)
            self.bytes -= removed[2]
        if not self.owner._same_stamp(verified_stamp, self._stamp(ref)):
            raise StratboxValueError('evidence.object_corrupt')
        for child, previous in closure:
            if not self.owner._same_stamp(previous, self._stamp(child)):
                raise StratboxValueError('evidence.object_corrupt')
        self.entries[key] = verified_stamp, copied, cost, closure
        self.bytes += cost

    def get(self, ref, *, max_bytes=None):
        if max_bytes is not None and ref.size > max_bytes:
            raise StratboxValueError('evidence.object_limit')
        value = self._get(('object', ref), ref)
        if value is not _MISS:
            return value
        before = self._stamp(ref)
        value = self.owner.get(ref, max_bytes=max_bytes)
        if not self.owner._same_stamp(before, self._stamp(ref)):
            raise StratboxValueError('evidence.object_corrupt')
        self._put(('object', ref), ref, value, verified_stamp=before)
        return value

    def product_value(self, ref, identity):
        return self._get(('value', ref, identity), ref)

    def remember_product_value(self, ref, identity, value):
        # Inline bodies have no compressed/manifest body children. Explicit
        # nested ObjectRefs retain their complete bounded closure stamps.
        # Custom codec results and scientific buffers receive no typed memo.
        if ref.kind == 'value.canonical':
            raw = self.entries.get(('object', ref))
            if raw is None:
                return
            self._put(('value', ref, identity), ref, value,
                verified_stamp=raw[0], check_references=True, expected_identity=identity)

    def restore_dataclass(self, descriptor, node, build, *, registry_identity):
        """Reuse a fully checked exact control subtree, never an authority result."""
        from stratbox.shared.data.product_lifecycle import ProductManifest, ProductRequirements
        if descriptor.cls not in {ProductManifest, ProductRequirements}:
            return build()
        self._check_cut()
        # A conservative admission walk prevents a giant scalar/tree from
        # allocating an unbounded JSON memo key. Refusal only disables reuse.
        pending, estimate, nodes = [node], 0, 0
        while pending:
            item = pending.pop()
            nodes += 1
            if nodes > 100000 or estimate > self.maximum:
                return build()
            if isinstance(item, dict):
                estimate += 64 + 4*len(item)
                if estimate > self.maximum or nodes+len(pending)+2*len(item) > 100000:
                    return build()
                pending.extend(item.keys()); pending.extend(item.values())
            elif isinstance(item, (list, tuple)):
                estimate += 32 + 2*len(item)
                if estimate > self.maximum or nodes+len(pending)+len(item) > 100000:
                    return build()
                pending.extend(item)
            elif isinstance(item, str):
                estimate += 2 + 12*len(item)
            elif type(item) is int:
                estimate += 3 + item.bit_length()*30103//100000
            else:
                estimate += 64
        if estimate > self.maximum:
            return build()
        encoded = json.dumps(node, sort_keys=True, ensure_ascii=True,
            separators=(',', ':'), allow_nan=False).encode('ascii')
        if len(encoded) > self.maximum:
            return build()
        key = 'metadata', registry_identity, descriptor, encoded
        entry = self.entries.get(key)
        if entry is not None:
            for child, previous in entry[3]:
                if not self.owner._same_stamp(previous, self._stamp(child)):
                    raise StratboxValueError('evidence.object_corrupt')
            self.entries.move_to_end(key)
            return entry[1]
        value = build()
        private = _private_frozen(value, self.maximum)
        if private is None:
            return value
        copied, size, references = private
        if fingerprint(copied) != fingerprint(value):
            return value
        closure = self._memo_closure(references)
        if closure is None:
            return value
        cost = (size + len(encoded) + 2048 + sys.getsizeof(registry_identity)
            + 64*len(registry_identity) + sum(child.size+512 for child,_ in closure))
        if cost > self.maximum:
            return value
        while self.entries and (len(self.entries) >= self.max_entries or self.bytes+cost > self.maximum):
            _, removed = self.entries.popitem(last=False)
            self.bytes -= removed[2]
        self._check_cut()
        for child, previous in closure:
            if not self.owner._same_stamp(previous, self._stamp(child)):
                raise StratboxValueError('evidence.object_corrupt')
        self.entries[key] = None, copied, cost, closure
        self.bytes += cost
        return value

    @staticmethod
    def missing(value):
        return value is _MISS
