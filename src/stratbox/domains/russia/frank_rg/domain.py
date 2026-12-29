"""Delivered Frank RG identities and independently reviewed numeric layouts."""
from dataclasses import replace
from stratbox.actions.model.domains import DomainSpec
from stratbox.domains.lifecycle import assemble_domain
from stratbox.domains.russia.frank_rg.routes import COLLECTIONS
from stratbox.domains.russia.frank_rg.errors._manifest import DEFINITIONS as _ERRORS
from stratbox.domains.russia.frank_rg.common.delivery import DELIVERED_REPORTS
from stratbox.domains.russia.frank_rg.common.recognition import RULES
from stratbox.domains.russia.frank_rg.series._manifest import SERIES

DOMAIN = assemble_domain(DomainSpec(id="frank_rg", collections=COLLECTIONS, common={
    "publications": {DELIVERED_REPORTS.id: DELIVERED_REPORTS}, "name_rules": RULES,
    "scientific_obligations": {
        "publisher_layouts": "All fourteen file identities are recognized; reviewed built-in cell maps require retained publisher workbooks.",
        "cross_period_methods": "Filename periods and weekly or quarterly labels do not establish numerical intervals or accumulation.",
        "source_delivery": "FileStore inventories and supplied bytes are supported; public website acquisition remains outside declared competence.",
    }}, series={record.id: replace(record,
        statistical_service="stratbox.domains.russia.frank_rg.statistics") for record in SERIES},
    calculations={}, products={}, errors=_ERRORS))
