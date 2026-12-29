"""One monthly KEP2 product with alternative CSV and XLSX profiles."""
from stratbox.domains.lifecycle import author_product
from dataclasses import replace
from stratbox.actions.model.domains import Applicability, CommandSpec, ProductSpec
from stratbox.actions.model.methods import MethodRef
from stratbox.actions.model.parameter_profiles import parameter_contracts
from stratbox.domains.russia.rosstat.errors.contracts.views import METHODS_PRODUCTS_MONTHLY
from stratbox.domains.russia.rosstat.errors.contracts.rendering import METHODS_PRODUCTS_RENDER_MONTHLY
from stratbox.domains.product_contracts import dataset_product_contract
from stratbox.shared.data.expectations import AlternativeGroup, MemberKey
from stratbox.shared.data.product_lifecycle import ProductLimits, RepresentationProfile

_MONTHLY = dataset_product_contract('rosstat.kep2.monthly',
    targets=('rosstat.short_term_indicators',), slot_policy='rolling_window',
    format='csv', media_type='text/csv', renderer_id='stratbox.domains.russia.rosstat.methods.rendering.monthly:render_monthly',
    intended_use='machine', allowed_axes=('selection', 'indicators', 'measures', 'start'),
    # Exact content plus the prepared monthly view and retained representation
    # requires 8,903,408 bytes for controlled CSV and 7,670,798 for XLSX.
    # One finite allowance covers both profiles and canonical seal/use proofs.
    limits=ProductLimits(max_proof_bytes=16 * 1024**2),
    required_axes=('selection',), limitations=(
        'Only selected reviewed monthly KEP2 indicators for the Russian Federation are included.',
        'The next-period display date remains distinct from the measured calendar interval.',
        'Missing observations retain value status and never become numeric zero.'))

_CSV_RULE = replace(_MONTHLY.member_rules[0], role='content_csv',
    key=MemberKey('product_content', _MONTHLY.product_id, (('role', 'content_csv'),)))

_XLSX_PROFILE = RepresentationProfile('rosstat.kep2.monthly.xlsx', 'xlsx',
    'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet',
    'stratbox.domains.russia.rosstat.methods.rendering.monthly:render_monthly', intended_use='human',
    limitations=('Visual rounding and display dates do not alter accepted values or measured periods.',))

_XLSX_RULE = replace(_CSV_RULE, role='content_xlsx',
    key=MemberKey('product_content', _MONTHLY.product_id, (('role', 'content_xlsx'),)),
    representation_profile_id=_XLSX_PROFILE.profile_id)

_MONTHLY = replace(_MONTHLY, member_rules=(_CSV_RULE, _XLSX_RULE),
    profiles=(*_MONTHLY.profiles, _XLSX_PROFILE), required_roles=(),
    alternatives=(AlternativeGroup('monthly_representation', (_CSV_RULE.key, _XLSX_RULE.key)),),
    policy=replace(_MONTHLY.policy, required_profiles=()))

KEP2_MONTHLY = author_product(ProductSpec(id="rosstat.kep2.monthly", commands={
            "command.view.prepare": CommandSpec(
                MethodRef("stratbox.domains.russia.rosstat.methods.views.monthly:monthly"), None,
                Applicability(source_ids=frozenset({"rosstat.short_term_indicators"})), parameters=parameter_contracts(('observation_query', 'workbook_settings')), direct_errors=METHODS_PRODUCTS_MONTHLY),
            "command.product.render": CommandSpec(
                MethodRef("stratbox.domains.russia.rosstat.methods.rendering.monthly:render_monthly"), {'format': 'csv'},
                Applicability(required_providers=frozenset()), parameters=parameter_contracts(('format', 'decimal_places', 'display_name', 'footnote', 'highlight_end', 'highlight_start', 'include_comparisons', 'month_label', 'series_name', 'workbook_settings', 'year_label')), direct_errors=METHODS_PRODUCTS_RENDER_MONTHLY)},
            settings={"format": "csv"}, placement='kep2', product_contract=_MONTHLY), scientific_scope='Monthly reviewed KEP2 indicator view with alternative CSV or XLSX representations.', limitations=('The exact product contract controls required members and selected scope.', 'Rendering and publication do not establish independent source truth or historical coverage.'))
