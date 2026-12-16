"""Explicit Bank of Russia catalog assembled from authored subject records."""
from stratbox.actions.model.domains import DomainSpec
from stratbox.domains.lifecycle import assemble_domain
from stratbox.domains.cbr.routes import COLLECTIONS
from stratbox.domains.cbr.errors import DEFINITIONS
from stratbox.domains.cbr.common.access import CBR_ACCESS
from stratbox.domains.cbr.payloads import PAYLOAD_CODECS
from stratbox.domains.cbr.calculations._manifest import CALCULATIONS
from stratbox.domains.cbr.products._manifest import PRODUCTS
from stratbox.domains.cbr.series.reporting_forms.publications import PUBLICATIONS
from stratbox.domains.cbr.series.service_network._manifest import SERIES as SERVICE_NETWORK
from stratbox.domains.cbr.series.household_finance._manifest import SERIES as HOUSEHOLD_FINANCE
from stratbox.domains.cbr.series.monetary_statistics._manifest import SERIES as MONETARY_STATISTICS
from stratbox.domains.cbr.series.project_finance._manifest import SERIES as PROJECT_FINANCE
from stratbox.domains.cbr.series.exchange_rates._manifest import SERIES as EXCHANGE_RATES
from stratbox.domains.cbr.series.reporting_forms._manifest import SERIES as REPORTING_FORMS
from stratbox.domains.cbr.series.banking_sector_structure._manifest import SERIES as BANKING_SECTOR_STRUCTURE
from stratbox.domains.cbr.series.external_debt._manifest import SERIES as EXTERNAL_DEBT
from stratbox.domains.cbr.series.funding._manifest import SERIES as FUNDING
from stratbox.domains.cbr.series.corporate_lending._manifest import SERIES as CORPORATE_LENDING
from stratbox.domains.cbr.series.household_lending._manifest import SERIES as HOUSEHOLD_LENDING
from stratbox.domains.cbr.series.securities._manifest import SERIES as SECURITIES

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
    series={record.id: record for record in _SERIES},
    calculations={record.id: record for record in CALCULATIONS},
    products={record.id: record for record in PRODUCTS},
    errors=DEFINITIONS, payload_codecs=PAYLOAD_CODECS,
))
