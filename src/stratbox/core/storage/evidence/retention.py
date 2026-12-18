"""Incremental, read-only reachability analysis for the ledger owner."""
from __future__ import annotations

from stratbox.core.storage.evidence.objects import references
from stratbox.shared.data.codecs.identity import fingerprint
from stratbox.shared.errors import StratboxValueError


def root_signature(owner):
    return (owner._tail, owner._generation, owner._floor,
            tuple((key, tuple(ref.digest for ref in refs))
                  for key, refs in (*owner._pins.items(), *owner._prepared.items())))


def mark_reachable(state, objects, *, max_scan, max_read_bytes):
    """Advance the owner's one mark frontier. Only the owner may sweep."""
    scanned, size = 0, 0
    while not state['complete'] and scanned < max_scan:
        if state['pending']:
            ref = state['pending'].pop()
        else:
            ref = next(state['roots'],None)
            if ref is None:
                state['complete'] = True
                break
        if ref.digest in state['seen']:
            if state['seen'][ref.digest] != ref:
                raise StratboxValueError('evidence.object_corrupt')
            continue
        if ref.size > max_read_bytes:
            state['pending'].append(ref)
            raise StratboxValueError('evidence.object_limit')
        if size + ref.size > max_read_bytes:
            state['pending'].append(ref)
            break
        value = objects.get(ref)
        size += ref.size
        scanned += 1
        state['seen'][ref.digest] = ref
        state['pending'].extend(references(value))
        if len(state['seen']) > objects.max_objects:
            raise StratboxValueError('evidence.object_limit')
    return scanned, size


def retained_references(owner):
    """Walk physical dependencies in the caller's protected read cut."""
    from collections.abc import Mapping
    from dataclasses import fields,is_dataclass
    from stratbox.shared.data.materials.carriers import ImmutableMaterialRef
    from stratbox.shared.data.datasets.models import SnapshotRef
    seen = set()
    def walk(value):
        if isinstance(value,(ImmutableMaterialRef,SnapshotRef)):
            identity = fingerprint(value)
            if identity not in seen:
                seen.add(identity)
                yield value
        if isinstance(value,Mapping):
            for item in value.values():
                yield from walk(item)
        elif isinstance(value,(tuple,list,set,frozenset)):
            for item in value:
                yield from walk(item)
        elif is_dataclass(value) and not isinstance(value,type):
            for field in fields(value):
                yield from walk(getattr(value,field.name))
    from stratbox.core.storage.evidence.payloads import payload_dependencies
    # Every surviving canonical root contributes to recovery, including
    # historical group members and observation proofs after retirement.
    for ref in owner.objects.closure(owner._roots()):
        if ref.kind in {'value.canonical', 'value.manifest'}:
            for dependency in payload_dependencies(ref, owner.objects):
                yield from walk(dependency)
        elif ref.kind != 'value.chunk':
            yield from walk(owner.objects.get(ref))
