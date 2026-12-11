"""Bounded exact-occurrence and representation checks for product consumers.

Every entrance is resolved through the canonical evidence port. Equal content
digests never select a replacement occurrence or confer missing authority.
"""
from __future__ import annotations

from collections.abc import Mapping
from dataclasses import dataclass, field

from stratbox.shared.data.codecs.identity import fingerprint
from stratbox.shared.data.codecs.canonical import canonical_tree
from stratbox.shared.data.state_evidence import AcceptedUseRef
from stratbox.shared.identity import canonical_manifest_bytes
from stratbox.shared.errors import StratboxValueError
from stratbox.core.materials.references import retained_logical_reference, same_physical_reference


@dataclass
class ProductReadBudget:
    provider: object
    maximum: int
    scan_limit: int
    used: int = 0
    scanned: int = 0
    records: dict = field(default_factory=dict)
    record_fields: dict = field(default_factory=dict)
    values: dict = field(default_factory=dict)
    retained: dict = field(default_factory=dict)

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

    def record(self, reference, *, proof_fields=('input_bindings',)):
        if not isinstance(reference, AcceptedUseRef):
            raise StratboxValueError('product.member_invalid')
        requested = frozenset(proof_fields)
        if reference not in self.records or not requested <= self.record_fields[reference]:
            self.scans_left
            # Product binding consumes exact input edges, producer selectors
            # and payload references. Source/basis vectors and every unrelated
            # qualification proof are independent canonical queries, so reading
            # them here would amplify the budget with source count and roles.
            fields = requested | self.record_fields.get(reference, frozenset())
            record = self.provider.accepted_record(reference, max_bytes=self.remaining,
                proof_fields=tuple(sorted(fields)))
            if (record.get('accepted_use_ref') != reference
                    or record.get('value_identity') != reference.value_identity
                    or record.get('payload_status') != 'retained'
                    or record.get('value_payload_ref') is None):
                raise StratboxValueError('product.retention_required')
            size = len(canonical_manifest_bytes(canonical_tree(record)))
            self.charge(size=size, scanned=1)
            self.records[reference] = record
            self.record_fields[reference] = fields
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

    def retention(self, reference, context):
        effect_id = reference.effect_id
        if effect_id not in self.retained:
            receipt = context.lookup_effect(effect_id)
            if (receipt is None or receipt.kind != 'storage.write' or receipt.status != 'confirmed'
                    or not same_physical_reference(receipt.value, reference)):
                raise StratboxValueError('product.retention_required')
            self.retained[effect_id] = retained_logical_reference(receipt, context, max_bytes=self.remaining)
            if receipt.retention_basis is not None:
                self.charge(size=receipt.retention_basis.size)
        retained = self.retained[effect_id]
        if not same_physical_reference(retained, reference):
            raise StratboxValueError('product.retention_required')
        return retained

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


def representation_content(representation, content, budget, *, inspect_view=False):
    """Resolve the actual represented operand, never an arbitrary ancestor.

    Rendering may consume the exact content directly or its immediately prepared
    View. An earlier source or sibling output cannot replace a selected or
    calculated content occurrence just because it is somewhere in the lineage.
    """
    from stratbox.shared.data.products import View
    if representation == content:
        return None
    record = budget.record(representation)
    bindings = tuple(record.get('input_bindings', ()))
    def exact(binding):
        return (binding.get('accepted_use_ref') == content
            and binding.get('value_identity') == content.value_identity
            and not binding.get('field_path'))
    if any(exact(binding) for binding in bindings):
        return None
    for binding in bindings:
        reference = binding.get('accepted_use_ref')
        if not isinstance(reference, AcceptedUseRef) or binding.get('field_path'):
            continue
        upstream = budget.record(reference)
        if upstream.get('data_stage') != 'view':
            continue
        if (upstream.get('value_kind') == View.__module__ + ':' + View.__qualname__
                and any(exact(item) for item in upstream.get('input_bindings', ()))):
            # Canonical acceptance establishes the runtime value type and
            # exact operand edge. Read the View body separately when a profile
            # actually inspects represented metrics or scientific values.
            if not inspect_view:
                return None
            view = budget.value(reference)
            if isinstance(view, View):
                return view
    raise StratboxValueError('product.artifact_binding_invalid')


def verify_artifact(binding, *, content, budget, profile=None, context=None, physical=False):
    """Bind a new representation to the original physical retention receipt."""
    from stratbox.shared.data.product_lifecycle import ArtifactBinding
    if not isinstance(binding, ArtifactBinding):
        raise StratboxValueError('product.artifact_binding_invalid')
    value = budget.value(binding.representation)
    if representation_identity(value) != binding.byte_identity:
        raise StratboxValueError('product.artifact_binding_invalid')
    view = representation_content(binding.representation, content, budget,
        inspect_view=bool(profile is not None and profile.required_metrics))
    if profile is not None:
        media_type = getattr(value, 'media_type', None)
        descriptor = getattr(value, 'descriptor', {})
        declared_profile = descriptor.get('representation_profile')
        if (binding.profile_identity != profile.identity
                or declared_profile is not None and declared_profile != profile.profile_id
                or media_type is not None and media_type.split(';', 1)[0].strip().lower() != profile.media_type):
            raise StratboxValueError('product.artifact_binding_invalid')
        if profile.required_metrics:
            represented = view.value if view is not None else budget.value(content)
            rows = getattr(represented, 'rows', represented if isinstance(represented, (tuple, list)) else None)
            if rows is not None:
                actual = set()
                for row in rows:
                    budget.charge(scanned=1)
                    if isinstance(row, Mapping) and row.get('metric') is not None:
                        actual.add(row['metric'])
                if not set(profile.required_metrics) <= actual:
                    raise StratboxValueError('product.artifact_binding_invalid')
    if context is not None:
        retained = budget.retention(binding.reference, context)
        if fingerprint(retained) != fingerprint(binding.reference):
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
