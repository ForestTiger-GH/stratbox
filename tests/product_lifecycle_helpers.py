"""Real accepted content, retained bytes and finite ad hoc product fixtures."""
from datetime import datetime, timezone
from types import SimpleNamespace

from stratbox.shared.data.assessment import Assessment
from stratbox.shared.data.datasets.models import SourceDataset
from stratbox.shared.data.expectations import MemberKey
from stratbox.shared.data.product_lifecycle import (
    ProductContract, ProductMemberRule, ProductPublicationPolicy, ProductScope, RepresentationProfile,
)
from stratbox.shared.data.qualifications import ScopeRef
from stratbox.shared.data.materials.carriers import Material


def table_requirements(box, *, product_id='adhoc:integration.table'):
    profile = RepresentationProfile('fixture.csv', 'csv', 'text/csv',
        'stratbox.core.commands.products:product_render')
    rule = ProductMemberRule(MemberKey('product_content', product_id, (('role', 'table'),)),
        'table', ('data.source_dataset',), completeness='selected_scope',
        representation_profile_id=profile.profile_id)
    contract = ProductContract(product_id, '1', 'fixed_scope', (rule,), (profile,),
        ProductPublicationPolicy(require_current=False, required_profiles=(profile.profile_id,)),
        required_roles=('table',))
    scope = ProductScope(product_id, 'fixed_scope', (), 'selected', ScopeRef('source', 'fixture'),
                         knowledge_policy='pinned', evaluated_at=datetime.now(timezone.utc))
    requirements = contract.requirements(scope, box.snapshot.identity)
    return requirements, profile


def build_product(box, *, value=12, product_id='adhoc:integration.table'):
    requirements, profile = table_requirements(box, product_id=product_id)
    scope = requirements.scope
    dataset = SourceDataset('fixture', ({'period': '2026-11', 'metric': 'balance', 'value': value},),
                            assessment=Assessment('complete'))
    with box.invoke('command.observations.validate', inputs={'dataset': dataset}) as accepted:
        assert accepted.outcome == 'succeeded', accepted.diagnostics
        content = accepted.accepted_use('dataset')
    with box.invoke('operation.product.member', inputs={
            'dataset': box.evidence.bind(content), 'key': requirements.member_rules[0].key,
            'profile': profile, 'destination': 'objects'}) as formed:
        assert formed.outcome == 'succeeded', formed.diagnostics
        member = formed.output('member')
    with box.invoke('operation.product.build', inputs={
            'requirements': requirements, 'members': (member,)}) as built:
        assert built.outcome == 'succeeded', built.diagnostics
        reference, edition = built.accepted_use('edition'), built.output('edition')
    return SimpleNamespace(reference=reference, edition=edition, requirements=requirements,
                           member=member, profile=profile, content=content, scope=scope)


def build_originals(box, material=None, *, product_id='adhoc:integration.originals'):
    """Keep exact retained physical content within a separately admitted edition."""
    material = material or Material(b'preserved original', media_type='application/octet-stream')
    profile = RepresentationProfile('fixture.originals', 'bin', material.media_type,
        'command.artifact.commit', intended_use='originals')
    rule = ProductMemberRule(MemberKey('product_content', product_id, (('role', 'originals'),)),
        'originals', ('data.immutable_material_ref',), representation_profile_id=profile.profile_id)
    contract = ProductContract(product_id, '1', 'fixed_scope', (rule,), (profile,),
        ProductPublicationPolicy(require_current=False, required_profiles=(profile.profile_id,)),
        required_roles=('originals',))
    scope = ProductScope(product_id, 'fixed_scope', (), 'selected', ScopeRef('originals', 'fixture'),
                         knowledge_policy='pinned', evaluated_at=datetime.now(timezone.utc))
    requirements = contract.requirements(scope, box.snapshot.identity)
    with box.invoke('command.artifact.commit', inputs={
            'material': material, 'destination': 'originals'}) as retained:
        assert retained.outcome == 'succeeded', retained.diagnostics
        content, physical = retained.accepted_use('reference'), retained.output('reference')
    with box.invoke('command.product.bind', inputs={
            'content': box.evidence.bind(content), 'representation': box.evidence.bind(content),
            'reference': physical, 'key': requirements.member_rules[0].key, 'profile': profile}) as bound:
        assert bound.outcome == 'succeeded', bound.diagnostics
        member = bound.output('member')
    with box.invoke('operation.product.build', inputs={
            'requirements': requirements, 'members': (member,)}) as built:
        assert built.outcome == 'succeeded', built.diagnostics
        reference, edition = built.accepted_use('edition'), built.output('edition')
    return SimpleNamespace(reference=reference, edition=edition, requirements=requirements,
                           member=member, profile=profile, content=content, scope=scope)
