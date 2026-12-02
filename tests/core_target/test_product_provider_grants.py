"""Product writes require their exact live canonical effect grant."""
from dataclasses import replace
from datetime import datetime, timezone

import pytest

from test_scoped_provider_access import scope, view
from stratbox.core.effects.execution import EffectOwner
from stratbox.core.runtime.products import delivery_binding, publication_binding
from stratbox.shared.data.codecs.identity import fingerprint
from stratbox.shared.data.expectations import ExpectationSet, MemberKey
from stratbox.shared.data.materials.carriers import ImmutableMaterialRef
from stratbox.shared.data.product_lifecycle import (
    ArtifactBinding, DeliveryIntent, DeliveryMember, DeliveryMemberOutcome,
    ProductDeliveryReceipt, ProductPublicationIntent, ProductSlotKey, PublicationToken,
)
from stratbox.shared.data.state_evidence import AcceptedUseRef
from stratbox.shared.errors.failures import ExecutionFailure
from stratbox.shared.identity import ByteIdentity


class Backend:
    def __init__(self):
        self.calls = []

    def storage_scope(self):
        return 'fixture.products'

    def commit_product_transition(self, intent, **occurrence):
        self.calls.append(intent)
        return {'status': 'confirmed'}

    def record_product_delivery(self, intent, receipt, **occurrence):
        self.calls.append((intent, receipt))
        return {'status': 'confirmed'}


def test_product_transition_grant_cannot_mutate_another_exact_edition():
    owner, raw = EffectOwner(lambda: None, capacity=10), Backend()
    provider = view('products', raw, owner, 'publication')
    slot = ProductSlotKey('fixture.product')
    edition = AcceptedUseRef(raw.storage_scope(), 'edition-one', 'value-one')
    intent = ProductPublicationIntent('publish', 'publish', slot, PublicationToken(raw.storage_scope(), slot),
        edition, 'Explicit fixture.', datetime.now(timezone.utc))
    with pytest.raises(ExecutionFailure, match='inactive_authority'):
        provider.commit_product_transition(intent)

    def action():
        forged = replace(intent, edition=replace(edition, accepted_value_id='edition-two'))
        with pytest.raises(ExecutionFailure, match='identity_conflict'):
            provider.commit_product_transition(forged)
        return provider.commit_product_transition(intent)

    result = owner.execute(scope('publication'), 'product.publication',
        'product:' + fingerprint((raw.storage_scope(), intent)), action,
        resource=slot.identity, intent=publication_binding(raw.storage_scope(), intent))
    assert result.status == 'confirmed' and raw.calls == [intent]


def test_delivery_record_grant_binds_exact_receipt_and_canonical_scope():
    owner, raw = EffectOwner(lambda: None, capacity=10), Backend()
    provider = view('products', raw, owner, 'delivery')
    edition = AcceptedUseRef(raw.storage_scope(), 'edition', 'edition-value')
    representation = AcceptedUseRef(raw.storage_scope(), 'representation', 'representation-value')
    physical = ImmutableMaterialRef('objects/source', ByteIdentity.of(b'fixture'),
        effect_id='retention', provider_scope='fixture.files')
    artifact = ArtifactBinding(representation, physical, physical.effect_id, 'profile', physical.identity)
    key = MemberKey('product_delivery', 'fixture.delivery', (('role', 'table'),))
    intent = DeliveryIntent('delivery', edition, ExpectationSet(key.scope, 'basis', required=(key,), closed=True),
        (DeliveryMember(key, artifact, 'table.csv', destination_provider_scope='fixture.files'),),
        'fixture.files', 'fixture.destination', purpose='historical')
    receipt = ProductDeliveryReceipt(intent.identity, intent.delivery_id, edition,
        (DeliveryMemberOutcome(key, 'confirmed', effect_id='physical'),), 'confirmed', intent.provider_scope)

    def action():
        forged = replace(receipt, members=(DeliveryMemberOutcome(key, 'unknown', effect_id='physical'),),
                         outcome='unknown', verification='unverified')
        with pytest.raises(ExecutionFailure, match='identity_conflict'):
            provider.record_product_delivery(intent, forged)
        return provider.record_product_delivery(intent, receipt)

    result = owner.execute(scope('delivery'), 'product.delivery',
        fingerprint(('product.delivery.record', raw.storage_scope(), intent.identity, receipt.identity)), action,
        resource=intent.delivery_id, intent=delivery_binding(raw.storage_scope(), intent, 'record', receipt))
    assert result.status == 'confirmed' and raw.calls == [(intent, receipt)]
