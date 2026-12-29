"""Finite canonical error definitions; registration has no side effects."""
from stratbox.domains.russia.frank_rg.errors.layouts import DEFINITIONS as _LAYOUTS
from stratbox.domains.russia.frank_rg.errors.publications import DEFINITIONS as _PUBLICATIONS
from stratbox.domains.russia.frank_rg.errors.observations import DEFINITIONS as _OBSERVATIONS
from stratbox.domains.russia.frank_rg.errors.identification import DEFINITIONS as _IDENTIFICATION

DEFINITIONS = (
    *_LAYOUTS,
    *_PUBLICATIONS,
    *_OBSERVATIONS,
    *_IDENTIFICATION,
)
