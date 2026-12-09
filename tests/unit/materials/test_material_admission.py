from dataclasses import replace
from contextlib import contextmanager
import json

import pytest
from stratbox.sdk import StrategyBox
from stratbox.core.storage.filestore import LocalFileStore
from stratbox.shared.data.materials.carriers import Material, ImmutableMaterialRef
from stratbox.shared.data.materials.attribution import SourceClaim
from stratbox.shared.data.products import EncodedProduct
from stratbox.shared.identity import ByteIdentity


def test_raw_material_requires_an_explicit_publisher_claim():
    with StrategyBox() as box:
        result = box.invoke('command.material.identify',inputs={'material':Material(b'exact')})
    assert result.outcome == 'failed'
    assert any('claim_required' in code for code in result.diagnostic_codes)


def test_conflicting_publisher_claim_is_rejected_before_handoff():
    with StrategyBox() as box:
        result = box.invoke('command.material.identify',inputs={'material':Material(b'exact',source_id='publisher.a'),
            'claim':SourceClaim('publisher.b')})
    assert result.outcome == 'failed' and 'material' not in result.outputs


def test_asserted_claim_is_preserved_without_promotion_to_remote_authentication():
    with StrategyBox() as box:
        result = box.invoke('command.material.identify',inputs={'material':Material(b'exact'),
            'claim':SourceClaim('publisher.a','2026-11','main','asserted')})
        assert result.outcome == 'succeeded',result.diagnostics
        identified = result.output('material')
        assert identified.claim.attribution == 'asserted'
        assert 'source.asserted' in identified.assessment.qualifications
        assert identified.material.identity == ByteIdentity.of(b'exact')


def test_encoded_data_cannot_select_an_arbitrary_python_import():
    value = {'type':'subprocess:Popen','fields':{'args':{'tuple':['false']}}}
    with StrategyBox() as box:
        result = box.invoke('command.value.decode',inputs={'representation':json.dumps(value).encode()})
    assert result.outcome == 'failed' and 'value' not in result.outputs


def test_lost_write_ack_stays_unknown_and_has_no_accepted_reference(tmp_path):
    class LostAck(LocalFileStore):
        @contextmanager
        def stage_content(self, directory):
            with super().stage_content(directory) as stage:
                class Lost:
                    stream = stage.stream
                    def location(self, identity):
                        return stage.location(identity)
                    def commit(self, identity, **kwargs):
                        stage.commit(identity, **kwargs)
                        raise ConnectionError('synthetic lost acknowledgement')
                yield Lost()
    store = LostAck(tmp_path)
    with StrategyBox(providers={'filestore':store}) as box:
        result = box.invoke('command.artifact.commit',inputs={'material':Material(b'exact'),'destination':'objects'})
        assert result.outcome == 'unknown',result.diagnostics
        assert 'reference' not in result.outputs
        assert any(effect.status == 'unknown' for effect in result.effects.values())
    assert store.read_bytes('objects/'+ByteIdentity.of(b'exact').sha256) == b'exact'


@pytest.mark.parametrize('legacy', (False, True))
def test_product_binding_requires_exact_accepted_retention_and_rechecks_current_bytes(tmp_path, legacy):
    from stratbox.shared.data.expectations import MemberKey
    from stratbox.shared.data.product_lifecycle import RepresentationProfile
    store = LocalFileStore(tmp_path)

    class OpenOnlyStore:
        immutable_content = True

        def open(self, location, mode):
            assert mode == 'rb'
            return store.open_read(location)

        def storage_scope(self, location):
            return store.storage_scope(location)

        def stage_content(self, directory):
            return store.stage_content(directory)

    adapter = OpenOnlyStore() if legacy else store
    key = MemberKey('product_content', 'fixture', (('role', 'originals'),))
    profile = RepresentationProfile('fixture.originals', 'bin', 'application/octet-stream',
        'command.artifact.commit', intended_use='originals')
    with StrategyBox(providers={'filestore': adapter}) as box:
        fabricated = ImmutableMaterialRef('objects/not-written',ByteIdentity.of(b'x'))
        rejected = box.invoke('command.product.bind',inputs={
            'content': fabricated, 'representation': fabricated, 'reference': fabricated,
            'key': key, 'profile': profile})
        assert rejected.outcome == 'failed'
        with box.invoke('command.artifact.commit',inputs={
                'material': Material(b'exact'), 'destination':'objects'}) as retained:
            assert retained.outcome == 'succeeded', retained.diagnostics
            reference = retained.output('reference')
            assert reference.provider_id == ('filestore' if legacy else store.provider_id)
            exact = box.evidence.bind(retained.accepted_use('reference'))
        inputs = {'content': exact, 'representation': exact, 'reference': reference,
                  'key': key, 'profile': profile}
        bound = box.invoke('command.product.bind',inputs=inputs)
        assert bound.outcome == 'succeeded',bound.diagnostics
        store.checked_file_path(reference.location).write_bytes(b'changed')
        tampered = box.invoke('command.product.bind',inputs=inputs)
        assert tampered.outcome == 'failed'
