"""Finite canonical error definitions; registration has no side effects."""
from stratbox.domains.fns.errors.legal_entities import DEFINITIONS as _LEGAL_ENTITIES
from stratbox.domains.fns.errors.publications import DEFINITIONS as _PUBLICATIONS
from stratbox.domains.fns.errors.observations import DEFINITIONS as _OBSERVATIONS
from stratbox.domains.fns.errors.sme import DEFINITIONS as _SME

DEFINITIONS = (
    *_LEGAL_ENTITIES,
    *_PUBLICATIONS,
    *_OBSERVATIONS,
    *_SME,
)
