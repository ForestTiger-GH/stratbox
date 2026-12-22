"""Explicit FNS source, calculation and product declarations."""
from stratbox.actions.model.domains import DomainSpec
from stratbox.domains.lifecycle import assemble_domain
from stratbox.domains.fns.routes import COLLECTIONS
from stratbox.domains.fns.errors._manifest import DEFINITIONS as _ERRORS
from stratbox.domains.fns.common.indicators import INDICATORS, MEMBERS
from stratbox.domains.fns.common.rules import RULES
from stratbox.domains.fns.common.record_profiles import PROFILES
from stratbox.domains.fns.common.bindings import BINDINGS
from stratbox.domains.fns.common.access import ACCESS
from stratbox.domains.fns.common.publications import SME_PUBLICATION, LEGAL_PUBLICATION
from stratbox.domains.fns.series._manifest import SERIES
from stratbox.domains.fns.calculations._manifest import CALCULATIONS
from stratbox.domains.fns.products._manifest import PRODUCTS

DOMAIN = assemble_domain(DomainSpec(
    id="fns", collections=COLLECTIONS,
    common={ACCESS.id: ACCESS, "fns.sme.publication": SME_PUBLICATION,
            "fns.1yur.publication": LEGAL_PUBLICATION},
    property_rules=tuple(rule for group in RULES.values() for rule in group.values()),
    record_profiles=tuple(PROFILES.values()),
    indicators=INDICATORS, field_bindings=BINDINGS,
    members=tuple(item for item in MEMBERS.values() if not item.calculation),
    series={record.id: record for record in SERIES},
    calculations={record.id: record for record in CALCULATIONS},
    products={record.id: record for record in PRODUCTS}, errors=_ERRORS))
