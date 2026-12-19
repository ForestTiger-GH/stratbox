"""Finite alternative search over an immutable, request-local requirement graph.

Prerequisites in one choice are conjunctive. Choices of one need are disjunctive.
All costs count the union of physical work. Facts with the same name must agree.
No filesystem, network, clock acquisition or mutable catalog is consulted here.
"""
from __future__ import annotations

from dataclasses import dataclass
from itertools import product


@dataclass(frozen=True, slots=True)
class Limits:
    depth: int = 32
    requirements: int = 4096
    alternatives: int = 32
    joins: int = 50000

    def __post_init__(self):
        for value, maximum in zip((self.depth, self.requirements, self.alternatives, self.joins),
                                  (64, 16384, 256, 200000)):
            if type(value) is not int or not 1 <= value <= maximum:
                raise ValueError('space.invalid_budget')


@dataclass(frozen=True, order=True, slots=True)
class Work:
    key: str
    effects: int = 0
    requests: int = 0
    size: int = 0
    decodes: int = 0
    writes: int = 0

    def __post_init__(self):
        if not self.key or any(type(n) is not int or n < 0 for n in self.cost):
            raise ValueError('space.invalid_work')

    @property
    def cost(self):
        return self.effects, self.requests, self.size, self.decodes, self.writes


@dataclass(frozen=True, slots=True)
class Choice:
    case: str
    requires: tuple[str, ...] = ()
    facts: tuple[tuple[str, str], ...] = ()
    work: tuple[Work, ...] = ()
    rejection: str = ''
    pending: tuple[str, ...] = ()
    priority: int = 0

    def __post_init__(self):
        if (not self.case or type(self.priority) is not int or self.priority < 0
                or len(dict(self.facts)) != len(self.facts)
                or any(not isinstance(value, tuple) for value in (self.requires, self.facts, self.work, self.pending))):
            raise ValueError('space.invalid_choice')


@dataclass(frozen=True, slots=True)
class Binding:
    steps: tuple[tuple[str, str], ...]
    facts: tuple[tuple[str, str], ...]
    work: tuple[Work, ...]
    pending: tuple[str, ...]
    priority: int = 0

    @property
    def rank(self):
        cost = tuple(sum(item.cost[index] for item in self.work) for index in range(5))
        return self.priority, cost, self.steps


@dataclass(frozen=True, slots=True)
class Answer:
    status: str
    binding: Binding | None
    rejected: tuple
    joins: int
    residual: tuple = ()


def _merge(need, option, parts):
    facts = dict(option.facts)
    cases = {}
    work = {item.key: item for item in option.work}
    checks = dict.fromkeys(option.pending)
    priority = option.priority
    for part in parts:
        for name, value in part.facts:
            if facts.setdefault(name, value) != value:
                return None
        for name, case in part.steps:
            if cases.setdefault(name, case) != case:
                return None
        for item in part.work:
            if work.setdefault(item.key, item) != item:
                return None
        checks.update(dict.fromkeys(part.pending))
        priority = max(priority, part.priority)
    cases[need] = option.case
    return Binding(tuple(cases.items()), tuple(sorted(facts.items())), tuple(sorted(work.values())),
                   tuple(checks), priority)


def solve(root, graph, *, limits=Limits()):
    """Search one connected component. Never return an executable truncated answer."""
    seen, memo, rejected = set(), {}, []
    joins = 0

    def reject(key, case, reason):
        if len(rejected) < 128:
            rejected.append((key, case, reason))

    def exhausted(counter, key):
        reject(key, '', counter)
        return Answer('budget_exhausted', None, tuple(rejected), joins, (key, counter))

    # Each frame owns an independent path. A cyclic branch does not poison a
    # sibling route. Only fully explored, path-independent frontiers are memoized.
    stack = [('visit', root, ())]
    answers = []
    while stack:
        event, key, path = stack.pop()
        if event == 'visit':
            if key in path:
                reject(key, '', 'cycle')
                answers.append(((), False))
                continue
            if key in memo:
                answers.append((memo[key], True))
                continue
            if len(path) >= limits.depth:
                return exhausted('depth', key)
            seen.add(key)
            if len(seen) > limits.requirements:
                return exhausted('requirements', key)
            choices = graph.get(key, ())
            if not choices:
                reject(key, '', 'missing')
            if len(choices) > limits.alternatives:
                return exhausted('alternatives', key)
            dependencies = {}
            for option in choices:
                joins += 1
                if joins > limits.joins:
                    return exhausted('joins', key)
                if option.rejection:
                    reject(key, option.case, option.rejection)
                else:
                    dependencies.update(dict.fromkeys(option.requires))
                    if len(dependencies) > limits.requirements:
                        return exhausted('requirements', key)
            stack.append((tuple(dependencies), key, path))
            stack.extend(('visit', child, path + (key,)) for child in reversed(dependencies))
            continue
        parts = {child: answers.pop() for child in reversed(event)}
        independent = all(done for _, done in parts.values())
        frontier = {}
        for option in graph.get(key, ()):
            if option.rejection:
                continue
            choices = [parts[child][0] for child in dict.fromkeys(option.requires)]
            if not all(choices):
                reject(key, option.case, 'blocked_prerequisite')
                continue
            for combination in product(*choices):
                joins += 1
                if joins > limits.joins:
                    return exhausted('joins', key)
                value = _merge(key, option, combination)
                if value is None:
                    reject(key, option.case, 'incompatible_evidence')
                    continue
                frontier[value] = None
                if len(frontier) > limits.alternatives:
                    return exhausted('alternatives', key)
        values = tuple(sorted(frontier, key=lambda proposal: proposal.rank))
        if independent:
            memo[key] = values
        answers.append((values, independent))
    values, _ = answers.pop()
    if not values:
        reasons = {reason for _, _, reason in rejected}
        reason = next((name for name in ('conflict', 'incompatible_evidence', 'policy_blocked',
            'unavailable_provider', 'unsupported', 'unusable', 'missing', 'cycle') if name in reasons), 'missing')
        return Answer(reason, None, tuple(rejected), joins, (root,))
    # Scientific identities are resolved by the domain before work costs.
    best = values[0]
    peers = {value.facts for value in values if value.priority == best.priority}
    if len(peers) > 1:
        reject(root, '', 'ambiguous_identity')
        return Answer('conflict', None, tuple(rejected), joins, (root,))
    return Answer('pending' if best.pending else 'ready', best, tuple(rejected), joins)
