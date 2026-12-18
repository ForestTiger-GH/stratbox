"""Owned payload measurement, scientific cell counts and private reader copies."""
from stratbox.shared.errors import StratboxValueError
from dataclasses import dataclass, fields, is_dataclass, replace
from collections.abc import Mapping
import copy
import sys
import re
from types import MemberDescriptorType, MappingProxyType
from datetime import date,datetime,time,timedelta
from decimal import Decimal
from enum import Enum
from threading import Lock

from stratbox.actions.model.references import CanonicalValueRef
from stratbox.actions.plan.models import ControlSource, PreparedCondition, TemplateInput, ValueRef
from stratbox.shared.data.codecs.identity import fingerprint, fingerprint_and_enum_presence

from stratbox.shared.data.codecs.isolation import (
    isolate as _isolate, measure_size as _size, cell_count as _cells, copy_memo, is_shared_leaf)
from stratbox.shared.data.materials.carriers import ImmutableMaterialRef, Material, StagedMaterialRef
from stratbox.shared.data.products import EncodedProduct












MAX_INPUT_VALUE_NODES = 100000


def _control_parts(value):
    if isinstance(value, ControlSource):
        return (value.reference,)
    if isinstance(value, PreparedCondition):
        return (value.source, value.expected)
    return ()


def input_values(values, *, max_nodes=MAX_INPUT_VALUE_NODES, scanned=0):
    """Visit only graph containers, keeping scientific payloads as one value."""
    from stratbox.shared.errors.context import safe_reference
    seen, pending = set(), [(value, f'input.{index}') for index, value in enumerate(values)]
    visited = scanned
    while pending:
        value, path = pending.pop()
        if id(value) in seen:
            continue
        seen.add(id(value)); visited += 1
        if visited > max_nodes:
            raise StratboxValueError('value.input_metadata_limit', context={
                'dimension': 'nodes', 'current': visited, 'limit': max_nodes,
                'subject': 'input_values', 'path': safe_reference(path)})
        yield value
        if isinstance(value, Mapping):
            pending.extend((item, safe_reference(f'{path}.member.{index}'))
                for index, item in enumerate(value.values()))
        elif isinstance(value,(tuple,list)):
            pending.extend((item, safe_reference(f'{path}.{index}')) for index, item in enumerate(value))


def input_materials(value, *, _owned=None):
    """Deduplicate physical carriers within one boundary, without parent bodies.

    A reference's lineage describes prior processing; it does not request those
    bodies as additional command inputs. Compact and attributed references to
    the same qualified physical object count as one supplied body.
    """
    pending, visited, references = [value], set(), {}
    def remember(item):
        if isinstance(item, StagedMaterialRef):
            key = ("staged", item.session_id, item.stage_id)
            if key in references and references[key] != item:
                raise StratboxValueError("stage.conflicting_descriptor")
        else:
            key = ("retained", item.provider_id, item.provider_scope, item.location,
                   item.identity, item.guarantee, item.effect_id, item.accepted_value_id)
        references[key] = item

    while pending:
        item = pending.pop()
        if _owned is None and (item is None or type(item) in (str, int, bool, bytes, float)):
            continue
        if id(item) in visited:
            continue
        visited.add(id(item))
        cached = _owned(item) if _owned is not None else None
        if cached is not None:
            for reference in cached:
                remember(reference)
        elif isinstance(item, (StagedMaterialRef, ImmutableMaterialRef)):
            remember(item)
        elif isinstance(item, (Material, EncodedProduct)):
            continue  # Their supplied bytes are already measured as resident data.
        elif isinstance(item, Mapping):
            pending.extend(item.values())
        elif isinstance(item, (tuple, list, set, frozenset)):
            pending.extend(item)
        elif is_dataclass(item) and not isinstance(item, type):
            pending.extend(getattr(item, descriptor.name) for descriptor in fields(item))
    return tuple(references.values())


def _value_keys(values):
    keys = set()
    for value in input_values(values):
        try: keys.add(fingerprint(value))
        except (ValueError,TypeError): pass
    return keys


def _mapping_order(value):
    """Retain the order that a legacy request adapter can observe."""
    if isinstance(value, Mapping):
        return tuple((key, _mapping_order(item)) for key, item in value.items())
    if isinstance(value, (tuple, list)):
        return tuple(_mapping_order(item) for item in value)
    if isinstance(value, (set, frozenset)):
        return frozenset((fingerprint(item), _mapping_order(item)) for item in value)
    if is_dataclass(value) and not isinstance(value, type):
        return tuple(_mapping_order(getattr(value, field.name)) for field in fields(value))
    return None


@dataclass(frozen=True)
class OwnedValueDescriptor:
    value_id: str
    exact_identity: str | None
    processing_identity: str | None
    resident_bytes: int
    isolation_bytes: int
    cells: int
    staged_references: tuple
    input_references: tuple
    expressions: bool = False
    physical_identity: object = None
    canonical_leaf: object = None
    transport_identities: tuple[str, str | None] | None = None
    contains_enum: bool = False


@dataclass
class _PayloadPreparation:
    value_id: str
    lock: object
    binding: tuple | None = None
    ready: bool = False
    reference: object = None


@dataclass
class _OwnedEntry:
    payload: object
    descriptor: OwnedValueDescriptor
    children: tuple[int, ...]
    own_bytes: int
    owners: set
    payload_preparation: _PayloadPreparation | None = None


class OwnedValues:
    """Private, sealed payloads with cached identities and exact owner release.

    Object addresses are used only to locate payloads already detached and held
    by this registry. Public object identities and arbitrary digest attributes
    never grant admission. Mutable working copies are deliberately unregistered.
    """
    def __init__(self, *, max_bytes, max_objects=1000000):
        from threading import RLock
        self._lock = RLock()
        self._entries, self._owners = {}, {}
        self._working = {}
        self.max_bytes, self.max_objects = max_bytes, max_objects
        self.resident_bytes = self.working_bytes = 0
        self.peak_resident_bytes = self.peak_working_bytes = self.peak_owned_bytes = 0
        self.identity_passes = self.sealed_values = 0

    def descriptor(self, value):
        with self._lock:
            entry = self._entries.get(id(value))
            return entry.descriptor if entry is not None and entry.payload is value else None

    def prepare_payload(self, value, *, prepare, retain, lease_id):
        """Reuse one staged payload for this exact live sealed generation.

        The entry owns one small provider-bound memo, including an explicit
        session-only result. It owns no additional payload copy, canonical
        authority or permanent storage root. Every successful reuse acquires
        the caller's preparation lease through the journal owner.
        """
        from uuid import uuid4
        provider = getattr(prepare, '__self__', prepare)
        retainer = getattr(retain, '__self__', retain)
        binding = (provider, getattr(provider, 'stream_id', None),
            getattr(prepare, '__func__', prepare), retainer, getattr(retain, '__func__', retain))
        temporary_owner = 'payload-preparation:' + uuid4().hex
        with self._lock:
            entry = self._entries.get(id(value))
            if entry is None or entry.payload is not value:
                raise StratboxValueError('value.unsealed_owner')
            if entry.payload_preparation is None:
                entry.payload_preparation = _PayloadPreparation(entry.descriptor.value_id, Lock())
            preparation = entry.payload_preparation
            # The caller can be cancelled while waiting for another consumer.
            # Keep the exact entry alive until staging or lease acquisition ends.
            self._pin(value, temporary_owner)
        try:
            # Payload encoding and provider I/O never hold the values lock or
            # coordinator condition. Only consumers of this entry wait here.
            with preparation.lock:
                previous = preparation.binding
                same_provider = previous is not None and previous[1] == binding[1] and all(
                    previous[index] is binding[index] for index in (0, 2, 3, 4))
                if preparation.ready and same_provider:
                    if preparation.reference is None:
                        return None
                    if retain(preparation.reference, lease_id=lease_id):
                        return preparation.reference
                    # Only the storage owner can report a legitimate GC miss.
                    # Unexpected loss or corruption propagates from retain.
                reference = prepare(value, lease_id=lease_id)
                preparation.binding = binding
                preparation.reference = reference
                preparation.ready = True
                return reference
        finally:
            self.release(temporary_owner)

    def reserve_working(self, owner, amount):
        with self._lock:
            if self.resident_bytes + self.working_bytes + amount > self.max_bytes:
                raise StratboxValueError('value.retention_capacity_exhausted')
            if owner in self._working:
                raise StratboxValueError('value.duplicate_working_owner')
            self._working[owner] = amount
            self.working_bytes += amount
            self.peak_working_bytes = max(self.peak_working_bytes, self.working_bytes)
            self.peak_owned_bytes = max(self.peak_owned_bytes, self.resident_bytes + self.working_bytes)

    def release_working(self, owner):
        with self._lock:
            self.working_bytes -= self._working.pop(owner, 0)

    def identity(self, value):
        descriptor = self.descriptor(value)
        return descriptor.exact_identity if descriptor is not None else None

    def processing_identity(self, value):
        descriptor = self.descriptor(value)
        if descriptor is None or descriptor.processing_identity is None:
            raise StratboxValueError('value.unsealed_processing_input')
        return descriptor.processing_identity

    def keys(self, values):
        return {key for value in input_values(values) if (key := self.identity(value)) is not None}

    def described(self, value):
        """Inspect graph metadata only, leaving unknown typed projections opaque."""
        if self.descriptor(value) is not None:
            return True
        if isinstance(value, Mapping):
            return all(self.described(part) for pair in value.items() for part in pair)
        if isinstance(value, (tuple, list)):
            return all(self.described(part) for part in value)
        return self._control_literal(value)

    @staticmethod
    def _control_literal(value):
        return (value is None or type(value) in {bool, int, float}
            or type(value) in {str, bytes} and len(value) <= 4096)

    def work_identity(self, value):
        """A compact work basis over named/ordered graph containers."""
        descriptor = self.descriptor(value)
        if descriptor is not None:
            if descriptor.contains_enum:
                # Portable values encode string-valued enum members as text.
                # A worker can still distinguish the runtime representations.
                raise StratboxValueError('value.unsealed_work_input')
            if descriptor.exact_identity is not None:
                return descriptor.exact_identity
        if isinstance(value, Mapping):
            return ('mapping', tuple(sorted((self.work_identity(key), self.work_identity(item)) for key, item in value.items())))
        if isinstance(value, (tuple, list)):
            return ('tuple', tuple(self.work_identity(item) for item in value))
        # Only bounded control literals may bypass a payload descriptor.
        if self._control_literal(value):
            return fingerprint(value)
        raise StratboxValueError('value.unsealed_work_input')

    def seal(self, value, owner, *, detach=False, as_bundle=False):
        """Compute descriptors off the coordinator, then publish one owner.

        The caller has reserved the snapshot/working-set budget. Opaque values
        retain ownership and isolation but never acquire fabricated hash keys.
        """
        from uuid import uuid4
        from stratbox.shared.data.materials.carriers import staged_references
        from stratbox.shared.data.processing.basis import _processing_identity
        if detach:
            value = _isolate(value, max_bytes=self.max_bytes)
        candidates, active = {}, set()
        preparation_owner = 'sealing:' + uuid4().hex

        def visit(item, *, bundle=False):
            key = id(item)
            with self._lock:
                previous = self._entries.get(key)
                if previous is not None and previous.payload is item:
                    # Descriptor construction runs outside this lock. Keep an
                    # exact reused child alive while its previous consumer can
                    # concurrently finish and release its ordinary owner.
                    self._pin(item, preparation_owner)
                    return previous.descriptor
            if key in candidates:
                return candidates[key].descriptor
            if key in active:
                raise StratboxValueError('value.cyclic_owner')
            if len(candidates) >= self.max_objects:
                raise StratboxValueError('value.owner_objects_exhausted')
            active.add(key)
            if isinstance(item, Mapping):
                children = tuple(part for pair in item.items() for part in pair)
            elif isinstance(item, (tuple, list)):
                children = tuple(item)
            else:
                children = _control_parts(item)
            child_descriptors = tuple(visit(child) for child in children)
            # Graph containers have additive ownership; a scientific carrier is
            # one sealed payload and is inspected once at its own boundary.
            sealed_children = {id(child): descriptor for child, descriptor in zip(children, child_descriptors)}
            own = sys.getsizeof(item) if children else _size(item)
            size = own + sum(child.resident_bytes for child in sealed_children.values())
            # Isolation retains exact immutable leaves by reference. Their input
            # owner remains pinned throughout invocation. Containers and opaque
            # scientific carriers still need their own working reservation.
            isolation_bytes = 0 if is_shared_leaf(item) else (
                own + sum(child.isolation_bytes for child in sealed_children.values()))
            if size > self.max_bytes:
                raise StratboxValueError('value.retention_capacity_exhausted')
            exact = None
            contains_enum = any(child.contains_enum for child in child_descriptors)
            try:
                if not bundle:
                    exact, contains_enum = fingerprint_and_enum_presence(item)
                    self.identity_passes += 1
            except (ValueError, TypeError):
                exact = None
            try:
                processing = None if bundle else _processing_identity(item, sealed_identity=exact)
            except (ValueError, TypeError):
                processing = exact
            from stratbox.shared.data.materials.attribution import IdentifiedMaterial
            from stratbox.shared.data.materials.acquisition import RequestSpec, request_identity
            physical = item.material if isinstance(item, IdentifiedMaterial) else item
            physical_identity = (physical.identity if isinstance(physical, (Material, EncodedProduct, ImmutableMaterialRef, StagedMaterialRef))
                else request_identity(item) if isinstance(item, RequestSpec) else None)
            transport_identities = None
            if isinstance(item, RequestSpec):
                # The standard request identity treats mappings as semantic
                # sets of fields. A transport can also observe their order.
                projected = fingerprint((physical_identity, tuple(item.headers),
                    None if item.form is None else tuple(item.form)))
                legacy = (fingerprint((exact, projected, _mapping_order(item.metadata)))
                    if exact is not None and not contains_enum else None)
                transport_identities = (projected, legacy)
            # Plan instances reuse the same compact identity representation as
            # authoring. Compute property-backed scientific identities here,
            # outside the coordinator, and retain them on the existing owner.
            canonical_leaf = None
            module = type(item).__module__
            if isinstance(item, bytes):
                from hashlib import sha256
                canonical_leaf = {'bytes': sha256(item).hexdigest(), 'size': len(item)}
            elif (module.partition('.')[0] in {'pandas', 'numpy'}
                    or is_dataclass(item) and module.startswith('stratbox.shared.data.')) and exact is not None:
                canonical_leaf = {'runtime_value': module + ':' + type(item).__qualname__, 'content_identity': exact}
            elif not isinstance(item, (Mapping, tuple, list, type)) and not getattr(type(item), '__authored_definition__', False):
                declared = getattr(item, 'fingerprint', None)
                if isinstance(declared, str) and declared:
                    canonical_leaf = {'runtime_type': module + ':' + type(item).__qualname__, 'fingerprint': declared}
            if canonical_leaf is not None:
                canonical_leaf = MappingProxyType(canonical_leaf)
            if children:
                def known(part, field):
                    covered = sealed_children.get(id(part))
                    return getattr(covered, field) if covered is not None else None

                cells = _cells(item, _owned=lambda part: known(part, 'cells'))
                staged = staged_references(item, _owned=lambda part: known(part, 'staged_references'))
                inputs = input_materials(item, _owned=lambda part: known(part, 'input_references'))
            else:
                cells, staged, inputs = _cells(item), staged_references(item), input_materials(item)
            descriptor = OwnedValueDescriptor(uuid4().hex, exact, processing, size,
                isolation_bytes, cells, staged, inputs,
                isinstance(item, (ValueRef, TemplateInput, CanonicalValueRef))
                    or any(descriptor.expressions for descriptor in child_descriptors), physical_identity, canonical_leaf,
                transport_identities, contains_enum)
            candidates[key] = _OwnedEntry(item, descriptor, tuple(id(child) for child in children), own, set())
            active.remove(key)
            return descriptor

        try:
            visit(value, bundle=as_bundle)
            with self._lock:
                incoming = {key: entry for key, entry in candidates.items() if key not in self._entries}
                if len(self._entries) + len(incoming) > self.max_objects:
                    raise StratboxValueError('value.owner_objects_exhausted')
                amount = sum(entry.own_bytes for entry in incoming.values())
                if self.resident_bytes + self.working_bytes + amount > self.max_bytes:
                    raise StratboxValueError('value.retention_capacity_exhausted')
                self._entries.update(incoming)
                self.resident_bytes += amount
                self.peak_resident_bytes = max(self.peak_resident_bytes, self.resident_bytes)
                self.peak_owned_bytes = max(self.peak_owned_bytes, self.resident_bytes + self.working_bytes)
                self.sealed_values += len(incoming)
                self._pin(value, owner)
            return value
        finally:
            self.release(preparation_owner)

    def _pin(self, value, owner):
        owned = self._owners.setdefault(owner, set())
        pending = [id(value)]
        while pending:
            key = pending.pop()
            if key in owned:
                continue
            entry = self._entries.get(key)
            if entry is None:
                raise StratboxValueError('value.unsealed_owner')
            owned.add(key)
            entry.owners.add(owner)
            pending.extend(entry.children)

    def pin(self, value, owner):
        with self._lock:
            self._pin(value, owner)

    def pin_graph(self, value, owner):
        with self._lock:
            if self.descriptor(value) is not None:
                self._pin(value, owner)
                return
            parts = value.values() if isinstance(value, Mapping) else value if isinstance(value, (tuple, list)) else _control_parts(value)
            for item in parts:
                self.pin_graph(item, owner)

    def release(self, owner):
        with self._lock:
            for key in self._owners.pop(owner, ()):
                entry = self._entries.get(key)
                if entry is not None:
                    entry.owners.discard(owner)
                    if not entry.owners:
                        self.resident_bytes -= entry.own_bytes
                        self._entries.pop(key)

    def size(self, value, *, for_isolation=False):
        """Use shared-leaf credit only for the exact object held by the registry."""
        descriptor = self.descriptor(value)
        if descriptor is not None:
            return descriptor.isolation_bytes if for_isolation else descriptor.resident_bytes
        if isinstance(value, Mapping):
            return sys.getsizeof(value) + sum(self.size(part, for_isolation=for_isolation)
                for pair in value.items() for part in pair)
        if isinstance(value, (tuple, list)):
            return sys.getsizeof(value) + sum(self.size(item, for_isolation=for_isolation) for item in value)
        if value is None or type(value) in {str, int, float, bool, bytes}:
            return _size(value)
        from stratbox.shared.data.selection import MemberOutcome
        if isinstance(value, MemberOutcome):
            return _size(value)
        raise StratboxValueError('value.unsealed_owner')

    def references(self, value):
        descriptor = self.descriptor(value)
        if descriptor is not None:
            return descriptor.staged_references
        from stratbox.shared.data.selection import MemberOutcome
        if isinstance(value, MemberOutcome):
            from stratbox.shared.data.materials.carriers import staged_references
            return tuple(staged_references(value.references))
        values = value.values() if isinstance(value, Mapping) else value if isinstance(value, (tuple, list)) else _control_parts(value)
        return tuple(reference for item in values for reference in self.references(item))


def seal_plan_inputs(registry, plan, owner):
    """Seal literals once while a submitted plan is still private to admission."""
    from stratbox.actions.model.parameters import ABSENT
    seen = set()
    def visit(current):
        if id(current) in seen:
            return
        seen.add(id(current))
        registry.seal(current.outputs, owner, as_bundle=True)
        registry.seal(current.target, owner)
        for scope in current.scopes:
            if scope.condition:
                registry.seal(scope.condition, owner, as_bundle=True)
        for task in current.tasks:
            if task.condition:
                registry.seal(task.condition, owner, as_bundle=True)
            for name in ('inputs', 'items', 'initial', 'selector', 'forwarded'):
                if hasattr(task, name):
                    registry.seal(getattr(task, name), owner, as_bundle=name == 'inputs')
            if hasattr(task, 'command'):
                registry.seal(task.command.parameters, owner)
                registry.seal(task.command.settings, owner)
                registry.seal(task.command.target, owner)
                if task.command.reuse.inflight_eligible:
                    for contract in task.command.parameter_contracts.values():
                        if contract.default is not ABSENT:
                            registry.seal(contract.default, owner)
            if getattr(task, 'template', None) is not None:
                visit(task.template)
            for template in getattr(task, 'alternatives', {}).values():
                visit(template)
    visit(plan)
