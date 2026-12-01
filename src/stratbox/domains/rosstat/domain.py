"""The sole static Rosstat catalog: publications, actual table series and gaps."""
from stratbox.domains.rosstat.errors import DEFINITIONS as _ERRORS
from stratbox.domains.rosstat._error_contracts import METHODS_PRODUCTS_MONTHLY, METHODS_PRODUCTS_RENDER_MONTHLY_WORKBOOK
from stratbox.actions.model.parameter_profiles import parameter_contracts
from stratbox.actions.model.domains import Applicability, CalculationSpec, CommandSpec, DomainSpec, ProductSpec
from stratbox.actions.model.methods import MethodRef
from stratbox.domains.rosstat.common.publications import RUSSIA, REGIONS, KEP2_PUBLICATION, POPULATION_PUBLICATION
from stratbox.domains.rosstat.common.kep2 import KEP2_INDICATORS
from stratbox.domains.rosstat.series.kep2 import KEP2
from stratbox.domains.rosstat.series.population import POPULATION
from stratbox.domains.rosstat.series.regional_industry import REGIONAL_INDUSTRY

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
                Applicability(source_ids=frozenset({"rosstat.short_term_indicators"})), parameters=parameter_contracts(('observation_query', 'workbook_settings')), direct_errors=METHODS_PRODUCTS_MONTHLY)},
            settings={"format": "csv"}),
        "rosstat.kep2.monthly.xlsx": ProductSpec(id="rosstat.kep2.monthly.xlsx", commands={
            "command.view.prepare": CommandSpec(
                MethodRef("stratbox.domains.rosstat.methods.products:monthly"), None,
                Applicability(source_ids=frozenset({"rosstat.short_term_indicators"})), parameters=parameter_contracts(('observation_query', 'workbook_settings')), direct_errors=METHODS_PRODUCTS_MONTHLY),
            "command.product.render": CommandSpec(
                MethodRef("stratbox.domains.rosstat.methods.products:render_monthly_workbook"), None,
                Applicability(required_providers=frozenset()), parameters=parameter_contracts(('decimal_places', 'display_name', 'footnote', 'highlight_end', 'highlight_start', 'include_comparisons', 'month_label', 'series_name', 'workbook_settings', 'year_label')), direct_errors=METHODS_PRODUCTS_RENDER_MONTHLY_WORKBOOK)},
            settings={"format": "xlsx"}),
    },
 errors=_ERRORS)


from stratbox.domains.lifecycle import qualify_catalog as _qualify_catalog
from stratbox.domains.rosstat.common.lifecycle import source_profile as _source_profile

DOMAIN = _qualify_catalog(DOMAIN, _source_profile)
