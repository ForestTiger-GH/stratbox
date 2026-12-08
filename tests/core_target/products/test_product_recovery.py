"""Product publication prefixes survive cold checkpoints and suffix recovery."""
from pathlib import Path
import json

import pytest

from stratbox.core.storage.evidence.store import StateEvidenceStore
from stratbox.core.storage.schema import STORAGE_EPOCH
from stratbox.shared.data.product_lifecycle import ProductHistoryQuery


def test_checkpoint_and_suffix_restore_exact_replacement_and_withdrawal(tmp_path,product_fixture):
    with StateEvidenceStore.open(tmp_path/'live') as live:
        first=product_fixture.edition(live,'edition-a')
        first_intent=product_fixture.transition(live,first,'publish-a')
        first_receipt=live.products.commit_product_transition(first_intent)
        live.export_checkpoint(tmp_path/'saved')
        cutoff=live.evidence.knowledge_cut().sequence
        second=product_fixture.edition(live,'edition-b')
        live.products.commit_product_transition(product_fixture.transition(live,second,'replace-b','replace'))
        live.products.commit_product_transition(product_fixture.transition(live,first,'withdraw-a','withdraw'))
        withdrawal=live.products.commit_product_transition(product_fixture.transition(live,second,'withdraw-b','withdraw'))
        with StateEvidenceStore.open(tmp_path/'saved') as saved:
            assert saved.products.product_token(first.slot)==first_receipt.current
            assert saved.import_suffix(live,after=cutoff)==live.evidence.knowledge_cut().sequence
            assert saved.products.product_token(first.slot)==withdrawal.current
            assert saved.products.product_history(ProductHistoryQuery(first.slot))==live.products.product_history(ProductHistoryQuery(first.slot))
            assert saved.products.resolve_product_transition(first_intent)==first_receipt
            saved.validate_integrity()
        with StateEvidenceStore.open(tmp_path/'saved') as reopened:
            assert reopened.products.product_token(first.slot).current is None
            assert reopened.products.product_token(first.slot).generation==4
            assert reopened.products.resolve_product_transition(first_intent)==first_receipt
            reopened.validate_integrity()


def test_divergent_product_history_is_refused_even_when_both_ledgers_are_valid(tmp_path,product_fixture):
    with StateEvidenceStore.open(tmp_path/'left') as left:
        first=product_fixture.edition(left,'edition-a')
        second=product_fixture.edition(left,'edition-b')
        left.export_checkpoint(tmp_path/'right')
        with StateEvidenceStore.open(tmp_path/'right') as right:
            left.products.commit_product_transition(product_fixture.transition(left,first,'publish-left'))
            right.products.commit_product_transition(product_fixture.transition(right,second,'publish-right'))
            left.validate_integrity();right.validate_integrity()
            token=right.products.product_token(first.slot)
            with pytest.raises(ValueError,match='commit_conflict'):
                right.import_suffix(left,after=right.evidence.knowledge_cut().sequence)
            assert right.products.product_token(first.slot)==token
            right.validate_integrity()


def test_previous_storage_epoch_is_rejected_before_any_file_changes(tmp_path):
    directory=tmp_path/'journal'
    with StateEvidenceStore.open(directory):
        pass
    marker=directory/'schema.json'
    value=json.loads(marker.read_text())
    assert value['epoch']==STORAGE_EPOCH==4
    value['epoch']=3
    marker.write_text(json.dumps(value))
    before={path.relative_to(directory):path.read_bytes() for path in directory.rglob('*') if path.is_file()}
    with pytest.raises(ValueError,match='schema_incompatible'):
        StateEvidenceStore.open(directory)
    after={path.relative_to(directory):path.read_bytes() for path in directory.rglob('*') if path.is_file()}
    assert before==after
