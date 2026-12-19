"""Download-only session without writer bootstrap, migration or publisher access."""
from threading import RLock

from stratbox.core.storage.space.reader import CatalogReader
from stratbox.sdk.space.access import TransferAccess


class TransferReader(TransferAccess):
    def __init__(self, root, *, snapshot=None):
        from stratbox.actions.catalog import catalog_snapshot
        self._catalog = snapshot if snapshot is not None else catalog_snapshot()
        self.routes = self._catalog.routes
        self._gate, self._closing = RLock(), False
        self.store = CatalogReader(root)
        self.root, self.space_id = self.store.root, self.store.space_id

    def _check(self):
        self.store.ensure_open()

    def __enter__(self):
        self._check()
        return self

    def __exit__(self, *exc):
        self.close()

    def close(self):
        self._closing = True
        with self._gate:
            self.store.close()

    def _new_box(self, *, extra_providers):
        from stratbox.sdk.client import StrategyBox
        self._check()
        return StrategyBox(snapshot=self._catalog, providers=extra_providers, provider_discovery=False)

    def open_result(self, task, run_id):
        from stratbox.sdk.space.results.receipts import reopen
        with self._gate:
            self._check()
            return reopen(self, task, run_id, preview=True)

    def _export_query(self, snapshot, query, **options):
        from stratbox.sdk.space.universe import Universe
        self._check()
        return Universe(self.root, self.store, box=self._new_box).export_query(snapshot, query, **options)

    def read(self, ref):
        return self.store.read(ref, fallback=True)

    def member(self, key):
        ref = self.store.member(key)
        if ref.key != key or self.store.check_receipts((ref,)):
            raise ValueError('A verified immutable member key is required.')
        return ref
