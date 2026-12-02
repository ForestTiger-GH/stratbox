"""Finite direct declarations; catalog assembly performs no discovery."""
from stratbox.domains.fns.series.sme import SME
from stratbox.domains.fns.series.legal_entities import LEGAL_ENTITIES

SERIES = (
    SME,
    LEGAL_ENTITIES,
)
