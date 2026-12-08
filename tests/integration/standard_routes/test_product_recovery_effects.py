"""Real managed editions retain the exact cross-owner recovery obligations."""
from datetime import datetime,timezone
from hashlib import sha256
import json
import sqlite3

import pytest

from stratbox.core.recovery.owner_validation import validate_products
from stratbox.core.recovery.verification import validate_recovery_package
from stratbox.core.recovery import RecoveryLimits,restore_recovery_package
from stratbox.core.recovery.io import _index_files
from stratbox.core.storage.checkpoints import json_bytes
from stratbox.core.storage.evidence.store import StateEvidenceStore
from stratbox.sdk.profile import LocalProfile
from product_lifecycle_helpers import build_product


def _publish(box,product):
    with box.invoke('operation.release.publish',inputs={
            'edition':box.evidence.bind(product.reference),
            'expected_token':box.products.current(product.scope.slot),
            'transition_id':'publication-fixture','reason':'Publish the exact controlled fixture.',
            'evaluated_at':datetime.now(timezone.utc)}) as result:
        assert result.outcome=='succeeded',result.diagnostics
        return result.output('publication')


def test_real_product_backup_verifies_canonical_and_effect_truth(tmp_path):
    with LocalProfile(tmp_path/'profile',artifact_root=tmp_path/'files') as profile:
        product=build_product(profile.box)
        publication=_publish(profile.box,product)
        assert publication.current.current==product.reference
        manifest=profile.export_recovery(tmp_path/'package')
        assert manifest['format']=='stratbox.recovery.v4'
        assert validate_recovery_package(tmp_path/'package')==manifest


def test_canonical_publication_cannot_invent_missing_effect_owner_evidence(tmp_path):
    with LocalProfile(tmp_path/'profile',artifact_root=tmp_path/'files') as profile:
        product=build_product(profile.box)
        _publish(profile.box,product)
        effects=profile.providers['effect_state']
        checkpoint = tmp_path / "checkpoint"
        profile._runtime.store.export_checkpoint(checkpoint)
        class MissingPublication:
            def get(self,identity):
                result=effects.get(identity)
                return None if result is not None and result.kind=='product.publication' else result
            def page(self,**query):
                return effects.page(**query)
        with StateEvidenceStore.checkpoint_view(checkpoint) as snapshot:
            products = snapshot.product_recovery_snapshot()
            validate_products(products, effects)
            with pytest.raises(ValueError, match='product_effect_conflict'):
                validate_products(products, MissingPublication())


@pytest.mark.parametrize('corruption', ('pointer', 'edition-index'))
def test_repacked_product_corruption_refuses_before_writable_restore(tmp_path, corruption):
    package=tmp_path/'package'
    with LocalProfile(tmp_path/'profile',artifact_root=tmp_path/'files') as profile:
        product=build_product(profile.box)
        _publish(profile.box,product)
        profile.export_recovery(package)
    with sqlite3.connect(package/'journal'/'ledger.sqlite') as database:
        if corruption=='pointer':
            database.execute('UPDATE product_slots SET current_id=NULL')
        else:
            database.execute("UPDATE product_editions SET manifest_identity='forged-edition-manifest'")
    manifest=json.loads((package/'manifest.json').read_bytes())
    (package/'files.jsonl').unlink()
    count,size,identity=_index_files(package,RecoveryLimits())
    manifest.update(files=count,bytes=size,index_sha256=identity.sha256,index_bytes=identity.size)
    manifest.pop('package_id')
    manifest['package_id']=sha256(json_bytes(manifest)).hexdigest()
    (package/'manifest.json').write_bytes(json_bytes(manifest))
    before={str(path.relative_to(package)):sha256(path.read_bytes()).hexdigest()
        for path in package.rglob('*') if path.is_file()}
    with pytest.raises(ValueError,match='ledger_corrupt'):
        restore_recovery_package(package,tmp_path/'restored')
    assert not (tmp_path/'restored').exists()
    assert not (tmp_path/'profile'/'journal'/'writer-closed.json').exists()
    assert {str(path.relative_to(package)):sha256(path.read_bytes()).hexdigest()
        for path in package.rglob('*') if path.is_file()}==before


def test_product_restore_cannot_acquire_a_second_live_profile_writer(tmp_path):
    with LocalProfile(tmp_path/'profile',artifact_root=tmp_path/'files') as profile:
        product=build_product(profile.box)
        publication=_publish(profile.box,product)
        profile.export_recovery(tmp_path/'package')
        with pytest.raises(OSError):
            restore_recovery_package(tmp_path/'package',tmp_path/'restored')
        assert not (tmp_path/'restored').exists()
        assert not (tmp_path/'profile'/'journal'/'writer-closed.json').exists()
        assert profile.box.products.current(product.scope.slot)==publication.current
