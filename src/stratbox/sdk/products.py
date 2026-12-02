"""One public product facade for catalog discovery and bounded canonical reads."""
from __future__ import annotations

from stratbox.shared.errors import StratboxTypeError, StratboxValueError


class ProductAPI:
    """Product writes remain ordinary prepared Actions on the existing runtime."""

    def __init__(self, box):
        self._box = box

    @property
    def _provider(self):
        self._box._check_open()
        return self._box.session.resolve_provider('products')

    def definition(self, product_id, *, snapshot=None):
        selected = self._box._select_snapshot(snapshot)
        return selected.domains.get(product_id, kind='product')

    def page(self, *, domain_id=None, query=None, offset=0, limit=100, snapshot=None):
        from stratbox.sdk.client import CatalogPage
        if (type(offset) is not int or offset < 0 or type(limit) is not int
                or not 1 <= limit <= 200 or query is not None and not isinstance(query, str)):
            raise StratboxValueError('sdk.page_invalid')
        selected = self._box._select_snapshot(snapshot)
        records = sorted((product for name, domain in selected.domains.domains.items()
            if domain_id is None or domain_id == name for product in domain.products.values()
            if query is None or query.casefold() in product.id.casefold()), key=lambda record: record.id)
        stop = min(offset + limit, len(records))
        return CatalogPage(tuple(records[offset:stop]), offset, len(records),
                           stop if stop < len(records) else None)

    def list(self, **query):
        return self.page(**query).entries

    def describe(self, product_id, *, snapshot=None, offset=0, limit=100, max_bytes=65536):
        from stratbox.sdk.machine_products import product_view
        selected = self._box._select_snapshot(snapshot)
        record = selected.domains.get(product_id, kind='product')
        value = product_view(record.product_contract, offset=offset, limit=limit, max_bytes=max_bytes)
        value['catalog_identity'] = selected.identity
        # Preserve the caller's complete byte budget after adding the snapshot binding.
        from stratbox.sdk.machine_evidence import _size
        if _size(value) > max_bytes:
            raise StratboxValueError('evidence.page_limit')
        return value

    def requirements(self, scope, *, snapshot=None):
        """Expand authored obligations before observing execution outcomes."""
        from stratbox.actions.catalog.product_contracts import resolve_product_requirements
        from stratbox.shared.data.product_lifecycle import ProductScope
        if not isinstance(scope, ProductScope):
            raise StratboxTypeError('product.scope_invalid')
        selected = self._box._select_snapshot(snapshot)
        record = selected.domains.get(scope.product_id, kind='product')
        requirements = record.product_contract.requirements(scope, selected.identity)
        return resolve_product_requirements(selected, requirements)

    def expectations(self, scope, *, snapshot=None):
        return self.requirements(scope, snapshot=snapshot).expectation

    def editions(self, query=None, **options):
        from stratbox.shared.data.product_lifecycle import ProductEditionQuery
        if query is not None and options:
            raise StratboxValueError('product.query_invalid')
        return self._provider.product_editions(query or ProductEditionQuery(**options))

    def current(self, slot, *, cut=None, max_bytes=4 * 1024**2):
        """Read a publication token; suitability and availability remain separate."""
        return self._provider.product_token(slot, cut=cut, max_bytes=max_bytes)

    def edition(self, reference, *, max_bytes=1024**2):
        """Return exact compact edition metadata without loading its members."""
        return self._provider.product_edition_record(reference, max_bytes=max_bytes)

    def value(self, reference, *, max_bytes=4 * 1024**2):
        """Read one exact immutable edition under an explicit body budget."""
        return self._provider.product_edition(reference, max_bytes=max_bytes)

    def manifest(self, reference, *, offset=0, limit=100, max_bytes=65536,
                 max_read_bytes=4 * 1024**2):
        from stratbox.sdk.machine_products import product_view
        from stratbox.sdk.machine_evidence import _reference, _size
        edition = self.value(reference, max_bytes=max_read_bytes)
        result = product_view(edition.manifest, offset=offset, limit=limit, max_bytes=max_bytes)
        result['edition'] = _reference(reference)
        if _size(result) > max_bytes:
            raise StratboxValueError('evidence.page_limit')
        return result

    def history(self, query=None, **options):
        from stratbox.shared.data.product_lifecycle import ProductHistoryQuery
        if query is not None and options:
            raise StratboxValueError('product.query_invalid')
        return self._provider.product_history(query or ProductHistoryQuery(**options))

    def transition(self, intent, *, max_bytes=4 * 1024**2):
        return self._provider.resolve_product_transition(intent, max_bytes=max_bytes)

    def transition_detail(self, transition_id, *, max_bytes=4 * 1024**2):
        """Read historical reason, predecessor and exact proof without mutation."""
        return self._provider.product_transition_detail(transition_id, max_bytes=max_bytes)

    def currentness(self, request):
        from stratbox.core.processing.products import assess_product
        return assess_product(self._provider, request)

    def impact(self, request):
        from stratbox.core.processing.products import product_impact
        return product_impact(self._provider, request)

    def availability(self, request):
        from stratbox.core.processing.products import product_availability
        return product_availability(self._provider, request)

    def delivery(self, delivery_id, *, max_bytes=4 * 1024**2):
        return self._provider.product_delivery(delivery_id, max_bytes=max_bytes)

    def deliveries(self, query=None, **options):
        from stratbox.shared.data.product_lifecycle import ProductDeliveryQuery
        if query is not None and options:
            raise StratboxValueError('product.query_invalid')
        return self._provider.product_deliveries(query or ProductDeliveryQuery(**options))

    def plan_correction(self, request):
        from stratbox.core.processing.products import plan_correction
        return plan_correction(self._provider, request)

    def processing(self, goal, *, evaluated_at, snapshot=None):
        """Assess exact member reuse and finite work for the common planner."""
        from stratbox.core.processing.product_work import assess_product_work
        return assess_product_work(self._provider, self._box._select_snapshot(snapshot), goal,
                                   evaluated_at=evaluated_at)

    def plan_delivery(self, intent, *, snapshot=None, constraints=None):
        """Prepare a finite delivery plan; execution is a separate explicit call."""
        from stratbox.shared.data.product_lifecycle import DeliveryIntent
        if not isinstance(intent, DeliveryIntent):
            raise StratboxTypeError('product.delivery_invalid')
        return self._box.prepare('operation.delivery.deliver', inputs={'intent': intent},
                                 snapshot=snapshot, constraints=constraints)
