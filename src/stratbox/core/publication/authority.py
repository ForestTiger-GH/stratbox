"""Bounded exact-occurrence and representation checks for product consumers.

Every entrance is resolved through the canonical evidence port. Equal content
digests never select a replacement occurrence or confer missing authority.
"""
from __future__ import annotations

from collections import deque
from collections.abc import Mapping
from dataclasses import dataclass, field

from stratbox.shared.data.codecs.identity import fingerprint
from stratbox.shared.data.codecs.canonical import canonical_tree
from stratbox.shared.data.state_evidence import AcceptedUseRef
from stratbox.shared.identity import canonical_manifest_bytes
from stratbox.shared.errors import StratboxValueError


@dataclass
class ProductReadBudget:
    provider: object
    maximum: int
    scan_limit: int
    used: int = 0
    scanned: int = 0
    records: dict = field(default_factory=dict)
    values: dict = field(default_factory=dict)
    ancestry: dict = field(default_factory=dict)

    @property
    def remaining(self):
        if self.used >= self.maximum:
            raise StratboxValueError('evidence.page_limit')
        return self.maximum - self.used

    @property
    def scans_left(self):
        if self.scanned >= self.scan_limit:
            raise StratboxValueError('evidence.scan_limit')
        return self.scan_limit - self.scanned

    def charge(self, *, size=0, scanned=0):
        if size < 0 or self.used + size > self.maximum:
            raise StratboxValueError('evidence.page_limit')
        if scanned < 0 or self.scanned + scanned > self.scan_limit:
            raise StratboxValueError('evidence.scan_limit')
        self.used += size
        self.scanned += scanned

    def record(self, reference):
        if not isinstance(reference, AcceptedUseRef):
            raise StratboxValueError('product.member_invalid')
        if reference not in self.records:
            self.scans_left
            record = self.provider.accepted_record(reference, max_bytes=self.remaining)
            if (record.get('accepted_use_ref') != reference
                    or record.get('value_identity') != reference.value_identity
                    or record.get('payload_status') != 'retained'
                    or record.get('value_payload_ref') is None):
                raise StratboxValueError('product.retention_required')
            size = len(canonical_manifest_bytes(canonical_tree(record)))
            self.charge(size=size, scanned=1)
            self.records[reference] = record
        return self.records[reference]

    def value(self, reference):
        if reference not in self.values:
            self.record(reference)
            size_reader = getattr(self.provider, 'value_size', None)
            size = size_reader(reference, max_bytes=self.remaining) if callable(size_reader) else None
            if size is not None and size > self.remaining:
                raise StratboxValueError('evidence.page_limit')
            value = self.provider.value(reference, max_bytes=self.remaining)
            if fingerprint(value) != reference.value_identity:
                raise StratboxValueError('product.member_invalid')
            size = size if size is not None else len(canonical_manifest_bytes(canonical_tree(value)))
            self.charge(size=size)
            self.values[reference] = value
        return self.values[reference]

    def descendants_from(self, reference, *, maximum_depth=32):
        """Return exact inputs in a finite, complete canonical ancestry walk."""
        if reference in self.ancestry:
            return self.ancestry[reference]
        found, queue = {reference}, deque(((reference, 0),))
        while queue:
            selected, depth = queue.popleft()
            page = self.provider.dependencies(selected, limit=min(10000, self.scans_left),
                scan_limit=self.scans_left, max_bytes=self.remaining)
            self.charge(size=page.bytes_used, scanned=page.scanned)
            if page.cursor is not None:
                raise StratboxValueError('evidence.scan_limit')
            for edge in page.edges:
                if edge.dependent != selected:
                    raise StratboxValueError('product.member_invalid')
                if edge.dependency not in found:
                    if depth >= maximum_depth:
                        raise StratboxValueError('evidence.scan_limit')
                    found.add(edge.dependency)
                    queue.append((edge.dependency, depth + 1))
        self.ancestry[reference] = frozenset(found)
        return self.ancestry[reference]


def accepted_input(context, name, value, budget):
    record = context.accepted_input(name)
    reference = record.get('accepted_use_ref') if isinstance(record, Mapping) else None
    if not isinstance(reference, AcceptedUseRef) or reference.value_identity != fingerprint(value):
        raise StratboxValueError('product.member_invalid')
    if fingerprint(budget.value(reference)) != fingerprint(value):
        raise StratboxValueError('product.member_invalid')
    return reference


def representation_identity(value):
    from stratbox.shared.data.products import EncodedProduct
    from stratbox.shared.data.materials.carriers import Material, ImmutableMaterialRef, StagedMaterialRef
    if not isinstance(value, (EncodedProduct, Material, ImmutableMaterialRef, StagedMaterialRef)):
        raise StratboxValueError('product.artifact_binding_invalid')
    return value.identity


def verify_artifact(binding, *, content, budget, profile=None, context=None, physical=False):
    """Bind a new representation to the original physical retention receipt."""
    from stratbox.shared.data.product_lifecycle import ArtifactBinding
    if not isinstance(binding, ArtifactBinding):
        raise StratboxValueError('product.artifact_binding_invalid')
    value = budget.value(binding.representation)
    if (representation_identity(value) != binding.byte_identity
            or content not in budget.descendants_from(binding.representation)):
        raise StratboxValueError('product.artifact_binding_invalid')
    if profile is not None:
        media_type = getattr(value, 'media_type', None)
        if (binding.profile_identity != profile.identity
                or media_type is not None and media_type.split(';', 1)[0].strip().lower() != profile.media_type):
            raise StratboxValueError('product.artifact_binding_invalid')
    if context is not None:
        from stratbox.core.materials.references import same_physical_reference
        receipt = context.lookup_effect(binding.retention_effect_id)
        if (receipt is None or receipt.kind != 'storage.write' or receipt.status != 'confirmed'
                or not same_physical_reference(receipt.value, binding.reference)):
            raise StratboxValueError('product.retention_required')
    if physical:
        observed = budget.provider.available(binding.reference, max_bytes=budget.remaining)
        budget.charge(size=observed.get('bytes_used', 0))
        if observed.get('status') != 'available':
            raise StratboxValueError('product.retention_required')
    return value


def dimensions(value, budget):
    """Inspect declared semantic coordinates without inventing absent metadata."""
    from stratbox.shared.data.products import View
    if isinstance(value, View):
        value = value.value
    rows = getattr(value, 'rows', ())
    result = {'period': set(), 'unit': set(), 'perimeter': set(), 'metric': set()}
    for row in rows:
        budget.charge(scanned=1)
        if not isinstance(row, Mapping):
            continue
        for key in result:
            field = row.get(key)
            if field is not None:
                result[key].add(fingerprint(field))
    return {key: frozenset(items) for key, items in result.items()}
