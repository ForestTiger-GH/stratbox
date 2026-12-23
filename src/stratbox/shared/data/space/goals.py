"""Immutable request identities, independent of SDK sessions and physical locations."""
from __future__ import annotations

from dataclasses import dataclass, field
from datetime import date

_SOURCE = frozenset(('originals', 'readables', 'technical', 'records', 'wiki'))


def _names(values):
    if (not isinstance(values, tuple) or len(values) > 10000
            or not all(type(name) is str and 0 < len(name) <= 256 for name in values)
            or len(set(values)) != len(values)):
        raise ValueError('space.invalid_selection')


@dataclass(frozen=True, slots=True)
class ScopeSpec:
    __semantic_type_id__ = 'space.scope'
    issues: tuple[str, ...] = ()
    asset_id: str | None = None
    selection: str = 'strict'
    known_at: date | str | None = None
    published_by: date | str | None = None
    pinned: str | None = None

    def __post_init__(self):
        _names(self.issues)
        if self.selection not in ('strict', 'preferred_family', 'all_channels'):
            raise ValueError('space.invalid_selection')
        for item in (self.asset_id, self.pinned):
            if item is not None and (not isinstance(item, str) or not item):
                raise ValueError('space.invalid_scope')
        if any(value is not None and not isinstance(value, (date, str))
               for value in (self.known_at, self.published_by)):
            raise ValueError('space.invalid_cutoff')
        if self.pinned and (self.known_at is not None or self.published_by is not None):
            raise ValueError('space.pinned_selection_immutable')


@dataclass(frozen=True, slots=True)
class GoalSpec:
    __semantic_type_id__ = 'space.goal'
    goal_id: str
    target: str
    output: str
    scope: ScopeSpec = field(default_factory=ScopeSpec)
    operation: str | None = None
    case: str | None = None
    select: tuple[str, ...] = ()
    retain: tuple[str, ...] = ()
    use: str = 'source'

    def __post_init__(self):
        for name in (self.goal_id, self.target, self.output, self.use):
            _names((name,))
        _names(self.select)
        _names(self.retain)
        if self.output not in _SOURCE | {'universe', 'value'} or set(self.retain) - _SOURCE:
            raise ValueError('space.invalid_goal_role')
        if not isinstance(self.scope, ScopeSpec):
            raise ValueError('space.invalid_scope')
        for value in (self.operation, self.case):
            if value is not None:
                _names((value,))


@dataclass(frozen=True, slots=True)
class RunPolicy:
    __semantic_type_id__ = 'space.run_policy'
    mode: str
    network: str
    reuse: str
    execution: str = 'allow_reuse'
    coverage: str = 'complete'
    forbid: tuple[str, ...] = ()
    restore: bool = True

    def __post_init__(self):
        _names(self.forbid)
        if (self.mode not in ('offline', 'update', 'rebuild', 'refresh')
                or self.network not in ('offline', 'registered', 'cbr')
                or self.reuse not in ('missing', 'validate')
                or self.execution not in ('allow_reuse', 'required')
                or self.coverage not in ('complete', 'partial')
                or set(self.forbid) - _SOURCE or type(self.restore) is not bool):
            raise ValueError('space.invalid_policy')
