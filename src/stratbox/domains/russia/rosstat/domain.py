"""Rosstat publications and bounded scientific series."""
from stratbox.actions.model.domains import DomainSpec
from stratbox.domains.lifecycle import assemble_domain
from stratbox.domains.russia.rosstat.routes import COLLECTIONS
from stratbox.domains.russia.rosstat.errors._manifest import DEFINITIONS as _ERRORS
from stratbox.domains.russia.rosstat.common.publications import RUSSIA, REGIONS, KEP2_PUBLICATION, POPULATION_PUBLICATION, OPERATIONAL_PUBLICATION
from stratbox.domains.russia.rosstat.common.population.indicators import INDICATORS, MEMBERS, BINDINGS
from stratbox.domains.russia.rosstat.common.kep2 import KEP2_INDICATORS
from stratbox.domains.russia.rosstat.series._manifest import SERIES
from stratbox.domains.russia.rosstat.calculations._manifest import CALCULATIONS
from stratbox.domains.russia.rosstat.products._manifest import PRODUCTS

DOMAIN = assemble_domain(DomainSpec(
    id="rosstat", collections=COLLECTIONS, common={
        "publications": {record.id: record for record in (RUSSIA, REGIONS, KEP2_PUBLICATION, POPULATION_PUBLICATION, OPERATIONAL_PUBLICATION)},
        "indicators": KEP2_INDICATORS,
        "scientific_obligations": {
            "national_pdf_tables": "Reviewed numerical geometry and economic mappings remain required; text decoding supplies physical evidence only.",
            "regional_table_census": "Industrial production has reviewed scope; other archive tables require independent declarations.",
            "population_geography": "Source labels and TERSON-MO codes guide interpretation; canonical municipal crosswalks require independent evidence.",
            "historical_layouts": "Reviewed support covers population bulletins 2012–2024 and operational tables 2020–2025 and regional industry June/August 2026 layouts.",
        }},
    indicators=INDICATORS, members=MEMBERS, field_bindings=BINDINGS,
    series={record.id: record for record in SERIES},
    calculations={record.id: record for record in CALCULATIONS},
    products={record.id: record for record in PRODUCTS}, errors=_ERRORS))
