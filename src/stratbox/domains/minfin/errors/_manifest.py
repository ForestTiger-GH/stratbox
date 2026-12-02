"""Finite canonical error definitions; registration has no side effects."""
from stratbox.domains.minfin.errors.calculations import DEFINITIONS as _CALCULATIONS
from stratbox.domains.minfin.errors.publications import DEFINITIONS as _PUBLICATIONS
from stratbox.domains.minfin.errors.fiscal_tables import DEFINITIONS as _FISCAL_TABLES
from stratbox.domains.minfin.errors.documents import DEFINITIONS as _DOCUMENTS

DEFINITIONS = (
    *_CALCULATIONS,
    *_PUBLICATIONS,
    *_FISCAL_TABLES,
    *_DOCUMENTS,
)
