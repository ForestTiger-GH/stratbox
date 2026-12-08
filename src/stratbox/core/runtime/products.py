"""Narrow product capabilities over the existing canonical evidence owner."""
from __future__ import annotations

from datetime import datetime, timezone

from stratbox.core.effects.contracts import EffectEvidence
from stratbox.shared.data.codecs.identity import fingerprint
from stratbox.shared.errors import StratboxValueError


class ProductsProvider:
    """Share canonical state and physical observations without another runtime."""

    def __init__(self, evidence, *, products, lifecycle, effect_lookup):
        self.__evidence, self.__products = evidence, products
        self.__lifecycle = lifecycle
        self.__effect_lookup = effect_lookup

    def storage_scope(self):
        return self.__evidence.stream_id

    def knowledge_cut(self):
        return self.__evidence.knowledge_cut()

    def product_token(self, slot, **budget):
        return self.__products.product_token(slot, **budget)

    def product_edition(self, reference, **budget):
        return self.__products.product_edition(reference, **budget)

    def product_edition_record(self, reference, **budget):
        return self.__products.product_edition_record(reference, **budget)

    def product_editions(self, query):
        return self.__products.product_editions(query)

    def product_history(self, query):
        return self.__products.product_history(query)

    def product_transition_detail(self, transition_id, **budget):
        return self.__products.product_transition_detail(transition_id, **budget)

    def commit_product_transition(self, intent, **occurrence):
        return self.__products.commit_product_transition(intent, **occurrence)

    def resolve_product_transition(self, transition, *, effect_id=None,
                                   intent=None, max_bytes=4 * 1024**2):
        record = self.__products.resolve_product_transition(transition, max_bytes=max_bytes)
        if effect_id is None and intent is None:
            return record
        scope = self.storage_scope()
        expected = publication_binding(scope, transition)
        if (intent != expected or effect_id != "product:" + fingerprint((scope, transition))):
            raise StratboxValueError("effect.evidence_binding_conflict")
        if record is None:
            return None
        return EffectEvidence(effect_id, "product.publication", scope,
            fingerprint(intent), "confirmed", "canonical_product_transition",
            fingerprint(record), datetime.now(timezone.utc), record)

    def register_product_delivery(self, intent, **occurrence):
        return self.__products.register_product_delivery(intent, **occurrence)

    def record_product_delivery(self, intent, receipt, **occurrence):
        if 'effect_reader' in occurrence:
            raise StratboxValueError('effect.evidence_binding_conflict')
        return self.__products.record_product_delivery(intent, receipt,
            effect_reader=self.__effect_lookup, **occurrence)

    def product_delivery(self, identity, **budget):
        return self.__products.product_delivery(identity, **budget)

    def resolve_product_delivery(self, intent, receipt=None, **budget):
        return self.__products.resolve_product_delivery(intent, receipt, **budget)

    def product_deliveries(self, query):
        return self.__products.product_deliveries(query)

    def accepted_record(self, reference, **budget):
        return self.__evidence.accepted_record(reference, **budget)

    def accepted_summary(self, reference, **budget):
        return self.__evidence.accepted_summary(reference, **budget)

    def value(self, reference, **budget):
        return self.__evidence.value(reference, **budget)

    def value_size(self, reference, **budget):
        return self.__evidence.value_size(reference, **budget)

    def proof(self, reference, *, max_bytes):
        return self.__evidence.proof(reference, max_bytes=max_bytes)

    def qualifications(self, reference, **budget):
        return self.__evidence.qualifications(reference, **budget)

    def dependencies(self, reference, **budget):
        return self.__evidence.dependencies(reference, **budget)

    def basis_uses(self, query):
        return self.__evidence.basis_uses(query)

    def currentness(self, request):
        return self.__evidence.currentness(request)

    def impact(self, request):
        return self.__evidence.impact(request)

    def available(self, reference, *, max_bytes):
        return self.__lifecycle.available(reference, max_bytes=max_bytes)

    def confirmed_effects(self, identities, **budget):
        return self.__lifecycle.confirmed_effects(identities, **budget)


def publication_binding(scope, transition):
    """Expose the exact conditional obligation to normal effect admission."""
    return {"provider_scope": scope, "transition_identity": fingerprint(transition),
            "operation": transition.operation, "expected_token": transition.expected}


def delivery_binding(scope, intent, phase, receipt=None):
    """Keep the canonical obligation scope separate from its physical provider."""
    binding = {'provider_scope': scope, 'delivery_identity': intent.identity, 'phase': phase}
    if phase == 'record':
        from stratbox.shared.data.product_lifecycle import ProductDeliveryReceipt
        if not isinstance(receipt, ProductDeliveryReceipt):
            raise StratboxValueError('product.delivery_invalid')
        binding['receipt_identity'] = receipt.identity
    elif phase != 'register' or receipt is not None:
        raise StratboxValueError('product.delivery_invalid')
    return binding
