"""Selected-snapshot product resolution rejects forged or weakened meaning."""
from dataclasses import replace

import pytest

from stratbox.actions.catalog.assembly import catalog_snapshot
from stratbox.actions.catalog.domains import DomainCatalog
from stratbox.actions.catalog.product_contracts import resolve_product_requirements
from stratbox.shared.data.expectations import MemberKey
from stratbox.shared.data.product_lifecycle import (
    ProductContract, ProductMemberRule, ProductPublicationPolicy, ProductScope, RepresentationProfile,
)
from stratbox.shared.data.qualifications import ScopeRef
from stratbox.shared.errors import StratboxValueError


def scope_for(contract):
    return ProductScope(contract.product_id, contract.slot_policy,
        tuple((axis, 'reviewed-selection') for axis in contract.required_axes), 'fixed',
        ScopeRef('product', contract.product_id))


def test_all_catalog_products_have_authored_requirements():
    snapshot = catalog_snapshot()
    products = tuple(product for domain in snapshot.domains.domains.values() for product in domain.products.values())
    assert len(products) == 12
    assert 'cbr.industries.issue_workbook' in {product.id for product in products}
    for product in products:
        contract = product.product_contract
        requirements = contract.requirements(scope_for(contract), snapshot.identity)
        assert resolve_product_requirements(snapshot, requirements) is requirements
        assert requirements.expectation.required or requirements.expectation.alternatives
        assert contract.limitations
        assert all(rule.required_qualification_kinds or rule.qualifications for rule in contract.member_rules)
        for rule in contract.member_rules:
            for target in rule.target_ids:
                assert snapshot.domains.get(target).id == target
    monthly = snapshot.domains.get('rosstat.kep2.monthly', kind='product').product_contract
    assert {profile.format for profile in monthly.profiles} == {'csv', 'xlsx'}
    assert monthly.alternatives[0].minimum == 1
    with pytest.raises(StratboxValueError, match='catalog.target_unknown'):
        snapshot.domains.get('rosstat.kep2.monthly.xlsx', kind='product')


@pytest.mark.parametrize('change', ('snapshot', 'definition', 'policy', 'members', 'limits'))
def test_same_product_name_never_authorizes_weakened_or_forged_requirements(change):
    snapshot = catalog_snapshot()
    contract = snapshot.domains.get('fns.sme.regional', kind='product').product_contract
    requirements = contract.requirements(scope_for(contract), snapshot.identity)
    if change == 'snapshot':
        altered = replace(requirements, definition=replace(requirements.definition, catalog_snapshot_identity='other'))
    elif change == 'definition':
        altered = replace(requirements, definition=replace(requirements.definition, definition_identity='other'))
    elif change == 'policy':
        altered = replace(requirements, policy=replace(requirements.policy, allow_known_partial=True))
    elif change == 'members':
        altered = replace(requirements, member_rules=(replace(requirements.member_rules[0],
            required_qualification_kinds=(), target_ids=()),))
    else:
        altered = replace(requirements, limits=replace(requirements.limits, max_scan=requirements.limits.max_scan + 1))
    with pytest.raises(StratboxValueError, match='definition_mismatch'):
        resolve_product_requirements(snapshot, altered)


def test_selected_overlay_is_authoritative_and_policy_may_only_tighten():
    standard = catalog_snapshot()
    domains = dict(standard.domains.domains)
    domain = domains['fns']
    products = dict(domain.products)
    product = products['fns.sme.regional']
    contract = replace(product.product_contract, policy=replace(product.product_contract.policy, allow_empty=True))
    products[product.id] = replace(product, product_contract=contract)
    domains['fns'] = replace(domain, products=products)
    selected = catalog_snapshot(domains=DomainCatalog(domains))
    requirements = contract.requirements(scope_for(contract), selected.identity)
    assert resolve_product_requirements(selected, requirements) is requirements
    with pytest.raises(StratboxValueError, match='definition_mismatch'):
        resolve_product_requirements(standard, requirements)
    tightened = replace(requirements, policy=replace(requirements.policy, allow_empty=False),
        limits=replace(requirements.limits, max_scan=100))
    assert resolve_product_requirements(selected, tightened) is tightened


def adhoc_contract():
    product_id = 'adhoc:fixture:regional-report'
    profile = RepresentationProfile('fixture.csv', 'csv', 'text/csv',
        'stratbox.core.commands.products:product_render')
    rule = ProductMemberRule(MemberKey('product_content', product_id, (('role', 'content'),)),
        'content', ('data.source_dataset',), target_ids=('fns.sme',),
        representation_profile_id=profile.profile_id, required_qualification_kinds=('valid_observations',))
    return ProductContract(product_id, '1', 'fixed_scope', (rule,), (profile,),
        ProductPublicationPolicy(required_profiles=(profile.profile_id,)), required_roles=('content',),
        limitations=('Only exact selected observations are represented.',))


def test_finite_adhoc_contract_seals_existing_capabilities_without_catalog_registration():
    snapshot = catalog_snapshot()
    contract = adhoc_contract()
    requirements = contract.requirements(scope_for(contract), snapshot.identity)
    assert requirements.adhoc_contract == contract
    assert resolve_product_requirements(snapshot, requirements) is requirements
    with pytest.raises(StratboxValueError, match='catalog.target_unknown'):
        snapshot.domains.get(contract.product_id)


@pytest.mark.parametrize('change', ('renderer', 'target', 'producer', 'type'))
def test_adhoc_declaration_cannot_load_unadmitted_code_or_targets(change):
    snapshot = catalog_snapshot()
    contract = adhoc_contract()
    if change == 'renderer':
        contract = replace(contract, profiles=(replace(contract.profiles[0], renderer_id='unadmitted.module:execute'),))
    else:
        modifications = {
            'target': {'target_ids': ('unknown.source',)},
            'producer': {'producer_ids': ('unadmitted.module:execute',)},
            'type': {'allowed_types': ('runtime.unadmitted_payload',)},
        }[change]
        contract = replace(contract, member_rules=(replace(contract.member_rules[0], **modifications),))
    requirements = contract.requirements(scope_for(contract), snapshot.identity)
    with pytest.raises(StratboxValueError, match='definition_unavailable'):
        resolve_product_requirements(snapshot, requirements)


def test_sors_managed_product_preserves_full_native_scientific_boundary():
    snapshot = catalog_snapshot()
    rule = snapshot.domains.get('cbr.sors.workbook', kind='product').product_contract.member_rules[0]
    assert rule.target_ids == ('cbr.sors',)
    assert rule.required_qualification_kinds == ('scientific_derivation',)
    assert rule.native_type_id.endswith('.sors_restoration_result')
    assert dict(rule.required_semantics)['input_topology'] == 'coupled'
    assert rule.completeness == 'complete'


@pytest.mark.parametrize('renderer', ('command.artifact.commit', 'command.archive.pack'))
def test_finite_originals_profiles_use_only_admitted_retention_or_packaging_methods(renderer):
    snapshot = catalog_snapshot()
    original = adhoc_contract()
    profile = replace(original.profiles[0], format='bin', media_type='application/octet-stream',
        renderer_id=renderer, intended_use='originals')
    rule = replace(original.member_rules[0], allowed_types=('data.immutable_material_ref',),
        target_ids=(), required_qualification_kinds=('artifact_representation',))
    contract = replace(original, profiles=(profile,), member_rules=(rule,))
    requirements = contract.requirements(scope_for(contract), snapshot.identity)
    assert resolve_product_requirements(snapshot, requirements) is requirements
    invalid = replace(contract, profiles=(replace(profile, renderer_id='command.data.fetch'),))
    with pytest.raises(StratboxValueError, match='definition_unavailable'):
        resolve_product_requirements(snapshot, invalid.requirements(scope_for(invalid), snapshot.identity))


def test_part_i_known_partial_scope_is_authored_and_source_sme_remains_strict():
    snapshot = catalog_snapshot()
    part_i = snapshot.domains.get('fns.1yur.regional', kind='product').product_contract
    sme = snapshot.domains.get('fns.sme.regional', kind='product').product_contract
    assert part_i.policy.allow_known_partial and not sme.policy.allow_known_partial
    assert dict(part_i.member_rules[0].required_semantics) == {'scope': 'reviewed_part_i'}
    assert part_i.member_rules[0].completeness == 'known_partial'
