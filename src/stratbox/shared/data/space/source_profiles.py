"""Domain-owned interpretation requirements, independent of physical placement."""
from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True, slots=True)
class SourceProfile:
    __semantic_type_id__ = 'space.source_profile'

    family: str
    reader: str | None = 'source-observations.v1'
    table: str = 'observations'
    requires: tuple[str, ...] = ()
    temporal: str = 'publication'
    local_only: bool = False
    calculable: bool = True

    def __post_init__(self):
        if (not self.family or not self.table or self.temporal not in {'publication', 'live_only'}
                or self.reader is not None and (not isinstance(self.reader, str) or not self.reader)
                or type(self.local_only) is not bool or type(self.calculable) is not bool):
            raise ValueError('Invalid source profile')
        if type(self.requires) is not tuple or len(set(self.requires)) != len(self.requires):
            raise ValueError('Invalid interpretation requirements')


def source_profile(route) -> SourceProfile:
    """An extension without a profile only declares placement."""
    return getattr(route, 'profile', None) or SourceProfile('unbound', reader=None, calculable=False)
