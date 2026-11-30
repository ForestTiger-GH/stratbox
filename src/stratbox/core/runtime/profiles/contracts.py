"""Immutable local operating limits."""
from dataclasses import dataclass, field
from stratbox.shared.errors import StratboxValueError

@dataclass(frozen=True, slots=True)
class PersistentLimits:
    min_free_bytes: int = 64 * 1024**2
    projection_reserve_records: int = 100
    projection_reserve_bytes: int = 4 * 1024**2
    source_state: dict = field(default_factory=dict)
    effects: dict = field(default_factory=dict)
    notifications: dict = field(default_factory=dict)
    journal: dict = field(default_factory=dict)

    def __post_init__(self):
        from types import MappingProxyType
        for name in ('min_free_bytes', 'projection_reserve_records', 'projection_reserve_bytes'):
            if type(getattr(self, name)) is not int or getattr(self, name) < 0:
                raise StratboxValueError('profile.reserve_invalid')
        for name in ('source_state', 'effects', 'notifications', 'journal'):
            object.__setattr__(self, name, MappingProxyType(dict(getattr(self, name))))

