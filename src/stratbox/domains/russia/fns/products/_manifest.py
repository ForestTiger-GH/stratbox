"""Finite direct declarations; catalog assembly performs no discovery."""
from stratbox.domains.russia.fns.products.sme_regional import SME_REGIONAL
from stratbox.domains.russia.fns.products.legal_entities_regional import LEGAL_ENTITIES_REGIONAL

PRODUCTS = (
    SME_REGIONAL,
    LEGAL_ENTITIES_REGIONAL,
)
