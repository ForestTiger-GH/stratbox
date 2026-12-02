"""Physical observation failures preserve exact immutable product history."""
from contextlib import contextmanager
from datetime import datetime, timezone

import pytest

from stratbox.core.storage.filestore import LocalFileStore
from stratbox.sdk import StrategyBox
from stratbox.shared.data.product_lifecycle import ProductAvailabilityRequest, ProductPublicationIntent
from product_lifecycle_helpers import build_product


@pytest.mark.parametrize('status', ('denied', 'unavailable', 'unknown'))
def test_physical_read_refusals_remain_distinct_without_rewriting_published_edition(tmp_path, monkeypatch, status):
    store = LocalFileStore(tmp_path)
    with StrategyBox(providers={'filestore': store}) as box:
        product = build_product(box)
        intent = ProductPublicationIntent('availability-original', 'publish', product.scope.slot,
            box.products.current(product.scope.slot), product.reference,
            'Publish before the controlled physical observation refusal.', datetime.now(timezone.utc))
        with box.invoke('command.release.publish', inputs={'intent': intent}) as result:
            assert result.outcome == 'succeeded', result.diagnostics
        before = box.evidence.knowledge_cut(), box.products.current(product.scope.slot)
        if status == 'unavailable':
            monkeypatch.setattr(store, 'open_read', None)
        else:
            @contextmanager
            def refuse_read(location):
                if status == 'denied':
                    raise PermissionError('controlled physical access refusal')
                raise OSError('controlled unclassified physical read failure')
                yield  # pragma: no cover - context manager deliberately refuses entry
            monkeypatch.setattr(store, 'open_read', refuse_read)
        observed, = box.products.availability(ProductAvailabilityRequest(
            product.reference, datetime.now(timezone.utc)))
        assert observed.status == status and observed.observed_identity is None
        assert observed.expected_identity == product.member.artifact.byte_identity
        assert box.products.value(product.reference) == product.edition
        assert (box.evidence.knowledge_cut(), box.products.current(product.scope.slot)) == before
        assert len(box.products.history(slot=product.scope.slot).records) == 1
