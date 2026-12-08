"""A qualified scientific successor drives explicit product correction work."""
from dataclasses import replace
from datetime import datetime, timezone

import pytest

from stratbox.core.storage.evidence.store import StateEvidenceStore
from stratbox.core.storage.filestore import LocalFileStore
from stratbox.sdk import StrategyBox
from stratbox.shared.data.expectations import MemberKey
from stratbox.shared.data.lifecycle import ImpactRequest
from stratbox.shared.data.product_lifecycle import (
    ProductContract, ProductCorrectionRequest, ProductImpactRequest, ProductMemberRule,
    ProductPublicationIntent, ProductPublicationPolicy, ProductScope, ProductUseRequest,
    RepresentationProfile,
)
from stratbox.shared.errors import StratboxValueError
from tests.integration.standard_routes.test_result_supersession import _snapshot, _produce, _commit, SOURCE, SCOPE


def test_actual_scientific_successor_impacts_and_replaces_exact_edition_without_resending(tmp_path):
    with StateEvidenceStore.open(tmp_path/'journal') as journal, StrategyBox(store=journal,
            providers={'filestore': LocalFileStore(tmp_path/'files')}) as box:
        snapshot = _snapshot(box)
        identifier = 'adhoc:scientific.correction'
        profile = RepresentationProfile('correction.csv', 'csv', 'text/csv',
            'stratbox.core.commands.products:product_render')
        rule = ProductMemberRule(MemberKey('product_content', identifier, (('role', 'changes'),)),
            'changes', ('data.derived_dataset',), target_ids=(SOURCE,),
            required_qualification_kinds=('scientific_derivation', 'calculation_applicability'),
            representation_profile_id=profile.profile_id)
        contract = ProductContract(identifier, '1', 'fixed_scope', (rule,), (profile,),
            ProductPublicationPolicy(required_profiles=(profile.profile_id,)), required_roles=('changes',))
        scope = ProductScope(identifier, 'fixed_scope', (), '2026-02', SCOPE)
        requirements = contract.requirements(scope, snapshot.identity)

        def form(reference):
            with box.invoke('operation.product.member', snapshot=snapshot, inputs={
                    'dataset': box.evidence.bind(reference), 'profile': profile,
                    'key': requirements.member_rules[0].key, 'destination': 'retained'}) as member:
                assert member.outcome == 'succeeded', member.diagnostics
                binding = member.output('member')
            with box.invoke('operation.product.build', snapshot=snapshot, inputs={
                    'requirements': requirements, 'members': (binding,)}) as built:
                assert built.outcome == 'succeeded', built.diagnostics
                return built.accepted_use('edition'), built.output('edition')

        original_result, original_content = _produce(box, snapshot, 100, derived=True)
        original, original_edition = form(original_content)
        intent = ProductPublicationIntent('scientific-original', 'publish', scope.slot,
            box.products.current(scope.slot), original, 'Publish controlled qualified calculation.',
            datetime.now(timezone.utc))
        with box.invoke('command.release.publish', snapshot=snapshot, inputs={'intent': intent}) as published:
            assert published.outcome == 'succeeded', published.diagnostics
        initial_token = box.products.current(scope.slot)
        old_cut = box.evidence.knowledge_cut()
        before = ProductUseRequest(original, SCOPE, old_cut, datetime.now(timezone.utc), max_bytes=32*1024**2)
        assert box.products.currentness(before).usable

        corrected_result, corrected_content = _produce(box, snapshot, 150, derived=True)
        assert corrected_result.output('dataset').rows != original_result.output('dataset').rows
        change, _ = _commit(box, original_content, corrected_content)
        cut = box.evidence.knowledge_cut()
        impact = box.products.impact(ProductImpactRequest(ImpactRequest(change.change_id, cut,
            max_bytes=32*1024**2)))
        assert impact.complete and {record.accepted_use for record in impact.editions} == {original}
        assert corrected_content not in {record.accepted_use for record in impact.impact.affected}
        # Each ordinary graph bound remains a real limitation of the product
        # view; its successful prefix cannot become a complete affected set.
        request = ImpactRequest(change.change_id, cut, max_bytes=32*1024**2)
        for limits in ({'max_nodes': 1}, {'max_edges': 1}, {'max_depth': 1}):
            limited = box.products.impact(ProductImpactRequest(replace(request, **limits)))
            assert not limited.complete and not limited.impact.complete, limited
            assert limited.impact.scanned <= limits.get('max_edges', request.max_edges)
            assert len(limited.impact.affected) <= limits.get('max_nodes', request.max_nodes)
        page_request = replace(request, max_nodes=2)
        seen, found_editions = [], []
        for _ in range(50):
            page = box.products.impact(ProductImpactRequest(page_request))
            seen.extend(item.accepted_use for item in page.impact.affected)
            found_editions.extend(item.accepted_use for item in page.editions)
            if page.complete:
                break
            assert page.cursor is not None, page
            page_request = replace(page_request, cursor=page.cursor)
        assert page.complete and len(seen) == len(set(seen))
        assert found_editions == [original]
        with pytest.raises(StratboxValueError, match='evidence.(object|page)_limit'):
            box.products.impact(ProductImpactRequest(replace(request, max_bytes=128)))
        with pytest.raises(StratboxValueError, match='evidence.cursor_invalid'):
            box.products.impact(ProductImpactRequest(replace(request, cursor='tampered-frontier')))
        with pytest.raises(StratboxValueError, match='evidence.cursor_invalid'):
            box.products.impact(ProductImpactRequest(replace(request,
                knowledge_cut=replace(cut, sequence=cut.sequence+100))))
        assert box.evidence.knowledge_cut() == cut
        latest = box.products.currentness(replace(before, knowledge_cut=cut, evaluated_at=datetime.now(timezone.utc)))
        assert latest.currentness.status == 'stale' and not latest.usable, latest
        historical = box.products.currentness(replace(before, knowledge_cut=cut, policy='pinned', purpose='historical',
            evaluated_at=datetime.now(timezone.utc)))
        assert historical.complete and historical.usable and historical.currentness.status == 'historical', historical
        as_of = box.products.currentness(replace(before, policy='as_of', purpose='historical'))
        assert as_of.complete and as_of.usable

        correction = box.products.plan_correction(ProductCorrectionRequest((original,),
            'Use the exact qualified successor calculation.', corrected_content, cut))
        assert correction['complete'] and not correction['effects_performed'] and not correction['delivery_requested']
        work, = correction['work']
        assert work['expected_token'] == initial_token and work['edition'] == original
        assert box.evidence.knowledge_cut() == cut
        corrected, corrected_edition = form(corrected_content)
        assert corrected_edition.manifest.members[0].content == corrected_content
        assert box.products.current(scope.slot) == initial_token
        replacement = ProductPublicationIntent('scientific-correction', 'replace', scope.slot,
            work['expected_token'], corrected, work['reason'], datetime.now(timezone.utc), predecessor=original)
        with box.invoke('command.release.replace', snapshot=snapshot, inputs={'intent': replacement}) as replaced:
            assert replaced.outcome == 'succeeded', replaced.diagnostics
            assert replaced.output('publication').previous.current == original
        assert box.products.current(scope.slot).current == corrected
        assert box.products.value(original) == original_edition
        assert not box.products.deliveries().records
        assert box.products.currentness(ProductUseRequest(corrected, SCOPE,
            box.evidence.knowledge_cut(), datetime.now(timezone.utc), max_bytes=32*1024**2)).usable
        journal.validate_integrity()
