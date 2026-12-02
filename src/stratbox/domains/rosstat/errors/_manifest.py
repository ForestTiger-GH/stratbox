"""Finite canonical error definitions; registration has no side effects."""
from stratbox.domains.rosstat.errors.kep2 import DEFINITIONS as _KEP2
from stratbox.domains.rosstat.errors.materials import DEFINITIONS as _MATERIALS
from stratbox.domains.rosstat.errors.publications import DEFINITIONS as _PUBLICATIONS
from stratbox.domains.rosstat.errors.observations import DEFINITIONS as _OBSERVATIONS
from stratbox.domains.rosstat.errors.documents import DEFINITIONS as _DOCUMENTS
from stratbox.domains.rosstat.errors.population import DEFINITIONS as _POPULATION
from stratbox.domains.rosstat.errors.regional_industry import DEFINITIONS as _REGIONAL_INDUSTRY

DEFINITIONS = (
    *_KEP2,
    *_MATERIALS,
    *_PUBLICATIONS,
    *_OBSERVATIONS,
    *_DOCUMENTS,
    *_POPULATION,
    *_REGIONAL_INDUSTRY,
)
