"""Storage records for physical generations and indexed completions."""
from __future__ import annotations

from collections.abc import Mapping
from concurrent.futures import Future
from dataclasses import dataclass, field
from typing import TYPE_CHECKING, Literal

from stratbox.core.execution.contracts import InvocationCompletion
from stratbox.shared.data.state_evidence import AuthorityQuery

if TYPE_CHECKING:
    from stratbox.core.execution.activity import _ActivityCounter
    from stratbox.core.execution.state.run import RunState


ConsumerKey = tuple[str, str]


@dataclass(frozen=True, slots=True)
class WorkObservation:
    completion: InvocationCompletion | None
    error: BaseException | None
    authority_queries: Mapping[str, AuthorityQuery]
    persistent_authority_read: bool
    invocation_started: bool


@dataclass(slots=True)
class _Generation:
    generation_id: str
    work_key: str | None
    completed_eligible: bool
    state: str = 'reserved'
    future: Future | None = None
    claims: dict[str, int] = field(default_factory=dict)
    handoff_confirmed: bool = False
    producer: ConsumerKey | None = None
    invocation_state: Literal['not_started', 'running', 'finished'] = 'not_started'
    demand_interrupted: bool = False
    consumers: set[ConsumerKey] = field(default_factory=set)
    demands: dict[ConsumerKey, RunState] = field(default_factory=dict)
    authority_queries: dict[str, AuthorityQuery] = field(default_factory=dict)
    persistent_authority_read: bool = False
    observation: WorkObservation | None = None
    activity: _ActivityCounter | None = None
    activity_command: str | None = None
    activity_runs: set[str] = field(default_factory=set)


@dataclass(slots=True)
class _CacheEntry:
    work_key: str
    completion: InvocationCompletion
    size: int
    owner: str
    indexed: bool = True
    uses: int = 0
