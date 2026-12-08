"""Bounded historical reads, exact roots and semantic corruption refusal."""
from dataclasses import replace

import pytest

from stratbox.core.storage.evidence.store import StateEvidenceStore
from stratbox.shared.data.product_lifecycle import ProductEditionQuery,ProductHistoryQuery


def test_edition_and_history_pages_keep_their_cut_after_new_publication(product_fixture):
    with StateEvidenceStore.memory() as journal:
        first=product_fixture.edition(journal,'edition-a')
        second=product_fixture.edition(journal,'edition-b')
        first_receipt=journal.products.commit_product_transition(product_fixture.transition(journal,first,'publish-a'))
        cut=journal.evidence.knowledge_cut()
        query=ProductEditionQuery(first.slot,limit=1)
        page=journal.products.product_editions(query)
        assert page.cursor and page.records[0].accepted_use==first.reference
        third=product_fixture.edition(journal,'edition-c')
        journal.products.commit_product_transition(product_fixture.transition(journal,second,'replace-b','replace'))
        next_page=journal.products.product_editions(replace(query,cursor=page.cursor))
        assert next_page.knowledge_cut==page.knowledge_cut
        assert next_page.complete and tuple(row.accepted_use for row in next_page.records)==(second.reference,)
        assert journal.products.product_token(first.slot,cut=cut)==first_receipt.current
        history=journal.products.product_history(ProductHistoryQuery(first.slot,cut=cut))
        assert history.records==(first_receipt,)
        with pytest.raises(ValueError,match='cursor_invalid'):
            journal.products.product_editions(replace(query,definition_identity='different',cursor=page.cursor))
        with pytest.raises(ValueError,match='cursor_invalid'):
            journal.products.product_editions(replace(query,cursor=page.cursor+'x'))
        with pytest.raises(ValueError,match='page_limit'):
            journal.products.product_editions(ProductEditionQuery(max_bytes=32))
        assert journal.products.product_edition(third.reference)==third.value


def test_current_and_pending_dependencies_cannot_retire_with_a_batch(product_fixture):
    with StateEvidenceStore.memory() as journal:
        first=product_fixture.edition(journal,'edition-a')
        journal.products.commit_product_transition(product_fixture.transition(journal,first,'publish-a'))
        journal.journal.register_consumer('fixture')
        journal.journal.acknowledge('fixture',journal.journal.read_page())
        with pytest.raises(ValueError,match='retention_protected'):
            journal.retire_accepted((first.reference,first.value.assessment,first.value.candidate))
        assert not journal.products.product_edition_record(first.reference).retired


def test_retired_history_keeps_compact_proof_after_payload_collection(product_fixture):
    with StateEvidenceStore.memory() as journal:
        first=product_fixture.edition(journal,'edition-a')
        second=product_fixture.edition(journal,'edition-b')
        published=journal.products.commit_product_transition(product_fixture.transition(journal,first,'publish-a'))
        journal.products.commit_product_transition(product_fixture.transition(journal,second,'replace-b','replace'))
        journal.journal.register_consumer('fixture')
        journal.journal.acknowledge('fixture',journal.journal.read_page())
        journal.journal.prune(journal.evidence.knowledge_cut().sequence)
        assert journal.retire_accepted((first.reference,))==1
        assert journal.retire_group('edition-a')
        assert journal.collect_objects()['objects_deleted']>0
        record=journal.products.product_edition_record(first.reference)
        assert record.retired and record.manifest_identity==first.value.manifest_identity
        assert journal.products.product_history(ProductHistoryQuery(first.slot)).records[0]==published
        with pytest.raises(ValueError,match='edition_missing'):
            journal.products.product_edition(first.reference)
        journal.validate_integrity()


def test_historical_transition_detail_is_bounded_immutable_and_survives_edition_retirement(product_fixture):
    with StateEvidenceStore.memory() as journal:
        first=product_fixture.edition(journal,'edition-a')
        second=product_fixture.edition(journal,'edition-b')
        journal.products.commit_product_transition(product_fixture.transition(journal,first,'publish-a'))
        replacement=product_fixture.transition(journal,second,'replace-b','replace')
        journal.products.commit_product_transition(replacement)
        withdrawal=replace(product_fixture.transition(journal,first,'withdraw-a','withdraw'),
            reason='Historical edition withdrawn after a source correction.')
        receipt=journal.products.commit_product_transition(withdrawal)
        journal.journal.register_consumer('fixture')
        journal.journal.acknowledge('fixture',journal.journal.read_page())
        journal.journal.prune(journal.evidence.knowledge_cut().sequence)
        assert journal.retire_accepted((first.reference,))==1
        assert journal.retire_group('edition-a')
        journal.collect_objects()
        before=journal.usage()
        detail=journal.products.product_transition_detail('withdraw-a')
        assert detail['intent']==withdrawal and detail['receipt']==receipt
        assert detail['proof_ref'].kind=='product.transition'
        assert journal.products.product_transition_detail('replace-b')['intent'].predecessor==first.reference
        assert journal.products.product_token(first.slot).current==second.reference
        with pytest.raises(TypeError):
            detail['intent']=replacement
        with pytest.raises(ValueError,match='page_limit'):
            journal.products.product_transition_detail('withdraw-a',max_bytes=1)
        assert journal.products.product_transition_detail('not-observed') is None
        assert journal.usage()==before
        journal.validate_integrity()


@pytest.mark.parametrize('corruption',[
    'pointer','generation','manifest','header_root','transition_root','history_gap','usage',
])
def test_semantic_product_corruption_is_detected_independently_of_outer_hashes(corruption,product_fixture):
    with StateEvidenceStore.memory() as journal:
        first=product_fixture.edition(journal,'edition-a')
        second=product_fixture.edition(journal,'edition-b')
        journal.products.commit_product_transition(product_fixture.transition(journal,first,'publish-a'))
        journal.products.commit_product_transition(product_fixture.transition(journal,second,'replace-b','replace'))
        if corruption=='pointer':
            journal._backend._db.execute('UPDATE product_slots SET current_id=?',(first.reference.accepted_value_id,))
        elif corruption=='generation':
            journal._backend._db.execute('UPDATE product_slots SET generation=generation+1')
        elif corruption=='manifest':
            journal._backend._db.execute("UPDATE product_editions SET manifest_identity='forged' WHERE accepted_id='edition-a'")
        elif corruption=='header_root':
            journal._backend._db.execute("DELETE FROM roots WHERE owner_type='product.header' AND owner_id='edition-a'")
        elif corruption=='transition_root':
            journal._backend._db.execute("DELETE FROM roots WHERE owner_type='product.transition' AND owner_id='publish-a'")
        elif corruption=='history_gap':
            journal._backend._db.execute("DELETE FROM product_transitions WHERE transition_id='publish-a'")
        else:
            journal._backend._db.execute("UPDATE ledger_usage SET records=records+1 WHERE name='product_transitions'")
        with pytest.raises(ValueError,match='ledger_corrupt'):
            journal.validate_integrity()


def test_edition_index_failure_rolls_back_the_whole_accepted_occurrence(monkeypatch,product_fixture):
    with StateEvidenceStore.memory() as journal:
        existing=product_fixture.edition(journal,'edition-a')
        before=journal.usage()['accepted_uses']
        insert=journal._backend._insert_fact
        def fail(fact,raw):
            if fact.command_id=='command.product.seal':
                raise OSError('injected acceptance commit failure')
            insert(fact,raw)
        monkeypatch.setattr(journal._backend,'_insert_fact',fail)
        with pytest.raises(OSError):
            product_fixture.edition(journal,'edition-b',edition_value=existing.value)
        assert journal.usage()['accepted_uses']==before
        assert journal.usage()['product_editions']==1
        assert journal._backend._db.execute("SELECT 1 FROM roots WHERE owner_type='product.header' AND owner_id='edition-b'").fetchone() is None
        journal.validate_integrity()
