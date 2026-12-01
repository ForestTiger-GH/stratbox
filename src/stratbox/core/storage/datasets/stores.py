"""Dataset providers keep immutable snapshots independently of render artifacts."""
from stratbox.shared.errors import StratboxError, StratboxValueError
from dataclasses import replace
from pathlib import Path
from threading import RLock
import json

from stratbox.shared.data.datasets.models import SourceDataset, SnapshotRef
from stratbox.shared.data.codecs.canonical import canonical_tree
from stratbox.shared.data.codecs.portable import restore_tree
from stratbox.shared.data.codecs.identity import fingerprint
from stratbox.shared.data.selection import ObservationQuery, observation_query, select_observations
from stratbox.shared.identity import ByteIdentity


def _select(dataset, query):
    if query is None:
        return dataset
    query = observation_query(query)
    # Reading an immutable snapshot without a projection preserves its exact
    # identity, including its original coverage and lineage.
    return dataset if query == ObservationQuery() else select_observations(dataset, query)


class MemoryDatasetStore:
    provider_id = "datasets.memory"

    def __init__(self, *, scope_id):
        if not scope_id:
            raise StratboxValueError("dataset.explicit_scope_required")
        self.scope_id, self._values, self._lock = scope_id, {}, RLock()
        self._identities = {}

    def ingest(self, dataset, *, destination, identity):
        if not isinstance(dataset, SourceDataset) or fingerprint(dataset) != identity:
            raise StratboxValueError("dataset.identity_mismatch")
        # Canonical round trip creates an independently owned retained value.
        retained = restore_tree(canonical_tree(dataset))
        key = str(destination).rstrip("/") + "/" + identity
        with self._lock:
            self._values.setdefault(key, retained)
            self._identities.setdefault(key, identity)
        return SnapshotRef(key, self.provider_id, identity, self.scope_id)

    def available(self, reference, *, max_bytes):
        if type(max_bytes) is not int or max_bytes < 1:
            raise StratboxValueError('dataset.snapshot_size_limit')
        if not isinstance(reference, SnapshotRef):
            raise StratboxValueError('dataset.snapshot_conflict')
        if (reference.provider_id != self.provider_id or reference.provider_scope != self.scope_id):
            return {'status': 'unknown', 'bytes_used': 0}
        with self._lock:
            if reference.snapshot_id not in self._values:
                return {'status': 'missing', 'bytes_used': 0}
            # Ingest installs an owned immutable portable value and exact
            # identity together; availability performs no scientific re-read.
            status = 'available' if self._identities.get(reference.snapshot_id) == reference.identity else 'unknown'
            return {'status': status, 'bytes_used': 0}

    def query(self, reference, query):
        with self._lock:
            value = self._values[reference.snapshot_id]
        if reference.provider_id != self.provider_id or reference.provider_scope != self.scope_id or fingerprint(value) != reference.identity:
            raise StratboxValueError("dataset.snapshot_conflict")
        return _select(restore_tree(canonical_tree(value)), query)


class FileDatasetStore:
    provider_id = "datasets.files"

    def __init__(self, directory, *, admitted_types=None, max_bytes=256 * 1024 * 1024):
        from stratbox.core.storage.filestore import LocalFileStore
        self.directory = Path(directory).resolve()
        from stratbox.core.storage.schema import ensure_directory_schema
        ensure_directory_schema(self.directory, 'datasets')
        self.scope_id, self.store = str(self.directory), LocalFileStore(str(self.directory))
        self.admitted_types, self.max_bytes = dict(admitted_types or {}), max_bytes

    def ingest(self, dataset, *, destination, identity):
        if not isinstance(dataset, SourceDataset) or fingerprint(dataset) != identity:
            raise StratboxValueError("dataset.identity_mismatch")
        raw = json.dumps(canonical_tree(dataset), sort_keys=True, separators=(",", ":")).encode()
        if len(raw) > self.max_bytes:
            raise StratboxValueError("dataset.snapshot_size_limit")
        # Fail unsupported replay before any effect.
        if fingerprint(restore_tree(json.loads(raw), admitted_types=self.admitted_types)) != identity:
            raise StratboxValueError("dataset.replay_identity_mismatch")
        namespace = fingerprint(str(destination))
        location = f"{namespace}/{ByteIdentity.of(raw).sha256}"
        self.store.create_immutable(location, raw)
        return SnapshotRef(location, self.provider_id, identity, self.scope_id)

    def query(self, reference, query):
        if reference.provider_id != self.provider_id or reference.provider_scope != self.scope_id:
            raise StratboxValueError("dataset.provider_mismatch")
        with self.store.open_read(reference.snapshot_id) as stream:
            raw = stream.read(self.max_bytes + 1)
        if len(raw) > self.max_bytes:
            raise StratboxValueError("dataset.snapshot_size_limit")
        value = restore_tree(json.loads(raw), admitted_types=self.admitted_types)
        if not isinstance(value, SourceDataset) or fingerprint(value) != reference.identity:
            raise StratboxValueError("dataset.snapshot_conflict")
        return _select(value, query)


    def available(self, reference, *, max_bytes):
        """Verify one exact retained snapshot under a per-call byte bound."""
        if type(max_bytes) is not int or not 1 <= max_bytes <= 1024**3:
            raise StratboxValueError('dataset.snapshot_size_limit')
        if not isinstance(reference, SnapshotRef):
            raise StratboxValueError('dataset.snapshot_conflict')
        if reference.provider_id != self.provider_id or reference.provider_scope != self.scope_id:
            return {'status': 'unknown', 'bytes_used': 0}
        try:
            with self.store.open_read(reference.snapshot_id) as stream:
                raw = stream.read(min(max_bytes, self.max_bytes + 1))
        except FileNotFoundError:
            return {'status': 'missing', 'bytes_used': 0}
        except (OSError, StratboxError):
            return {'status': 'unknown', 'bytes_used': 0}
        # Reaching the request boundary leaves EOF unproved. A larger explicit
        # budget can verify it without an uncharged extra read.
        if len(raw) >= max_bytes or len(raw) > self.max_bytes:
            return {'status': 'unknown', 'bytes_used': len(raw)}
        try:
            value = restore_tree(json.loads(raw), admitted_types=self.admitted_types)
        except (ValueError, TypeError, KeyError):
            return {'status': 'unknown', 'bytes_used': len(raw)}
        status = 'available' if isinstance(value, SourceDataset) and fingerprint(value) == reference.identity else 'unknown'
        return {'status': status, 'bytes_used': len(raw)}
