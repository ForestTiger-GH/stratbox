"""Catalog codec admission, exact native replay and pre-mutation refusal."""
from dataclasses import dataclass, replace
from hashlib import sha256

import pytest

from stratbox.actions.catalog.assembly import catalog_snapshot
from stratbox.core.storage.evidence.store import StateEvidenceStore
from stratbox.core.storage.evidence.value_codecs import PayloadCodecs
from stratbox.domains.cbr.calculations.sors.contracts import SorsRunConfig
from stratbox.sdk.bootstrap import payload_codecs
from stratbox.shared.data.codecs.identity import fingerprint


def _bytes(directory):
    return {str(path.relative_to(directory)):sha256(path.read_bytes()).hexdigest()
        for path in directory.rglob('*') if path.is_file()}


def test_native_codec_roundtrip_and_missing_or_changed_schema_refuse_before_write(tmp_path):
    codecs=payload_codecs(catalog_snapshot())
    value=SorsRunConfig('2026-01-01')
    with StateEvidenceStore.open(tmp_path/'journal',payload_codecs=codecs) as journal:
        reference=journal.acceptance.prepare_value(value,lease_id='native-payload')
        assert reference.kind=='value.manifest'
        assert fingerprint(journal.evidence.proof(reference,max_bytes=1024**2))==fingerprint(value)
        assert journal.recovery_metadata()['payload_codecs']==(codecs.by_id['cbr.sors_value'].descriptor,)
    with StateEvidenceStore.open(tmp_path/'journal',payload_codecs=codecs) as journal:
        assert fingerprint(journal.evidence.proof(reference,max_bytes=1024**2))==fingerprint(value)
        with pytest.raises(ValueError,match='object_limit'):
            journal.evidence.proof(reference,max_bytes=1)
    before=_bytes(tmp_path/'journal')
    with pytest.raises(ValueError,match='payload_codec_unavailable'):
        StateEvidenceStore.open(tmp_path/'journal')
    assert _bytes(tmp_path/'journal')==before
    changed=PayloadCodecs(replace(item,identity='0'*64) if item.codec_id=='cbr.sors_value' else item
        for item in codecs.definitions)
    with pytest.raises(ValueError,match='payload_codec_conflict'):
        StateEvidenceStore.open(tmp_path/'journal',payload_codecs=changed)
    assert _bytes(tmp_path/'journal')==before


def test_runtime_codec_vocabulary_freezes_before_work_and_unknown_types_stay_session_only(tmp_path):
    codecs=payload_codecs(catalog_snapshot())
    with StateEvidenceStore.open(tmp_path/'journal') as journal:
        journal.bind_payload_codecs(codecs)
        journal.bind_payload_codecs(codecs)
        with pytest.raises(ValueError,match='payload_codec_conflict'):
            journal.bind_payload_codecs(())
        @dataclass(frozen=True)
        class UnreviewedValue:
            value:int
        assert journal.acceptance.prepare_value(UnreviewedValue(7),lease_id='unreviewed') is None
        assert journal.recovery_metadata()['payload_codecs']==()


def test_codec_guard_changes_are_detected_without_reinterpreting_payloads(tmp_path):
    codecs=payload_codecs(catalog_snapshot())
    with StateEvidenceStore.open(tmp_path/'journal',payload_codecs=codecs) as journal:
        journal.acceptance.prepare_value(SorsRunConfig('2026-01-01'),lease_id='native-payload')
        (tmp_path/'journal'/'payload-codecs.json').unlink()
        with pytest.raises(ValueError,match='payload_codec_conflict'):
            journal.validate_integrity()


@pytest.mark.parametrize('dataset_wrapper', (False, True))
def test_native_scientific_view_keeps_exact_payload_across_owner_reopen(tmp_path, dataset_wrapper):
    import pandas as pd
    from stratbox.domains.cbr.products.corporate_lending.sors.results import SorsViewPack
    from stratbox.shared.data.datasets.models import DerivedDataset
    from stratbox.shared.data.products import View
    codecs=payload_codecs(catalog_snapshot())
    table=pd.DataFrame({'value':pd.Series([1,None],dtype='Int64'),
        'bound':[float('inf'),float('-inf')]})
    native=SorsViewPack((('scientific_bounds',table),))
    content=DerivedDataset('controlled-sors',(),native=native) if dataset_wrapper else native
    value=View(content,settings={'layout':'controlled-scientific-sheet'})
    with StateEvidenceStore.open(tmp_path/'journal',payload_codecs=codecs) as journal:
        reference=journal.acceptance.prepare_value(value,lease_id='native-view')
        assert reference is not None and reference.kind=='value.manifest'
        assert fingerprint(journal.evidence.proof(reference,max_bytes=1024**2))==fingerprint(value)
    with StateEvidenceStore.open(tmp_path/'journal',payload_codecs=codecs) as journal:
        restored=journal.evidence.proof(reference,max_bytes=1024**2)
        assert isinstance(restored,View)
        assert fingerprint(restored)==fingerprint(value)
        restored_native=restored.value.native if dataset_wrapper else restored.value
        pd.testing.assert_frame_equal(restored_native.tables[0][1],table)
        with pytest.raises(ValueError,match='object_limit'):
            journal.evidence.proof(reference,max_bytes=1)
