"""Physical generations and independent logical demands."""
from __future__ import annotations
from concurrent.futures import Future
from dataclasses import dataclass, field
from threading import Event


@dataclass
class _WorkGeneration:
    generation_id: str
    work_key: str | None
    demands: dict
    future: Future | None = None
    state: str = 'running'
    cancel: Event = field(default_factory=Event)
    consumers: set = field(default_factory=set)
    authority_queries: dict = field(default_factory=dict)
    persistent_authority_read: bool = False
    joinable: bool = True

