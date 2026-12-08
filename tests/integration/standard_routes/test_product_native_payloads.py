"""Domain Actions retain exact native scientific values for cold readers."""
import json
import os
from pathlib import Path
import subprocess
import sys

import pytest

from stratbox.core.recovery.verification import validate_recovery_package
from stratbox.core.recovery.restore import restore_recovery_package
from stratbox.sdk.profile import LocalProfile
from stratbox.shared.data.codecs.canonical import canonical_tree
from stratbox.shared.data.codecs.identity import fingerprint
from product_domain_fixtures import FixtureHTTP,domain_content,sors_content


@pytest.mark.parametrize('kind',('sors','industries'))
def test_native_accepted_content_reopens_in_fresh_process_and_verified_package(tmp_path,kind):
    with LocalProfile(tmp_path/'profile',artifact_root=tmp_path/'files',
            providers={'http':FixtureHTTP()}) as profile:
        if kind=='sors':
            initial=profile.export_recovery(tmp_path/'before-native')
            assert not initial['owners']['journal']['payload_codecs']
        result=(sors_content(profile.box) if kind=='sors'
            else domain_content(profile.box,'cbr.industries.workbook')['content'])
        try:
            reference=result.accepted_use('dataset')
            expected=result.output('dataset')
            restored=profile.box.evidence.value(reference,max_bytes=64*1024**2)
            assert fingerprint(restored)==fingerprint(expected)==reference.value_identity
            native_type=type(restored.native).__name__
        finally:
            result.close()
        manifest=profile.export_recovery(tmp_path/'package')
        assert manifest['owners']['journal']['payload_codecs']
        assert validate_recovery_package(tmp_path/'package',payload_codecs=profile.box.session.store.payload_codecs)==manifest
        with pytest.raises(ValueError,match='payload_codec_unavailable'):
            validate_recovery_package(tmp_path/'package')
        codecs=profile.box.session.store.payload_codecs
        providers={name:profile.providers[name] for name in ('filestore','datasets')}
        expected_tail=profile.journal.checkpoint().tail
    source=Path(__file__).resolve().parents[3]/'src'
    script='''
import json,sys
from stratbox.actions.catalog.assembly import catalog_snapshot
from stratbox.sdk.bootstrap import payload_codecs
from stratbox.core.storage.evidence.store import StateEvidenceStore
from stratbox.shared.data.codecs.portable import restore_tree
from stratbox.shared.data.codecs.identity import fingerprint
reference=restore_tree(json.loads(sys.stdin.read()))
with StateEvidenceStore.checkpoint_view(sys.argv[1],payload_codecs=payload_codecs(catalog_snapshot())) as journal:
    value=journal.evidence.value(reference,max_bytes=64*1024**2)
    assert fingerprint(value)==reference.value_identity
    journal.validate_integrity()
    print(type(value.native).__name__)
'''
    child=subprocess.run([sys.executable,'-c',script,str(tmp_path/'profile'/'journal')],
        input=json.dumps(canonical_tree(reference)),text=True,capture_output=True,
        env={**os.environ,'PYTHONPATH':str(source)},timeout=120)
    assert child.returncode==0,child.stderr
    assert child.stdout.strip()==native_type
    if kind=='sors':
        # A decoder first needed after the backup is also a pre-mutation
        # recovery requirement of the surviving canonical suffix.
        with pytest.raises(ValueError,match='payload_codec_unavailable'):
            restore_recovery_package(tmp_path/'before-native',tmp_path/'restored',providers=providers)
        assert not (tmp_path/'restored').exists()
        assert not (tmp_path/'profile'/'journal'/'writer-closed.json').exists()
        restored=restore_recovery_package(tmp_path/'before-native',tmp_path/'restored',
            providers=providers,payload_codecs=codecs)
        try:
            assert restored['store'].journal.checkpoint().tail==expected_tail
            assert fingerprint(restored['store'].evidence.value(reference,max_bytes=64*1024**2))==reference.value_identity
            restored['store'].validate_integrity()
        finally:
            restored['providers']['source_state'].close()
            restored['store'].close()
