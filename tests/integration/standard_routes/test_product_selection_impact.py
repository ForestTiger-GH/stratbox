"""Independent product selection changes reach an edition without a new data edge."""
from dataclasses import replace
from datetime import datetime, timezone

from stratbox.core.storage.filestore import LocalFileStore
from stratbox.sdk import StrategyBox
from stratbox.shared.data.expectations import MemberKey
from stratbox.shared.data.lifecycle import ChangeObservation, ImpactRequest
from stratbox.shared.data.processing.basis import BasisKey, BasisManifest, BasisUse
from stratbox.shared.data.product_lifecycle import ProductImpactRequest
from stratbox.shared.data.qualifications import QualificationClaim, QualificationSubject, RuleRef, ScopeRef
from stratbox.shared.data.state_evidence import AcceptedUseRef
from product_lifecycle_helpers import build_product


def test_new_independently_expected_member_impacts_exact_product_selection_without_data_edge(tmp_path):
    with StrategyBox(providers={'filestore': LocalFileStore(tmp_path)}) as box:
        product = build_product(box)
        other = build_product(box, product_id='adhoc:another.selection')
        journal = box.session.store
        key = BasisKey('selection', product.scope.slot.identity)
        scope = ScopeRef('product', product.scope.slot.identity)
        old = product.requirements.expectation
        additional = MemberKey('product_content', old.scope, (('role', 'new-table'),))
        new = replace(old, required=(*old.required, additional))
        assert old.identity != new.identity
        basis = BasisManifest((BasisUse('selection', key, new.identity, 'product_composition', scope),))
        proof = journal._backend.objects.put('proof.controlled_expected_members', {
            'previous': old, 'reviewed': new, 'meaning': 'controlled independent selection obligation'})
        identifier = 'controlled-new-product-member'
        authority = 'controlled-product-selection-v1'
        claim = QualificationClaim('expected_coverage',
            QualificationSubject(new.identity, pending_member='expectation'), scope,
            RuleRef('controlled.selection', '1'), basis.identity, 'pass', proof)
        # The canonical writer supplies a narrowly scoped controlled listing
        # claim. Product formation above still uses real ordinary Actions;
        # this fixture makes no claim about an external publisher's inventory.
        journal.acceptance.commit_acceptance(commit_id=identifier, run_id='selection-review', records=({
            'accepted_value_id': identifier, 'value_identity': new.identity,
            'output_name': 'expectation', 'producer_action_id': 'command.fixture.review_selection',
            'producer_authority': 'validation', 'basis_manifest': basis,
            'basis_complete': True, 'basis_cut': journal.evidence.knowledge_cut(),
            'qualification_claims': (claim,), 'change_receipts': ((key, scope, authority),),
        },))
        evidence = AcceptedUseRef(journal.journal.stream_id, identifier, new.identity)
        observed = journal.lifecycle.observe_change(ChangeObservation('new-product-member',
            'source_membership_changed', key, scope, None, new.identity, evidence,
            datetime.now(timezone.utc), authority))
        cut = journal.evidence.knowledge_cut()
        impact = box.products.impact(ProductImpactRequest(ImpactRequest(
            observed.change.change_id, cut, max_bytes=8 * 1024**2)))
        assert impact.complete and {item.accepted_use for item in impact.editions} == {product.reference}
        affected = {item.accepted_use for item in impact.impact.affected}
        assert evidence not in affected and product.content not in affected
        assert other.reference not in affected
        assert not journal.evidence.dependencies(evidence).edges
        assert box.products.value(product.reference) == product.edition
        assert journal.evidence.knowledge_cut() == cut
        journal.validate_integrity()
