"""Finite subject coordinates derived from actual command operands."""
from collections.abc import Mapping

from stratbox.core.effects.contracts import EffectReceipt
from stratbox.core.effects.evidence import same_effect_intent
from stratbox.core.materials.references import same_physical_reference
from stratbox.shared.data.materials.acquisition import RetainedRepresentation
from stratbox.shared.data.materials.attribution import IdentifiedMaterial
from stratbox.shared.data.materials.carriers import ImmutableMaterialRef, StagedMaterialRef
from stratbox.shared.data.materials.effects import NamedEffectIntent
from stratbox.shared.data.product_lifecycle import DeliveryIntent, DeliveryMember, ProductMemberBinding, ProductPublicationIntent
from stratbox.shared.data.codecs.identity import fingerprint
from stratbox.shared.errors.failures import ExecutionFailure


def _carriers(value):
    """Walk only admitted carrier wrappers and explicit collections."""
    stack = [value]
    while stack:
        item = stack.pop()
        if isinstance(item, (ImmutableMaterialRef, StagedMaterialRef)):
            yield item
        elif isinstance(item, IdentifiedMaterial):
            stack.append(item.material)
        elif isinstance(item, RetainedRepresentation):
            stack.append(item.reference)
        elif isinstance(item, ProductMemberBinding):
            if item.artifact is not None:
                stack.append(item.artifact.reference)
        elif isinstance(item, DeliveryMember):
            stack.append(item.artifact.reference)
        elif isinstance(item, DeliveryIntent):
            stack.append(item.members)
        elif isinstance(item, NamedEffectIntent):
            stack.append(item.retained_ancestor)
            stack.append(item.prerequisites)
        elif isinstance(item, Mapping):
            # Maps of archive entries and maintenance prerequisites may contain
            # named carriers directly. Scientific cell buffers are not traversed.
            stack.extend(value for value in item.values() if isinstance(value, (
                Mapping, tuple, list, ImmutableMaterialRef, StagedMaterialRef, IdentifiedMaterial, RetainedRepresentation)))
        elif isinstance(item, (tuple, list)):
            stack.extend(item)


class InvocationSubjects:
    """Track temporary carriers and effects belonging to the invocation."""

    def __init__(self, inputs, retention_inputs, describe):
        self.inputs = inputs
        self.retention_inputs = retention_inputs
        self.describe = describe
        self.staged = {}
        self.retained = {}
        self.effects = {}
        self.submitted_receipts = {}
        self._indexed = False

    def _index(self):
        if self._indexed:
            return
        self._indexed = True
        for name, value in self.inputs.items():
            may_read_basis = name in self.retention_inputs
            descriptor = self.describe(value)
            carriers = descriptor.input_references if descriptor is not None else _carriers(value)
            for material in carriers:
                self.admit_material(material, read_basis=may_read_basis)
            if isinstance(value, EffectReceipt):
                self.effects[value.effect_id] = value.kind
                self.submitted_receipts[value.effect_id] = value
            elif isinstance(value, ProductPublicationIntent):
                effect_id = 'product:' + fingerprint((value.expected.stream_id, value))
                self.effects[effect_id] = 'product.publication'
            elif isinstance(value, DeliveryIntent):
                selected = self.inputs.get('member')
                for member in value.members:
                    if selected is None or selected == member:
                        self.effects[value.member_effect_id(member)] = 'storage.write'
                if selected is None and value.marker_destination is not None:
                    self.effects[fingerprint(('product.delivery.marker', value.identity))] = 'storage.write'

    def admit_material(self, value, *, read_basis=True):
        if isinstance(value, StagedMaterialRef):
            self.staged[value.stage_id] = value
        elif isinstance(value, ImmutableMaterialRef) and value.effect_id is not None:
            current, allowed = self.retained.get(value.effect_id, ((), False))
            if not any(same_physical_reference(value, reference) for reference in current):
                current = (*current, value)
            self.retained[value.effect_id] = (current, allowed or read_basis)

    def verify_carrier(self, value):
        self._index()
        if isinstance(value, StagedMaterialRef):
            allowed = self.staged.get(value.stage_id) == value
        elif isinstance(value, ImmutableMaterialRef):
            refs, _ = self.retained.get(value.effect_id, ((), False))
            allowed = any(same_physical_reference(value, reference) for reference in refs)
        else:
            return
        if not allowed:
            raise ExecutionFailure('provider.undeclared', context={'subject': 'material.reader'})

    def effect_kind(self, effect_id):
        self._index()
        return self.effects.get(effect_id)

    def matches_receipt(self, receipt):
        supplied = self.submitted_receipts.get(receipt.effect_id)
        return supplied is None or (supplied.kind == receipt.kind and supplied.resource == receipt.resource
                                  and same_effect_intent(supplied.intent, receipt.intent))

    def admit_receipt(self, receipt):
        for reference in _carriers(receipt.intent):
            self.admit_material(reference, read_basis=False)

    def has_retained(self, effect_id):
        self._index()
        return effect_id in self.retained

    def retained_receipt(self, effect_id, receipt, *, require_basis=False):
        self._index()
        references, basis = self.retained.get(effect_id, ((), False))
        if receipt is None:
            return False
        return bool((basis or not require_basis) and receipt.kind == 'storage.write'
            and receipt.status == 'confirmed'
            and any(same_physical_reference(receipt.value, reference) for reference in references))
