"""Exact scientific reliance, physical deduplication and product use stay distinct."""
from dataclasses import replace
from datetime import datetime, timezone

import pytest

from stratbox.actions.catalog import DomainCatalog
from stratbox.core.storage.filestore import LocalFileStore
from stratbox.sdk import StrategyBox
from stratbox.shared.data.assessment import Assessment
from stratbox.shared.data.datasets.models import SourceDataset
from stratbox.shared.data.expectations import MemberKey
from stratbox.shared.data.lifecycle import ImpactRequest
from stratbox.shared.data.product_lifecycle import (
    ProductContract, ProductImpactRequest, ProductMemberRule, ProductPublicationIntent,
    ProductPublicationPolicy, ProductScope, ProductUseRequest,
)
from stratbox.shared.data.qualifications import ScopeRef
from product_lifecycle_helpers import build_product
from tests.integration.standard_routes.test_lifecycle_current_work import acquired_product, SOURCE, SCOPE, PRODUCT
from tests.integration.standard_routes.test_required_qualification_reliance import negative_qualification


def _managed_acquired(box, source, rendered, *, publish=True):
    profile = box.products.definition(PRODUCT).product_contract.profiles[0]
    identifier = 'adhoc:acquired.regional'
    rule = ProductMemberRule(MemberKey('product_content', identifier, (('role', 'table'),)),
        'table', ('data.source_dataset',), target_ids=(SOURCE,),
        required_qualification_kinds=('valid_observations',), representation_profile_id=profile.profile_id)
    contract = ProductContract(identifier, '1', 'fixed_scope', (rule,), (profile,),
        ProductPublicationPolicy(required_profiles=(profile.profile_id,)), required_roles=('table',))
    scope = ProductScope(identifier, 'fixed_scope', (), 'controlled-selection', SCOPE)
    requirements = contract.requirements(scope, box.snapshot.identity)
    with box.invoke('command.artifact.commit', inputs={
            'material': box.evidence.bind(rendered.accepted_use('product')), 'destination': 'managed'}) as retained:
        assert retained.outcome == 'succeeded', retained.diagnostics
        reference = retained.output('reference')
    with box.invoke('command.product.bind', inputs={
            'content': box.evidence.bind(source.accepted_use('dataset')),
            'representation': box.evidence.bind(rendered.accepted_use('product')),
            'reference': reference, 'key': requirements.member_rules[0].key, 'profile': profile}) as bound:
        assert bound.outcome == 'succeeded', bound.diagnostics
        member = bound.output('member')
    with box.invoke('operation.product.build', inputs={
            'requirements': requirements, 'members': (member,)}) as built:
        assert built.outcome == 'succeeded', built.diagnostics
        edition = built.accepted_use('edition')
    if not publish:
        return edition, scope
    intent = ProductPublicationIntent('actual-source-edition', 'publish', scope.slot,
        box.products.current(scope.slot), edition, 'Controlled acquired source qualification.', datetime.now(timezone.utc))
    with box.invoke('command.release.publish', inputs={'intent': intent}) as published:
        assert published.outcome == 'succeeded', published.diagnostics
    return edition, scope


@pytest.mark.parametrize('outcome,expected', [('fail', 'invalidated'), ('conflicted', 'disputed')])
def test_competent_negative_science_blocks_use_without_rewriting_publication(acquired_product, outcome, expected):
    box, _, source, _, rendered, _ = acquired_product
    edition, scope = _managed_acquired(box, source, rendered)
    before = ProductUseRequest(edition, scope.coverage_scope, box.evidence.knowledge_cut(),
        datetime.now(timezone.utc), max_bytes=64*1024**2)
    current = box.products.currentness(before)
    assert current.usable and current.currentness.status == 'current', current
    token = box.products.current(scope.slot)
    tiny = box.products.currentness(replace(before, max_bytes=128))
    assert not tiny.complete and not tiny.usable
    claim = next(claim for claim in box.evidence.qualifications(source.accepted_use('dataset')).claims
        if claim.kind == 'valid_observations')
    # This explicit reviewer fixture supplies competent scoped negative evidence;
    # it makes no claim to be a new publisher observation.
    negative_qualification(box.session.journal, claim, outcome)
    request = replace(before, knowledge_cut=box.evidence.knowledge_cut(), evaluated_at=datetime.now(timezone.utc))
    assessed = box.products.currentness(request)
    assert assessed.currentness.status == expected and not assessed.usable, assessed
    assert assessed.publication_status == 'current' and box.products.current(scope.slot) == token
    impacted = box.products.impact(ProductImpactRequest(ImpactRequest('negative', request.knowledge_cut,
        max_bytes=64*1024**2)))
    assert impacted.complete and edition in {record.accepted_use for record in impacted.editions}, impacted


def test_same_bytes_keep_original_retention_provenance_and_requalify_new_partial_content(tmp_path):
    with StrategyBox(domains=DomainCatalog({}), providers={'filestore': LocalFileStore(tmp_path)}) as box:
        first = build_product(box)
        partial = SourceDataset('fixture', ({'period': '2026-11', 'metric': 'balance', 'value': 12},),
            assessment=Assessment('partial', findings=('fixture.missing_independent_member',)))
        with box.invoke('command.observations.validate', inputs={'dataset': partial}) as validated:
            assert validated.outcome == 'succeeded', validated.diagnostics
            content = validated.accepted_use('dataset')
        with box.invoke('operation.product.member', inputs={
                'dataset': box.evidence.bind(content), 'key': first.member.key,
                'profile': first.profile, 'destination': 'objects'}) as formed:
            assert formed.outcome == 'succeeded', formed.diagnostics
            member = formed.output('member')
        assert member.content != first.member.content
        assert member.artifact.byte_identity == first.member.artifact.byte_identity
        assert member.artifact.reference == first.member.artifact.reference
        assert member.artifact.retention_effect_id == first.member.artifact.retention_effect_id
        with box.invoke('operation.product.build', inputs={
                'requirements': first.requirements, 'members': (member,)}) as refused:
            assert refused.outcome == 'failed' and 'edition' not in refused.outputs
        assert len(box.products.editions().records) == 1


def test_representation_binds_selected_occurrence_not_an_earlier_same_body_ancestor(tmp_path):
    with StrategyBox(domains=DomainCatalog({}), providers={'filestore': LocalFileStore(tmp_path)}) as box:
        first = build_product(box)
        with box.invoke('command.observations.select', inputs={
                'dataset': box.evidence.bind(first.content), 'query': {'metrics': ('balance',)}}) as selected:
            assert selected.outcome == 'succeeded', selected.diagnostics
            content = selected.accepted_use('dataset')
        assert content != first.content
        with box.invoke('operation.product.member', inputs={
                'dataset': box.evidence.bind(content), 'key': first.member.key,
                'profile': first.profile, 'destination': 'objects'}) as formed:
            assert formed.outcome == 'succeeded', formed.diagnostics
            member = formed.output('member')
        with box.invoke('command.product.bind', inputs={
                'content': box.evidence.bind(first.content),
                'representation': box.evidence.bind(member.representation),
                'reference': member.artifact.reference, 'key': member.key, 'profile': first.profile}) as forged:
            assert forged.outcome == 'failed'
            assert 'product.artifact_binding_invalid' in {item.code for item in forged.diagnostics}
        assert member.content == content
        assert box.products.value(first.reference) == first.edition


def test_logical_binding_preserves_original_physical_receipt_metadata(tmp_path):
    with StrategyBox(domains=DomainCatalog({}), providers={'filestore': LocalFileStore(tmp_path)}) as box:
        first = build_product(box)
        changed_metadata = replace(first.member.artifact.reference,
            metadata={'source_id': 'caller.alias', 'status': 'complete'})
        with box.invoke('command.product.bind', inputs={
                'content': box.evidence.bind(first.content),
                'representation': box.evidence.bind(first.member.representation),
                'reference': changed_metadata, 'key': first.member.key, 'profile': first.profile}) as bound:
            assert bound.outcome == 'succeeded', bound.diagnostics
            assert bound.output('member').artifact.reference == first.member.artifact.reference
