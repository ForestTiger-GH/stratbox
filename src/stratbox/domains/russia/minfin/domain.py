"""Explicit fiscal source declarations with independent calculation owners."""
from stratbox.actions.model.domains import DomainSpec
from stratbox.domains.lifecycle import assemble_domain
from stratbox.domains.russia.minfin.routes import COLLECTIONS
from stratbox.domains.russia.minfin.errors._manifest import DEFINITIONS as _ERRORS
from stratbox.domains.russia.minfin.common.access import ACCESS
from stratbox.domains.russia.minfin.series._manifest import SERIES
from stratbox.domains.russia.minfin.statistics.catalog import BINDINGS, INDICATORS, MEMBERS, PROFILES
from stratbox.domains.russia.minfin.calculations._manifest import CALCULATIONS
from stratbox.domains.russia.minfin.products._manifest import PRODUCTS

DOMAIN = assemble_domain(DomainSpec(
    id="minfin", collections=COLLECTIONS, common={ACCESS.id: ACCESS},
    record_profiles=PROFILES, indicators=INDICATORS, members=MEMBERS, field_bindings=BINDINGS,
    series={record.id: record for record in SERIES},
    calculations={record.id: record for record in CALCULATIONS},
    products={record.id: record for record in PRODUCTS}, errors=_ERRORS))
