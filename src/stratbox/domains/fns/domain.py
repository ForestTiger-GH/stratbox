"""The complete static FNS catalog; no registration or assembly side effects."""
from stratbox.actions.model.domains import DomainSpec
from stratbox.domains.fns.errors import DEFINITIONS as _ERRORS
from stratbox.domains.fns.common.access import ACCESS
from stratbox.domains.fns.common.publications import SME_PUBLICATION, LEGAL_PUBLICATION
from stratbox.domains.fns.series.sme import SME
from stratbox.domains.fns.series.legal_entities import LEGAL_ENTITIES
from stratbox.domains.fns.calculations.rules import STOCK_CHANGE, STOCK_SHARE
from stratbox.domains.fns.products.specifications import SME_REGIONAL, LEGAL_ENTITIES_REGIONAL

DOMAIN = DomainSpec(
    id="fns",
    common={ACCESS.id: ACCESS, "fns.sme.publication": SME_PUBLICATION,
            "fns.1yur.publication": LEGAL_PUBLICATION},
    series={SME.id: SME, LEGAL_ENTITIES.id: LEGAL_ENTITIES},
    calculations={STOCK_CHANGE.id: STOCK_CHANGE, STOCK_SHARE.id: STOCK_SHARE},
    products={SME_REGIONAL.id: SME_REGIONAL, LEGAL_ENTITIES_REGIONAL.id: LEGAL_ENTITIES_REGIONAL},
 errors=_ERRORS)


from stratbox.domains.lifecycle import qualify_catalog as _qualify_catalog
from stratbox.domains.fns.common.lifecycle import source_profile as _source_profile

DOMAIN = _qualify_catalog(DOMAIN, _source_profile)
