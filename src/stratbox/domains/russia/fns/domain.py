"""Explicit FNS source, calculation and product declarations."""
from stratbox.actions.model.domains import DomainSpec
from stratbox.domains.lifecycle import assemble_domain
from stratbox.domains.russia.fns.routes import COLLECTIONS
from stratbox.domains.russia.fns.errors._manifest import DEFINITIONS as _ERRORS
from stratbox.domains.russia.fns.common.indicators import INDICATORS, MEMBERS
from stratbox.domains.russia.fns.common.rules import RULES
from stratbox.domains.russia.fns.common.record_profiles import PROFILES
from stratbox.domains.russia.fns.common.bindings import BINDINGS
from stratbox.domains.russia.fns.common.access import ACCESS
from stratbox.domains.russia.fns.common.publications import SME_PUBLICATION, LEGAL_PUBLICATION
from stratbox.domains.russia.fns.series._manifest import SERIES
from stratbox.domains.russia.fns.calculations._manifest import CALCULATIONS
from stratbox.domains.russia.fns.products._manifest import PRODUCTS

DOMAIN = assemble_domain(DomainSpec(
    id="fns", collections=COLLECTIONS,
    common={ACCESS.id: ACCESS, "fns.sme.publication": SME_PUBLICATION,
            "fns.1yur.publication": LEGAL_PUBLICATION},
    property_rules=tuple(rule for group in RULES.values() for rule in group.values()),
    record_profiles=tuple(PROFILES.values()),
    indicators=INDICATORS, field_bindings=BINDINGS,
    members=tuple(MEMBERS.values()),
    series={record.id: record for record in SERIES},
    calculations={record.id: record for record in CALCULATIONS},
    products={record.id: record for record in PRODUCTS}, errors=_ERRORS))
