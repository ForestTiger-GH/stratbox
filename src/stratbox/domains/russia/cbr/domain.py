"""Explicit Bank of Russia catalog assembled from authored subject records."""
from stratbox.actions.model.domains import DomainSpec
from stratbox.domains.lifecycle import assemble_domain
from stratbox.domains.russia.cbr.routes import COLLECTIONS
from stratbox.domains.russia.cbr.errors import DEFINITIONS
from stratbox.domains.russia.cbr.common.access import CBR_ACCESS
from stratbox.domains.russia.cbr.payloads import PAYLOAD_CODECS
from stratbox.domains.russia.cbr.calculations._manifest import CALCULATIONS
from stratbox.domains.russia.cbr.products._manifest import PRODUCTS
from stratbox.domains.russia.cbr.series.reporting_forms.publications import PUBLICATIONS
from stratbox.domains.russia.cbr.series.service_network._manifest import SERIES as SERVICE_NETWORK
from stratbox.domains.russia.cbr.series.household_finance._manifest import SERIES as HOUSEHOLD_FINANCE
from stratbox.domains.russia.cbr.series.monetary_statistics._manifest import SERIES as MONETARY_STATISTICS
from stratbox.domains.russia.cbr.series.project_finance._manifest import SERIES as PROJECT_FINANCE
from stratbox.domains.russia.cbr.series.exchange_rates._manifest import SERIES as EXCHANGE_RATES
from stratbox.domains.russia.cbr.series.reporting_forms._manifest import SERIES as REPORTING_FORMS
from stratbox.domains.russia.cbr.series.banking_sector_structure._manifest import SERIES as BANKING_SECTOR_STRUCTURE
from stratbox.domains.russia.cbr.series.external_debt._manifest import SERIES as EXTERNAL_DEBT
from stratbox.domains.russia.cbr.series.funding._manifest import SERIES as FUNDING
from stratbox.domains.russia.cbr.series.corporate_lending._manifest import SERIES as CORPORATE_LENDING
from stratbox.domains.russia.cbr.series.household_lending._manifest import SERIES as HOUSEHOLD_LENDING
from stratbox.domains.russia.cbr.series.securities._manifest import SERIES as SECURITIES

from stratbox.domains.russia.cbr.common.service import declare
from stratbox.domains.russia.cbr.common.surveys import declare as declare_survey, PROFILE as SURVEY_PROFILE
from stratbox.domains.russia.cbr.common.indicators import CONCEPTS, FIELDS, RULES
from stratbox.domains.russia.cbr.common.escrow_indicators import (
    INDICATORS as ESCROW_INDICATORS, MEMBERS as ESCROW_MEMBERS, BINDINGS as ESCROW_BINDINGS,
)
from stratbox.domains.russia.cbr.methods.records.workbooks import PROFILE
from stratbox.domains.russia.cbr.calculations.industry.records import PROFILES
from stratbox.domains.russia.cbr.calculations.arrears import PROFILE as SHARE

_SERIES = (
    *SERVICE_NETWORK,
    *HOUSEHOLD_FINANCE,
    *MONETARY_STATISTICS,
    *PROJECT_FINANCE,
    *EXCHANGE_RATES,
    *REPORTING_FORMS,
    *BANKING_SECTOR_STRUCTURE,
    *EXTERNAL_DEBT,
    *FUNDING,
    *CORPORATE_LENDING,
    *HOUSEHOLD_LENDING,
    *SECURITIES,
)

DOMAIN = assemble_domain(DomainSpec(
    id="cbr", collections=COLLECTIONS,
    common={"access": CBR_ACCESS, "publications": {PUBLICATIONS.id: PUBLICATIONS}},
    series={record.id: declare_survey(declare(record)) for record in _SERIES},
    indicators=(*CONCEPTS.values(), *ESCROW_INDICATORS),
    members=(*(member for member, _ in FIELDS.values()), *ESCROW_MEMBERS),
    field_bindings=(*(binding for _, binding in FIELDS.values()), *ESCROW_BINDINGS),
    record_profiles=(PROFILE, SURVEY_PROFILE, SHARE, *PROFILES),
    property_rules=tuple(rule for group in RULES.values() for rule in group.values()),
    calculations={record.id: record for record in CALCULATIONS},
    products={record.id: record for record in PRODUCTS},
    errors=DEFINITIONS, payload_codecs=PAYLOAD_CODECS,
))
