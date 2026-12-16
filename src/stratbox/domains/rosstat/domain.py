"""Rosstat publications and three bounded scientific series."""
from stratbox.actions.model.domains import DomainSpec
from stratbox.domains.lifecycle import assemble_domain
from stratbox.domains.rosstat.routes import COLLECTIONS
from stratbox.domains.rosstat.errors._manifest import DEFINITIONS as _ERRORS
from stratbox.domains.rosstat.common.publications import RUSSIA, REGIONS, KEP2_PUBLICATION, POPULATION_PUBLICATION
from stratbox.domains.rosstat.common.kep2 import KEP2_INDICATORS
from stratbox.domains.rosstat.series._manifest import SERIES
from stratbox.domains.rosstat.calculations._manifest import CALCULATIONS
from stratbox.domains.rosstat.products._manifest import PRODUCTS

DOMAIN = assemble_domain(DomainSpec(
    id="rosstat", collections=COLLECTIONS, common={
        "publications": {record.id: record for record in (RUSSIA, REGIONS, KEP2_PUBLICATION, POPULATION_PUBLICATION)},
        "indicators": KEP2_INDICATORS,
        "scientific_obligations": {
            "national_pdf_tables": "Reviewed numerical geometry and economic mappings remain required; text decoding supplies physical evidence only.",
            "regional_table_census": "Industrial production has reviewed scope; other archive tables require independent declarations.",
            "population_geography": "2022/2023 source rows and 2024 TERSON-MO retain their original identities; canonical municipal crosswalks require independent evidence.",
            "historical_layouts": "Reviewed support covers population 2022/2023/2024 and regional industry June/August 2026 layouts.",
        }},
    series={record.id: record for record in SERIES},
    calculations={record.id: record for record in CALCULATIONS},
    products={record.id: record for record in PRODUCTS}, errors=_ERRORS))
