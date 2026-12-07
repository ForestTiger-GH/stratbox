"""Detached views of execution state and the public handle projection."""

from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True, slots=True)
class TaskStateSnapshot:
    task_id: str
    scope_id: str
    parent_task_id: str | None
    kind: str
    required: bool
    origin: str
    command_id: str | None
    action_stage: str | None
    stage: str
    outcome: str | None
    cancel_requested: bool
    execution_mode: str | None
    physical_id: str | None
    physical_outcome: str | None
    wait_ticket: int | None
    diagnostic_refs: tuple[str, ...]


@dataclass(frozen=True, slots=True)
class RunStateSnapshot:
    run_id: str
    action_id: str | None
    intent_id: str | None
    plan_identity: str | None
    catalog_identity: str | None
    binding_id: str | None
    phase: str
    outcome: str | None
    cancel_requested: bool
    root_ids: tuple[str, ...]
    revision: int
    tasks: tuple[TaskStateSnapshot, ...]
    scope_ids: tuple[str, ...]
    scopes: tuple[tuple[str, str], ...]
    resources: tuple[tuple[str, int | float], ...]
    failure_refs: tuple[str, ...]
    scope_failure_refs: tuple[tuple[str, tuple[str, ...]], ...]

    def as_dict(self) -> dict:
        return {
            'run_id': self.run_id,
            'tasks': {task.task_id: task.stage for task in self.tasks},
            'scopes': dict(self.scopes),
            'done': self.phase == 'finished',
            'action_id': self.action_id,
            'intent_id': self.intent_id,
            'plan_identity': self.plan_identity,
            'catalog_identity': self.catalog_identity,
            'binding_id': self.binding_id,
            'resources': dict(self.resources),
            'waiting_tickets': {task.task_id: task.wait_ticket for task in self.tasks
                                if task.wait_ticket is not None},
        }
