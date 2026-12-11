"""Counts of exact recorded product deliveries and verified named copies."""

from collections import Counter

from stratbox.shared.data.materials.effects import NamedEffectIntent, NamedMaterialReceipt
from stratbox.shared.data.product_lifecycle import ProductDeliveryRecord


class DeliveryIndex:
    def __init__(self):
        self._states = {}
        self._counts = {'products': Counter(), 'files': Counter()}

    def observe(self, receipt):
        if (receipt.kind == 'product.delivery' and receipt.status == 'confirmed'
                and isinstance(receipt.value, ProductDeliveryRecord)):
            product = receipt.value
            key = 'products', product.delivery_intent.delivery_id
            status = product.receipt.outcome if product.receipt is not None else 'pending'
            sequence = product.outcome_sequence if product.outcome_sequence is not None else product.created_sequence
        elif (receipt.kind == 'storage.write' and isinstance(receipt.intent, NamedEffectIntent)
              and receipt.intent.operation == 'copy'):
            key = 'files', receipt.effect_id
            status, sequence = receipt.status, receipt.revision
            named = receipt.value
            if status == 'confirmed' and (not isinstance(named, NamedMaterialReceipt)
                    or named.status != 'confirmed' or named.identity != receipt.intent.identity
                    or named.destination != receipt.intent.destination
                    or named.provider_scope != receipt.intent.provider_scope):
                status = 'unknown'
        else:
            return False
        previous_sequence, previous = self._states.get(key, (-1, None))
        if sequence < previous_sequence:
            return False
        self._states[key] = sequence, status
        if previous == status:
            return False
        counts = self._counts[key[0]]
        if previous is not None:
            counts[previous] -= 1
            if not counts[previous]:
                del counts[previous]
        counts[status] += 1
        return True

    def snapshot(self):
        return {key: dict(counts) for key, counts in self._counts.items()}
