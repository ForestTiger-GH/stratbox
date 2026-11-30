"""Explicit bounded maintenance of a derived normalized projection."""
from dataclasses import dataclass

from stratbox.shared.errors import StratboxValueError


@dataclass(frozen=True, slots=True)
class SourceStateRetention:
    """Current pointers and external accepted-use roots protect the same AV."""
    through: int
    disposition: str = 'archive'
    limit: int = 1000
    retire_persistent: bool = False
    protected_accepted_ids: tuple[str, ...] = ()
    retire_current_accepted_ids: tuple[str, ...] = ()

    def __post_init__(self):
        if (type(self.through) is not int or self.through < 0
                or self.disposition not in {'archive', 'discard'}
                or type(self.limit) is not int or not 1 <= self.limit <= 10000
                or type(self.retire_persistent) is not bool):
            raise StratboxValueError('source_state.retention_invalid')
        protected, retired = tuple(self.protected_accepted_ids), tuple(self.retire_current_accepted_ids)
        if (len(protected) + len(retired) > 10000
                or any(not isinstance(value, str) or not value for value in (*protected, *retired))):
            raise StratboxValueError('source_state.retention_pins_invalid')
        object.__setattr__(self, 'protected_accepted_ids', tuple(dict.fromkeys(protected)))
        object.__setattr__(self, 'retire_current_accepted_ids', tuple(dict.fromkeys(retired)))


@dataclass(frozen=True, slots=True)
class SourceStateMaintenance:
    stream_id: str
    through: int
    disposition: str
    records: int = 0
    source_links: int = 0
    representations: int = 0
    coordinates: int = 0
    has_more: bool = False
    history_retained_after: int = 0
    retired_current: int = 0
