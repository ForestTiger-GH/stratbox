"""Exact edition acceptance and canonical publication transition guarantees."""
from concurrent.futures import ThreadPoolExecutor
from dataclasses import replace

import pytest

from stratbox.core.storage.evidence.store import StateEvidenceStore
from stratbox.core.storage.filestore import MutationRejected
from stratbox.shared.data.product_lifecycle import ProductEditionQuery,ProductHistoryQuery


@pytest.mark.parametrize('durable',[False,True])
def test_accepted_edition_is_immutable_and_does_not_publish(tmp_path,durable,product_fixture):
    with (StateEvidenceStore.open(tmp_path/'journal') if durable else StateEvidenceStore.memory()) as journal:
        first=product_fixture.edition(journal,'edition-a')
        second=product_fixture.edition(journal,'edition-b',edition_value=first.value)
        assert first.reference.value_identity==second.reference.value_identity
        assert first.reference!=second.reference
        assert journal.products.product_token(first.slot).current is None
        assert journal.products.product_edition(first.reference)==first.value
        assert tuple(record.accepted_use for record in journal.products.product_editions(ProductEditionQuery()).records)==(
            first.reference,second.reference)
        assert journal.usage()['product_editions']==2
        journal.validate_integrity()


def test_publication_idempotency_precedes_cas_and_payload_conflict(product_fixture):
    with StateEvidenceStore.memory() as journal:
        first=product_fixture.edition(journal,'edition-a')
        intent=product_fixture.transition(journal,first,'publish-a')
        receipt=journal.products.commit_product_transition(intent)
        tail=journal.evidence.knowledge_cut().sequence
        assert journal.products.commit_product_transition(intent)==receipt
        assert journal.products.resolve_product_transition(intent)==receipt
        assert journal.evidence.knowledge_cut().sequence==tail
        assert journal.products.product_token(first.slot)==receipt.current
        with pytest.raises(MutationRejected,match='transition_conflict'):
            journal.products.commit_product_transition(replace(intent,reason='different payload'))
        assert journal.usage()['product_transitions']==1
        journal.validate_integrity()


def test_two_same_token_writers_produce_one_publication(product_fixture):
    with StateEvidenceStore.memory() as journal:
        first=product_fixture.edition(journal,'edition-a')
        second=product_fixture.edition(journal,'edition-b')
        token=journal.products.product_token(first.slot)
        intents=(product_fixture.transition(journal,first,'publish-a',expected=token),
                 product_fixture.transition(journal,second,'publish-b',expected=token))
        def publish(intent):
            try:
                return journal.products.commit_product_transition(intent)
            except MutationRejected as error:
                return error
        with ThreadPoolExecutor(max_workers=2) as pool:
            outcomes=tuple(pool.map(publish,intents))
        assert sum(isinstance(value,MutationRejected) for value in outcomes)==1
        assert journal.products.product_token(first.slot).generation==1
        assert len(journal.products.product_history(ProductHistoryQuery(first.slot)).records)==1
        journal.validate_integrity()


@pytest.mark.parametrize('operations', [('replace', 'replace'), ('replace', 'withdraw'), ('withdraw', 'withdraw')])
def test_competing_replacement_and_withdrawal_share_one_generation(operations, product_fixture):
    with StateEvidenceStore.memory() as journal:
        first = product_fixture.edition(journal, 'edition-a')
        alternatives = (product_fixture.edition(journal, 'edition-b'),
            product_fixture.edition(journal, 'edition-c'))
        published = journal.products.commit_product_transition(product_fixture.transition(journal, first, 'publish-a'))
        intents = tuple(product_fixture.transition(journal,
            first if operation == 'withdraw' else alternatives[index], 'race-' + str(index), operation,
            expected=published.current) for index, operation in enumerate(operations))
        def apply(intent):
            try:
                return journal.products.commit_product_transition(intent)
            except MutationRejected as error:
                return error
        with ThreadPoolExecutor(max_workers=2) as pool:
            outcomes = tuple(pool.map(apply, intents))
        assert sum(isinstance(value, MutationRejected) for value in outcomes) == 1
        assert journal.products.product_token(first.slot).generation == 2
        assert journal.usage()['product_transitions'] == 2
        journal.validate_integrity()


def test_empty_slot_aba_and_cross_slot_edition_are_refused_before_mutation(product_fixture):
    with StateEvidenceStore.memory() as journal:
        first = product_fixture.edition(journal, 'edition-a')
        second = product_fixture.edition(journal, 'edition-b')
        foreign = product_fixture.edition(journal, 'edition-foreign', product_id='adhoc:another-slot')
        empty = journal.products.product_token(first.slot)
        journal.products.commit_product_transition(product_fixture.transition(journal, first, 'publish-a'))
        tombstone = journal.products.commit_product_transition(product_fixture.transition(journal, first, 'withdraw-a', 'withdraw'))
        assert tombstone.current.current is None and empty.current is None
        before = journal.evidence.knowledge_cut().sequence
        with pytest.raises(MutationRejected, match='publication_conflict'):
            journal.products.commit_product_transition(product_fixture.transition(journal, second, 'aba', expected=empty))
        cross_slot = replace(product_fixture.transition(journal, second, 'cross-slot'), edition=foreign.reference)
        with pytest.raises(MutationRejected, match='edition_invalid'):
            journal.products.commit_product_transition(cross_slot)
        assert journal.evidence.knowledge_cut().sequence == before
        assert journal.products.product_token(first.slot) == tombstone.current
        assert journal.products.product_token(foreign.slot).generation == 0
        journal.validate_integrity()


def test_replace_historical_withdrawal_and_tombstone_have_monotonic_generations(product_fixture):
    with StateEvidenceStore.memory() as journal:
        first=product_fixture.edition(journal,'edition-a')
        second=product_fixture.edition(journal,'edition-b')
        third=product_fixture.edition(journal,'edition-c')
        published=journal.products.commit_product_transition(product_fixture.transition(journal,first,'publish-a'))
        replaced=journal.products.commit_product_transition(product_fixture.transition(journal,second,'replace-b','replace'))
        historical=journal.products.commit_product_transition(product_fixture.transition(journal,first,'withdraw-a','withdraw'))
        assert historical.current.current==second.reference and historical.current.generation==3
        with pytest.raises(MutationRejected,match='publication_conflict'):
            journal.products.commit_product_transition(product_fixture.transition(journal,third,'stale-replace','replace',
                expected=replaced.current))
        withdrawn=journal.products.commit_product_transition(product_fixture.transition(journal,second,'withdraw-b','withdraw'))
        assert withdrawn.current.current is None and withdrawn.current.generation==4
        with pytest.raises(MutationRejected,match='transition_invalid'):
            journal.products.commit_product_transition(product_fixture.transition(journal,first,'resurrect-a'))
        corrected=journal.products.commit_product_transition(product_fixture.transition(journal,third,'correct-c',
            predecessor=second.reference))
        assert corrected.current.generation==5 and corrected.current.current==third.reference
        assert journal.products.resolve_product_transition(product_fixture.transition(journal,first,'publish-a',
            expected=published.previous))==published
        journal.validate_integrity()


def test_transaction_failure_leaves_no_pointer_history_root_or_usage_prefix(monkeypatch,product_fixture):
    with StateEvidenceStore.memory() as journal:
        edition=product_fixture.edition(journal,'edition')
        before=journal.evidence.knowledge_cut().sequence
        intent=product_fixture.transition(journal,edition,'publish')
        def fail(*args):
            raise OSError('injected before commit')
        monkeypatch.setattr(journal._backend,'_insert_fact',fail)
        with pytest.raises(OSError):
            journal.products.commit_product_transition(intent)
        assert journal.products.product_token(edition.slot)==intent.expected
        assert journal.products.resolve_product_transition(intent) is None
        assert journal.evidence.knowledge_cut().sequence==before
        assert journal.usage()['product_transitions']==journal.usage()['product_slots']==0
        assert journal._backend._db.execute("SELECT 1 FROM roots WHERE owner_type LIKE 'product.current%'").fetchone() is None
        journal.validate_integrity()


def test_lost_acknowledgement_resolves_committed_truth_without_republishing(monkeypatch,product_fixture):
    with StateEvidenceStore.memory() as journal:
        edition=product_fixture.edition(journal,'edition')
        intent=product_fixture.transition(journal,edition,'publish')
        apply=journal._backend._commit_product_transition
        def lose_ack(*args,**kwargs):
            apply(*args,**kwargs)
            raise OSError('lost acknowledgement after commit')
        monkeypatch.setattr(journal._backend,'_commit_product_transition',lose_ack)
        with pytest.raises(OSError):
            journal.products.commit_product_transition(intent)
        receipt=journal.products.resolve_product_transition(intent)
        assert receipt.confirmation=='confirmed' and receipt.current.generation==1
        assert journal.usage()['product_transitions']==1
        journal.validate_integrity()


def test_transition_capacity_refusal_preserves_slot_and_service_truth(product_fixture):
    with StateEvidenceStore.memory(max_product_transitions=1) as journal:
        edition=product_fixture.edition(journal,'edition')
        published=journal.products.commit_product_transition(product_fixture.transition(journal,edition,'publish'))
        with pytest.raises(MutationRejected,match='capacity_exhausted'):
            journal.products.commit_product_transition(product_fixture.transition(journal,edition,'withdraw','withdraw'))
        assert journal.products.product_token(edition.slot)==published.current
        assert journal.usage()['product_transitions']==1
        journal.validate_integrity()


def test_generic_append_cannot_forge_product_authority():
    with StateEvidenceStore.memory() as journal:
        for kind in ('product.published','product.replaced','product.withdrawn',
                     'product.delivery_requested','product.delivery_recorded'):
            with pytest.raises(ValueError,match='reserved_event'):
                journal.journal.append(kind=kind,run_id='forged')
        assert journal.evidence.knowledge_cut().sequence==0
