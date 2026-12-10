"""One physical effect keeps independent logical source and issue occurrences."""
import pytest

from stratbox.core.materials.references import same_physical_reference
from stratbox.core.effects.state import FileEffectState
from stratbox.core.storage.filestore import LocalFileStore
from stratbox.sdk import StrategyBox
from stratbox.shared.data.assessment import Assessment
from stratbox.shared.data.materials.carriers import Material
from stratbox.shared.data.products import EncodedProduct
from stratbox.shared.data.source_context import SourceCoordinate, SourceUse


def test_equal_retained_bytes_preserve_each_logical_context_and_original_receipt(tmp_path):
    references, receipts, accepted_uses = [], [], []
    state = FileEffectState(tmp_path / 'effects')
    with StrategyBox(providers={'filestore': LocalFileStore(tmp_path), 'effect_state': state}) as box:
        for source, issue, asset in (('source.first', '2026-04-01', 'first'),
                                    ('source.second', '2026-06-01', 'second')):
            use = SourceUse(SourceCoordinate(source, issue_id=issue, asset_id=asset),
                'supplied_original', 'asserted')
            material = Material(b'identical physical bytes', source_id=source,
                metadata={'issue_id': issue, 'asset_id': asset, 'filename': asset + '.bin'},
                lineage=(source + '.basis',), source_uses=(use,))
            with box.invoke('command.artifact.commit', inputs={
                    'material': material, 'destination': 'objects'}) as retained:
                assert retained.outcome == 'succeeded', retained.diagnostics
                references.append(retained.output('reference'))
                receipts.append(retained.output('receipt'))
                accepted_uses.append(retained.accepted_use('reference'))
            current = references[-1]
            assert current.source_id == source
            assert current.metadata['issue_id'] == issue and current.metadata['asset_id'] == asset
            assert current.source_uses == (use,)
            assert source + '.basis' in current.lineage
            with box.invoke('command.material.read', inputs={'location': current}) as read:
                assert read.outcome == 'succeeded', read.diagnostics
                assert read.output('material').identity == material.identity
        first, second = references
        assert first != second and accepted_uses[0] != accepted_uses[1]
        assert same_physical_reference(first, second)
        assert first.accepted_value_id == second.accepted_value_id
        assert first.effect_id == second.effect_id and first.location == second.location
        assert receipts[0] == receipts[1] == box.session.lookup_effect(first.effect_id)
        assert not receipts[1].value.metadata and not receipts[1].value.lineage
        initial = state.read_retention_basis(first.effect_id)
        assert initial['metadata']['issue_id'] == '2026-04-01'
        assert initial['metadata']['source_id'] == 'source.first'
        assert initial['source_uses'] == first.source_uses


@pytest.mark.parametrize('first_status,second_status', [
    ('complete', 'partial'), ('partial', 'complete'), (None, 'complete')])
def test_physical_receipt_reuse_cannot_promote_either_logical_assessment(tmp_path, first_status, second_status):
    receipts, references = [], []
    state = FileEffectState(tmp_path / 'effects')
    with StrategyBox(providers={'filestore': LocalFileStore(tmp_path), 'effect_state': state}) as box:
        for issue, status in (('2026-04-01', first_status), ('2026-06-01', second_status)):
            if status is None:
                product = Material(b'identical representation', metadata={'issue_id': issue})
            else:
                assessment = Assessment(status, findings=() if status == 'complete' else ('Unresolved source member.',))
                product = EncodedProduct(b'identical representation', 'application/octet-stream',
                    descriptor={'issue_id': issue}, assessment=assessment)
            with box.invoke('command.artifact.commit', inputs={
                    'material': product, 'destination': 'objects'}) as retained:
                assert retained.outcome == 'succeeded', retained.diagnostics
                references.append(retained.output('reference'))
                receipts.append(retained.output('receipt'))
        assert receipts[0] == receipts[1]
        assert same_physical_reference(*references)
        assert references[1].metadata['issue_id'] == '2026-06-01'
        assert receipts[1].value.assessment is None
        assert receipts[1].retention_basis.assessment_status == first_status
        initial = state.read_retention_basis(receipts[1].effect_id)
        if first_status is None:
            assert references[1].assessment is None and initial['assessment'] is None
        else:
            assert references[1].assessment.status == 'partial'
            assert initial['assessment'].status == first_status
