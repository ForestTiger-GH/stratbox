"""Physical availability is observed through exact providers and finite reads."""
from contextlib import contextmanager
from dataclasses import replace
from io import BytesIO
from datetime import datetime, timezone

from stratbox.core.materials.references import provider_scope
from stratbox.core.processing.availability_evidence import qualified_availability
from stratbox.core.runtime.lifecycle import LifecycleProvider
from stratbox.shared.data.materials.carriers import ImmutableMaterialRef
from stratbox.shared.identity import ByteIdentity


class Store:
    immutable_content = True
    provider_id = 'filestore'

    def __init__(self):
        self.data = {'file': b'abcd'}
        self.reads = 0

    def storage_scope(self, location):
        return 'fixture-physical-store'

    @contextmanager
    def open_read(self, location):
        self.reads += 1
        if location not in self.data:
            raise FileNotFoundError(location)
        with BytesIO(self.data[location]) as source:
            yield source


def reference(store):
    return ImmutableMaterialRef('file', ByteIdentity.of(b'abcd'),
        provider_scope=provider_scope(store, 'file'))


def test_immutable_reference_verification_binds_scope_exact_bytes_and_read_limit():
    store = Store()
    provider = LifecycleProvider(None, providers={'filestore': store})
    ref = reference(store)
    assert provider.available(ref, max_bytes=5) == {
        'status': 'available', 'bytes_used': 4, 'observed_identity': ref.identity}
    reads = store.reads
    assert provider.available(ref, max_bytes=3)['status'] == 'unknown'
    assert provider.available(replace(ref, provider_scope='other'), max_bytes=5)['status'] == 'unknown'
    assert store.reads == reads
    store.data['file'] = b'changed'
    assert provider.available(ref, max_bytes=5)['status'] == 'unknown'
    del store.data['file']
    assert provider.available(ref, max_bytes=5)['status'] == 'missing'


def test_availability_evidence_uses_explicit_clock_and_real_provider_result():
    store = Store()
    provider = LifecycleProvider(None, providers={'filestore': store})
    now = datetime(2026, 12, 1, tzinfo=timezone.utc)
    evidence, cost = qualified_availability(provider, reference(store), evaluation_time=now, max_bytes=5)
    assert evidence.status == 'available' and evidence.checked_at == now and cost == 4
    unknown, cost = qualified_availability(provider, reference(store), evaluation_time=now, max_bytes=0)
    assert unknown.status == 'unknown' and cost == 0


def test_effect_confirmations_come_from_exact_execution_receipts():
    from stratbox.core.effects.contracts import EffectReceipt
    receipts = {'valid': EffectReceipt('valid', 'storage.write', 'confirmed'),
                'uncertain': EffectReceipt('uncertain', 'storage.write', 'unknown'),
                'wrong-id': EffectReceipt('another', 'storage.write', 'confirmed')}
    provider = LifecycleProvider(None, effect_lookup=receipts.get)
    assert provider.confirmed_effects(('valid', 'uncertain', 'wrong-id', 'missing')) == ('valid',)
    assert LifecycleProvider(None).confirmed_effects(('valid',)) == ()


def test_snapshot_availability_uses_exact_provider_scope_and_finite_file_read(tmp_path):
    from stratbox.core.storage.datasets.stores import MemoryDatasetStore, FileDatasetStore
    from stratbox.shared.data.datasets.models import SourceDataset
    from stratbox.shared.data.codecs.identity import fingerprint
    dataset = SourceDataset('fixture', ({'value': 1},))
    for store in (MemoryDatasetStore(scope_id='fixture'), FileDatasetStore(tmp_path / 'snapshots')):
        ref = store.ingest(dataset, destination='fixture', identity=fingerprint(dataset))
        provider = LifecycleProvider(None, providers={'datasets': store})
        assert provider.available(ref, max_bytes=1024**2)['status'] == 'available'
        assert provider.available(replace(ref, provider_scope='foreign'), max_bytes=1024**2)['status'] == 'unknown'
        assert provider.available(replace(ref, identity='wrong'), max_bytes=1024**2)['status'] == 'unknown'
        if isinstance(store, FileDatasetStore):
            small = provider.available(ref, max_bytes=10)
            assert small == {'status': 'unknown', 'bytes_used': 10}
            assert provider.available(replace(ref, snapshot_id='absent'), max_bytes=1024**2)['status'] == 'missing'
