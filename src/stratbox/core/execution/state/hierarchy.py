"""Authored scope links and registered task occurrences for bounded progress."""

from __future__ import annotations

from dataclasses import dataclass

from .snapshots import CommandWorkload
from .transitions import is_terminal
from .workload import EXPANSION_KINDS, _COMMAND_BUCKET, _Counter


@dataclass(frozen=True, slots=True)
class _ScopeRow:
    scope_id: str
    parent_id: str | None
    kind: str
    action_id: str | None
    required: bool
    task_id: str | None
    prepared: bool


@dataclass(frozen=True, slots=True)
class ScopeProgressInput:
    scope_id: str
    parent_id: str | None
    kind: str
    action_id: str | None
    required: bool
    task_id: str | None
    task_state: str | None
    children_known: int
    open_horizon: bool
    phase: str
    confirmed_outcome: str | None
    workload: CommandWorkload


class ScopeHierarchy:
    def __init__(self):
        self._nodes = {}
        self._children = {}

    def _add(self, node):
        self._nodes[node.scope_id] = node
        self._children.setdefault(node.parent_id, []).append(node.scope_id)

    def register(self, scopes, tasks):
        for scope in scopes:
            kind = getattr(scope, 'kind', 'scope')
            task_id = next(iter(scope.required_tasks), scope.scope_id) if kind == 'command' else None
            self._add(_ScopeRow(scope.scope_id, getattr(scope, 'parent_id', None), kind,
                                getattr(scope, 'action_id', None), getattr(scope, 'required', True),
                                task_id, True))
        for task in tasks.values():
            item = task.descriptor
            if item.task_id in self._nodes:
                continue
            parent_id = item.scope_id if item.scope_id in self._nodes else item.parent_task_id
            self._add(_ScopeRow(item.task_id, parent_id, item.kind, item.command_id, item.required,
                                item.task_id, False))

    def capture(self, run, workload, parent_id, offset, limit):
        ordered = self._children.get(parent_id, ())
        selected = ordered[offset:offset + limit]
        rows = []
        for key in selected:
            node = self._nodes[key]
            task = run.tasks.get(node.task_id)
            task_state = task.state if task is not None else None
            command = node.kind == 'command'
            if command and task_state is not None:
                counts = _Counter(**{_COMMAND_BUCKET[task_state]: 1}).snapshot()
                horizon = False
            else:
                counts, horizon = workload.scope_summary(key, expansion=node.kind in EXPANSION_KINDS)
            confirmed = run.scopes.get(key)
            if not node.prepared and task_state is not None and is_terminal(task_state):
                confirmed = task_state
            if task_state is not None:
                phase = task_state if not is_terminal(task_state) else 'settled'
            elif confirmed is not None:
                phase = 'settled'
            elif run.finishing or counts.active or counts.settled:
                phase = 'awaiting_scope_acceptance' if not (counts.pending or counts.active or horizon) else 'active'
            else:
                phase = 'pending'
            rows.append(ScopeProgressInput(node.scope_id, node.parent_id, node.kind, node.action_id, node.required,
                node.task_id, task_state, len(self._children.get(key, ())), horizon, phase, confirmed, counts))
        stop = offset + len(selected)
        return tuple(rows), stop if stop < len(ordered) else None
