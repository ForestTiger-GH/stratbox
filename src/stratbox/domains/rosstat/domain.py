"""The sole static Rosstat catalog: publications, actual table series and gaps."""
from stratbox.domains.rosstat.errors import DEFINITIONS as _ERRORS
from stratbox.domains.rosstat._error_contracts import METHODS_PRODUCTS_MONTHLY, METHODS_PRODUCTS_RENDER_MONTHLY
from stratbox.actions.model.parameter_profiles import parameter_contracts
from stratbox.actions.model.domains import Applicability, CalculationSpec, CommandSpec, DomainSpec, ProductSpec
from stratbox.actions.model.methods import MethodRef
from stratbox.domains.rosstat.common.publications import RUSSIA, REGIONS, KEP2_PUBLICATION, POPULATION_PUBLICATION
from stratbox.domains.rosstat.common.kep2 import KEP2_INDICATORS
from stratbox.domains.rosstat.series.kep2 import KEP2
from stratbox.domains.rosstat.series.population import POPULATION
from stratbox.domains.rosstat.series.regional_industry import REGIONAL_INDUSTRY
from stratbox.domains.product_contracts import dataset_product_contract
from dataclasses import replace
from stratbox.shared.data.expectations import AlternativeGroup, MemberKey
from stratbox.shared.data.product_lifecycle import ProductLimits, RepresentationProfile


_MONTHLY = dataset_product_contract('rosstat.kep2.monthly',
    targets=('rosstat.short_term_indicators',), slot_policy='rolling_window',
    format='csv', media_type='text/csv', renderer_id='stratbox.domains.rosstat.methods.products:render_monthly',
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
    'stratbox.domains.rosstat.methods.products:render_monthly', intended_use='human',
    limitations=('Visual rounding and display dates do not alter accepted values or measured periods.',))
_XLSX_RULE = replace(_CSV_RULE, role='content_xlsx',
    key=MemberKey('product_content', _MONTHLY.product_id, (('role', 'content_xlsx'),)),
    representation_profile_id=_XLSX_PROFILE.profile_id)
_MONTHLY = replace(_MONTHLY, member_rules=(_CSV_RULE, _XLSX_RULE),
    profiles=(*_MONTHLY.profiles, _XLSX_PROFILE), required_roles=(),
    alternatives=(AlternativeGroup('monthly_representation', (_CSV_RULE.key, _XLSX_RULE.key)),),
    policy=replace(_MONTHLY.policy, required_profiles=()))

DOMAIN = DomainSpec(
    id="rosstat",
    common={
        "publications": {RUSSIA.id: RUSSIA, REGIONS.id: REGIONS,
            KEP2_PUBLICATION.id: KEP2_PUBLICATION, POPULATION_PUBLICATION.id: POPULATION_PUBLICATION},
        "indicators": KEP2_INDICATORS,
        "scientific_obligations": {
            "national_pdf_tables": "Reviewed numerical table geometry and economic mappings remain required; text decoding is physical evidence only.",
            "regional_table_census": "Industrial production is reviewed; the remaining actual archive tables require their own inspected declarations.",
            "population_geography": "2022/2023 source rows and 2024 TERSON-MO are preserved; a canonical municipal crosswalk requires independent evidence.",
            "historical_layouts": "Population 2022/2023/2024 and regional industrial June/August 2026 layouts have bounded reviewed support.",
        },
    },
    series={KEP2.id: KEP2, POPULATION.id: POPULATION, REGIONAL_INDUSTRY.id: REGIONAL_INDUSTRY},
    calculations={"rosstat.index_growth": CalculationSpec(
        id="rosstat.index_growth",
        commands={"command.calculate.index": CommandSpec(
            MethodRef("stratbox.core.commands.calculations:calculate_index"),
            {"mode": "growth"}, Applicability())},
        inputs={"observations": "Published percent indices with explicit comparison bases"},
        semantics={"unit": "percent", "measure_kind": "index"},
    )},
    products={
        "rosstat.kep2.monthly": ProductSpec(id="rosstat.kep2.monthly", commands={
            "command.view.prepare": CommandSpec(
                MethodRef("stratbox.domains.rosstat.methods.products:monthly"), None,
                Applicability(source_ids=frozenset({"rosstat.short_term_indicators"})), parameters=parameter_contracts(('observation_query', 'workbook_settings')), direct_errors=METHODS_PRODUCTS_MONTHLY),
            "command.product.render": CommandSpec(
                MethodRef("stratbox.domains.rosstat.methods.products:render_monthly"), {'format': 'csv'},
                Applicability(required_providers=frozenset()), parameters=parameter_contracts(('format', 'decimal_places', 'display_name', 'footnote', 'highlight_end', 'highlight_start', 'include_comparisons', 'month_label', 'series_name', 'workbook_settings', 'year_label')), direct_errors=METHODS_PRODUCTS_RENDER_MONTHLY)},
            settings={"format": "csv"}, product_contract=_MONTHLY),
    },
 errors=_ERRORS)


from stratbox.domains.lifecycle import qualify_catalog as _qualify_catalog
from stratbox.domains.rosstat.common.lifecycle import source_profile as _source_profile

DOMAIN = _qualify_catalog(DOMAIN, _source_profile)
