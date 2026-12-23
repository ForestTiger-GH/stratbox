"""Portable multi-root intent. Constructing it performs no catalog or storage access."""
from __future__ import annotations

from collections.abc import Mapping
from dataclasses import dataclass, field, replace
from datetime import date, datetime, timezone
from types import MappingProxyType
import re

from stratbox.shared.data.space.occurrences import selector
from .solver import Limits

DELIVERY = frozenset({'operation.delivery.files', 'operation.delivery.zip'})
POSITIONS = frozenset({'originals', 'readables', 'records', 'wiki'})
PORTS = {
    'originals': ('material',),
    'readables': ('publication', 'claim', 'evidence'),
    'records': ('dataset',),
    'aligned': ('dataset', 'assessment', 'applications', 'unresolved', 'gaps'),
    'standardised': ('dataset', 'assessment', 'applications', 'unresolved', 'gaps'),
    'wiki': ('representation', 'assessment'),
}


def _name(value):
    if not isinstance(value, str) or not re.fullmatch(r'[A-Za-z0-9][A-Za-z0-9_.-]{0,127}', value):
        raise ValueError('goals.invalid_identifier')
    return value


def _freeze(value, depth=0):
    if depth > 32:
        raise ValueError('goals.input_depth')
    if isinstance(value, Mapping):
        return MappingProxyType({_name(k): _freeze(v, depth+1) for k, v in value.items()})
    if isinstance(value, (tuple, list)):
        return tuple(_freeze(v, depth+1) for v in value)
    if isinstance(value, (set, frozenset)):
        raise ValueError('goals.ordered_input_required')
    if isinstance(value, (bytearray, memoryview)):
        return bytes(value)
    return value


def _names(values, permitted=None):
    if not isinstance(values, (tuple, list)) or len(values) > 4096:
        raise ValueError('goals.invalid_selection')
    result = tuple(map(_name, values))
    if len(set(result)) != len(result) or permitted is not None and set(result) - permitted:
        raise ValueError('goals.invalid_selection')
    return result


@dataclass(frozen=True, slots=True)
class Ref:
    goal: str
    port: str

    def __post_init__(self):
        _name(self.goal)
        _name(self.port)


@dataclass(frozen=True, slots=True, init=False)
class Members:
    refs: tuple[Ref, ...]

    def __init__(self, *refs):
        if not refs or len(refs) > 4096 or not all(isinstance(ref, Ref) for ref in refs):
            raise ValueError('goals.invalid_members')
        if any(ref.port not in {'material', 'representation', 'group'} for ref in refs):
            raise ValueError('goals.file_port_required')
        object.__setattr__(self, 'refs', tuple(refs))


def references(value):
    if isinstance(value, Ref):
        yield value
    elif isinstance(value, Members):
        yield from value.refs
    elif isinstance(value, Mapping):
        for item in value.values():
            yield from references(item)
    elif isinstance(value, tuple):
        for item in value:
            yield from references(item)


@dataclass(frozen=True, slots=True)
class Goal:
    key: str
    target: str | None = None
    result: str | None = None
    action: str | None = None
    issue: str | date | None = None
    aligned_date: str | date | None = None
    select: tuple[str, ...] | None = None
    profile: str | None = None
    inputs: Mapping = field(default_factory=dict)
    parameters: Mapping = field(default_factory=dict)
    retain: tuple[str, ...] | None = None
    read_from: tuple[str, ...] | None = None
    scope: str | None = None
    regions: tuple[str, ...] | None = None
    table: str | None = None
    periods: tuple[str, ...] = ()
    edition: str | None = None

    def __post_init__(self):
        _name(self.key)
        if bool(self.result) == bool(self.action):
            raise ValueError('goals.single_obligation_required')
        if self.result:
            _name(self.target)
            if self.result not in PORTS:
                raise ValueError('goals.unsupported_result')
        else:
            _name(self.action)
            if self.target is not None:
                _name(self.target)
        if self.table:
            _name(self.table)
        if self.edition is not None and not re.fullmatch('[a-f0-9]{64}', self.edition):
            raise ValueError('goals.invalid_edition')
        if self.periods:
            days = tuple(selector(d) if self.target and self.target.startswith('minfin.')
                         else date.fromisoformat(str(d)).isoformat() for d in self.periods)
            if len(set(days)) != len(days):
                raise ValueError('goals.duplicate_period')
            object.__setattr__(self, 'periods', tuple(sorted(days)))
        if ((self.table or self.periods or self.edition) and self.action
                or (self.table or self.periods) and self.result == 'originals'):
            raise ValueError('goals.invalid_table')
        if self.issue is not None:
            object.__setattr__(self, 'issue', selector(self.issue))
        if self.aligned_date is not None:
            object.__setattr__(self, 'aligned_date', date.fromisoformat(str(self.aligned_date)).isoformat())
        for key in ('inputs', 'parameters'):
            value = getattr(self, key)
            if not isinstance(value, Mapping):
                raise TypeError('goals.mapping_required')
            object.__setattr__(self, key, _freeze(value))
        if self.select is not None:
            if not self.select:
                raise ValueError('goals.empty_selection')
            object.__setattr__(self, 'select', _names(self.select))
        if self.regions is not None:
            if not self.regions or self.action or self.result == 'originals':
                raise ValueError('goals.invalid_regions')
            if self.table:
                # A worksheet region can be the exact source label, including Unicode
                # and internal spaces. Keep identifier rules for commands and columns.
                labels = self.regions
                if (not isinstance(labels, (tuple, list)) or len(labels) > 4096
                        or any(type(label) is not str or not label.strip() or len(label) > 512
                               or re.search(r'[\x00-\x1f\x7f]', label) for label in labels)
                        or len(set(labels)) != len(labels)):
                    raise ValueError('goals.invalid_regions')
            else:
                labels = _names(self.regions)
            object.__setattr__(self, 'regions', tuple(sorted(labels)))
        if self.retain is not None:
            object.__setattr__(self, 'retain', _names(self.retain, POSITIONS))
        if self.read_from is not None:
            object.__setattr__(self, 'read_from', _names(self.read_from, POSITIONS | {'external'}))
        if self.scope and self.result != 'wiki':
            raise ValueError('goals.product_scope_required')
        if self.action and (self.retain or self.select or self.profile or self.issue or self.aligned_date):
            raise ValueError('goals.explicit_action_uses_inputs_and_parameters')
        if self.action in DELIVERY and set(self.inputs) != {'selection'}:
            raise ValueError('goals.delivery_selection_required')
        if any(references(self.parameters)):
            raise ValueError('goals.use_input_ports')


@dataclass(frozen=True, slots=True)
class Request:
    goals: tuple[Goal, ...]
    network: str = 'offline'
    read_from: tuple[str, ...] = ('records', 'originals', 'external')
    retain: tuple[str, ...] = ()
    forbid: tuple[str, ...] = ()
    known_at: datetime | str | None = None
    limits: Limits = Limits()
    window: int = 16

    def __post_init__(self):
        if self.network not in {'offline', 'registered', 'cbr'}:
            raise ValueError('goals.invalid_network')
        if not isinstance(self.limits, Limits) or type(self.window) is not int or not 1 <= self.window <= 256:
            raise ValueError('goals.invalid_budget')
        if self.known_at is not None:
            cut = datetime.fromisoformat(str(self.known_at).replace('Z', '+00:00'))
            if cut.tzinfo is None:
                raise ValueError('goals.timezone_required')
            object.__setattr__(self, 'known_at', cut.astimezone(timezone.utc))
        object.__setattr__(self, 'read_from', _names(self.read_from, POSITIONS | {'external'}))
        object.__setattr__(self, 'retain', _names(self.retain, POSITIONS))
        object.__setattr__(self, 'forbid', _names(self.forbid, POSITIONS))
        if not isinstance(self.goals, (tuple, list)) or not self.goals:
            raise ValueError('goals.nonempty_request_required')
        if len(self.goals) > self.limits.requirements:
            raise ValueError('goals.budget_exhausted')
        normal = []
        for goal in self.goals:
            if not isinstance(goal, Goal):
                raise TypeError('goals.goal_required')
            reads = self.read_from if goal.read_from is None else goal.read_from
            if set(reads) - set(self.read_from):
                raise ValueError('goals.read_outside_policy')
            retain = (goal.retain if goal.retain is not None else
                      () if goal.action else self.retain)
            if set(retain).intersection(self.forbid):
                raise ValueError('space.retention_conflict')
            normal.append(replace(goal, retain=retain, read_from=reads))
        object.__setattr__(self, 'goals', tuple(normal))
        ordered(self)


def ordered(request):
    """Stable dependency order preserving occurrence order in the public request."""
    goals = {goal.key: goal for goal in request.goals}
    if len(goals) != len(request.goals):
        raise ValueError('goals.duplicate_key')
    result, visiting, heights = [], set(), {}
    edges = 0

    def visit(goal, depth):
        nonlocal edges
        if goal.key in visiting:
            raise ValueError('goals.cycle')
        if depth > request.limits.depth:
            raise ValueError('goals.budget_exhausted')
        if goal.key not in heights:
            visiting.add(goal.key)
            height = 1
            for ref in references(goal.inputs):
                edges += 1
                if edges > request.limits.joins:
                    raise ValueError('goals.budget_exhausted')
                parent = goals.get(ref.goal)
                if parent is None:
                    raise ValueError('goals.unknown_reference')
                ports = PORTS.get(parent.result)
                if ports and ref.port not in ports and not (
                        ref.port == 'group' and parent.retain):
                    raise ValueError('goals.unknown_port')
                if parent.action in DELIVERY and ref.port != 'offer':
                    raise ValueError('goals.unknown_port')
                height = max(height, 1 + visit(parent, depth+1))
            visiting.remove(goal.key)
            heights[goal.key] = height
            result.append(goal)
        if depth + heights[goal.key] - 1 > request.limits.depth:
            raise ValueError('goals.budget_exhausted')
        return heights[goal.key]

    for goal in request.goals:
        visit(goal, 1)
    return tuple(result)
