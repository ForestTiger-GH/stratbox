from concurrent.futures import ThreadPoolExecutor
from io import BytesIO
from contextlib import contextmanager
from hashlib import sha256
import sqlite3
from threading import Barrier

import pytest

from stratbox.core.effects.state import FileEffectState
from stratbox.core.storage.filestore import LocalFileStore
from stratbox.core.storage.bytes import write_verified_bytes
from stratbox.sdk.profile import LocalProfile, PersistentLimits
from stratbox.shared.data.materials.carriers import Material
from stratbox.shared.errors import StratboxRuntimeError
from stratbox.shared.identity import ByteIdentity


def test_immutable_write_serializes_competing_contents(tmp_path):
    store = LocalFileStore(root=str(tmp_path))
    barrier = Barrier(2)

    def write(data):
        barrier.wait()
        return write_verified_bytes(
            "artifact.bin",
            data,
            store=store,
            expected_sha256=ByteIdentity.of(data).sha256,
        )

    with ThreadPoolExecutor(max_workers=2) as pool:
        results = list(pool.map(write, (b"one", b"two")))
    assert sorted(item.status for item in results) == ["failed", "stored"]
    current = store.read_bytes("artifact.bin")
    assert (
        write_verified_bytes(
            "artifact.bin",
            current,
            store=store,
            expected_sha256=ByteIdentity.of(current).sha256,
        ).status
        == "already_present"
    )


def test_read_back_mismatch_and_lost_acknowledgement_are_uncertain():
    class Store:
        def __init__(self, *, lost_ack):
            self.lost_ack = lost_ack
            self.calls = 0

        def create_if_absent(self, path, data):
            self.calls += 1
            if self.lost_ack:
                raise ConnectionError("lost acknowledgement")
            return True

        def open_read(self, path):
            return BytesIO(b"bad")

    digest = ByteIdentity.of(b"yes").sha256
    store = Store(lost_ack=False)
    assert (
        write_verified_bytes(
            "x", b"yes", store=store, expected_sha256=digest
        ).diagnostic_code
        == "effect.read_back_mismatch"
    )
    lost = Store(lost_ack=True)
    assert (
        write_verified_bytes("x", b"yes", store=lost, expected_sha256=digest).status
        == "unknown"
    )
    assert lost.calls == 1
    assert (
        write_verified_bytes(
            "x", b"yes", store=object(), expected_sha256=digest
        ).diagnostic_code
        == "provider.capability_missing"
    )
    bad = write_verified_bytes("x", b"no", store=lost, expected_sha256=digest)
    assert bad.diagnostic_code == "input.digest_mismatch"
    assert lost.calls == 1


def test_large_logical_basis_is_independent_of_durable_receipt_size(tmp_path):
    state, files = tmp_path / 'profile', tmp_path / 'files'
    occurrences = []
    with LocalProfile(state, artifact_root=files) as profile:
        effect_state = profile.providers['effect_state']
        for megabytes in (0, 7, 9, 20):
            data = str(megabytes).encode()
            source_metadata = str(megabytes % 3) * megabytes * 1024**2
            material = Material(data, metadata={'evidence': source_metadata})
            with profile.box.invoke('command.artifact.commit', inputs={
                    'material': material, 'destination': 'quarantine'}) as result:
                assert result.outcome == 'succeeded', result.diagnostics
                receipt = result.output('receipt')
                assert receipt.status == 'confirmed' and not receipt.value.metadata
                assert result.output('reference').metadata['evidence'] == source_metadata
            assert (files / receipt.value.location).read_bytes() == data
            with sqlite3.connect(state / 'effects' / 'effects.sqlite') as database:
                raw, = database.execute('SELECT length(body) FROM receipts WHERE effect_id=?',
                    (receipt.effect_id,)).fetchone()
                chunks = database.execute('SELECT data FROM retention_basis_chunks WHERE sha256=? ORDER BY ordinal',
                    (receipt.retention_basis.sha256,))
                digest = sha256()
                for chunk, in chunks:
                    digest.update(chunk)
            assert raw < 32 * 1024 and digest.hexdigest() == receipt.retention_basis.sha256
            occurrences.append((raw, receipt))
        assert max(raw for raw, _ in occurrences) - min(raw for raw, _ in occurrences) < 32
        assert sum(receipt.retention_basis.size for _, receipt in occurrences) == effect_state.usage()['retention_basis_bytes']
    reopened = FileEffectState(state / 'effects')
    last = occurrences[-1][1]
    evidence = reopened.read_retention_basis(last.effect_id, max_bytes=last.retention_basis.size)
    assert last.retention_basis.size > 16 * 1024**2 and evidence['metadata']['evidence'] == '2' * 20 * 1024**2
    with pytest.raises(StratboxRuntimeError, match='retention_basis_size_limit'):
        reopened.read_retention_basis(last.effect_id, max_bytes=16 * 1024**2)


def test_retention_basis_ceiling_precedes_external_mutation(tmp_path):
    limits = PersistentLimits(effects={'max_retention_basis_bytes': 512})
    with LocalProfile(tmp_path / 'profile', artifact_root=tmp_path / 'files', limits=limits) as profile:
        with profile.box.invoke('command.artifact.commit', inputs={
                'material': Material(b'exact', metadata={'large': 'x' * 2048}),
                'destination': 'quarantine'}) as result:
            assert result.outcome == 'failed' and not result.effects
            failure = next(item for item in result.diagnostics if item.code == 'effect.retention_basis_size_limit')
            assert failure.context['current'] == 0
            assert failure.context['required'] > failure.context['limit'] == 512
        assert not (tmp_path / 'files' / 'quarantine').exists()
        assert profile.providers['effect_state'].usage()['retention_basis_bytes'] == 0


@pytest.mark.parametrize('point', ['before_file', 'after_file'])
def test_exact_retention_retry_settles_original_claim_after_reopen(tmp_path, monkeypatch, point):
    state, files = tmp_path / 'profile', tmp_path / 'files'
    inputs = {'material': Material(b'exact content', metadata={'source': 'first'}), 'destination': 'objects'}
    with monkeypatch.context() as patch:
        if point == 'before_file':
            @contextmanager
            def interrupted_stage(self, directory):
                raise OSError('Interrupted after durable claim')
                yield
            patch.setattr(LocalFileStore, 'stage_content', interrupted_stage)
        else:
            save = FileEffectState.put

            def lost_ack(self, receipt):
                if receipt.retention_basis is not None and receipt.status == 'confirmed':
                    raise OSError('Interrupted before durable acknowledgement')
                return save(self, receipt)
            patch.setattr(FileEffectState, 'put', lost_ack)
        with LocalProfile(state, artifact_root=files) as profile:
            with profile.box.invoke('command.artifact.commit', inputs=inputs) as failed:
                assert failed.outcome == 'unknown', failed.diagnostics
                pending, = failed.effects.values()
            assert pending.status == 'unknown'
            assert (files / pending.intent.location).exists() == (point == 'after_file')
    with LocalProfile(state, artifact_root=files) as profile:
        request = {**inputs, 'material': Material(b'exact content', metadata={'source': 'second'})}
        with profile.box.invoke('command.artifact.commit', inputs=request) as result:
            assert result.outcome == 'succeeded', result.diagnostics
            settled = result.output('receipt')
            assert settled.status == 'confirmed' and settled.claim_id == pending.claim_id
            assert settled.retention_basis == pending.retention_basis
            assert settled.effect_id == pending.effect_id
            assert result.output('reference').metadata['source'] == 'second'
        effect_state = profile.providers['effect_state']
        assert effect_state.read_retention_basis(pending.effect_id)['metadata']['source'] == 'first'
        assert (files / settled.value.location).read_bytes() == b'exact content'
