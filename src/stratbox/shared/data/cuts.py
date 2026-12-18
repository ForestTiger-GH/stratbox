"""Bounded positions in a retained evidence stream."""
from __future__ import annotations

from dataclasses import dataclass

from stratbox.shared.errors import StratboxValueError


def _text(value, maximum=512):
    return isinstance(value, str) and 0 < len(value) <= maximum


@dataclass(frozen=True, slots=True)
class KnowledgeCut:
    __semantic_type_id__ = 'data.knowledge_cut'
    stream_id: str
    sequence: int
    generation: int
    retained_floor: int = 0

    def __post_init__(self):
        if (not _text(self.stream_id) or any(type(v) is not int or v < 0 for v in
                (self.sequence, self.generation, self.retained_floor)) or self.retained_floor > self.sequence):
            raise StratboxValueError('evidence.query_invalid')
