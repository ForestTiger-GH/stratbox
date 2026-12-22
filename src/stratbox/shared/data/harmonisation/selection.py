"""Finite statistical selectors shared by source planning and post-parse use."""
from collections.abc import Mapping
from dataclasses import dataclass, field
from datetime import date

from stratbox.shared.data.codecs.identity import fingerprint
from stratbox.shared.data.datasets.coverage import identifiers
from stratbox.shared.data.harmonisation.proof import reference_map
from stratbox.shared.errors import StratboxValueError


@dataclass(frozen=True, slots=True)
class StatisticalSelection:
    """One explicit native or indicator selection, with separate control needs."""
    __semantic_type_id__ = 'statistics.selection'
    indicators: tuple[str, ...] = ()
    roles: tuple[str, ...] = ()
    dimensions: Mapping[str, str] = field(default_factory=dict)
    as_of: date | None = None
    properties: tuple[str, ...] = ()
    controls: tuple[str, ...] = ()
    languages: tuple[str, ...] = ()
    use: str = 'source'

    def __post_init__(self):
        for name in ('indicators', 'roles', 'properties', 'controls', 'languages'):
            object.__setattr__(self, name, tuple(sorted(identifiers(getattr(self, name)))))
        identifiers((self.use,))
        object.__setattr__(self, 'dimensions', reference_map(self.dimensions))
        if (not self.indicators and not self.roles or self.as_of is not None and type(self.as_of) is not date
                or set(self.languages) - {'ru', 'en'}):
            raise StratboxValueError('statistics.invalid_selection')

    @property
    def identity(self):
        return fingerprint(self)
