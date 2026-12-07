"""Pure graph expressions and retained scope origin metadata."""
from __future__ import annotations
from dataclasses import fields, is_dataclass
from typing import Mapping
from stratbox.shared.errors.failures import ExecutionFailure

from stratbox.core.execution.state.task import spec_origin as task_origin


def scope_origin(run,scope):
    # Origin describes all work owned by the scope, including optional
    # work and nested composites; completion obligations are a different set.
    tasks = [task.descriptor for task in run.tasks.values() if task.spec.scope_id == scope.scope_id
        or task.spec.scope_id.startswith(scope.scope_id + '/')]
    return "notification" if tasks and all(task.origin == "notification" for task in tasks) else "data"


def graph_member(value, part):
    """Select a mapping field or one canonical nonnegative sequence ordinal."""
    if isinstance(value, Mapping):
        return value[part]
    if (isinstance(value, (tuple, list)) and part.isascii() and part.isdecimal()
            and len(part) <= len(str(len(value)))):
        index = int(part)
        if str(index) == part and index < len(value):
            return value[index]
    raise ExecutionFailure("value.field_projection_required")


def resolve(run, value):
    if hasattr(value, "task_id") and hasattr(value, "port"):
        resolved = run.tasks[value.task_id].outputs[value.port]
        for part in getattr(value, "path", "").split(".") if getattr(value, "path", "") else ():
            if isinstance(resolved, (Mapping, tuple, list)): resolved = graph_member(resolved, part)
            elif is_dataclass(resolved) and part in {item.name for item in fields(resolved)}:
                resolved = object.__getattribute__(resolved, part)
            else: raise ExecutionFailure("value.field_projection_required")
        return resolved
    if isinstance(value, Mapping):
        return {key: resolve(run, item) for key, item in value.items()}
    if isinstance(value, tuple):
        return tuple(resolve(run, item) for item in value)
    if isinstance(value, list):
        return [resolve(run, item) for item in value]
    return value


def condition_matches(run, condition):
    if condition is None: return True
    for clause in condition if isinstance(condition, tuple) else (condition,):
        value = resolve(run, clause.value)
        for part in clause.path.split(".") if clause.path else ():
            value = value[part] if isinstance(value, Mapping) else getattr(value, part)
        if value != clause.equals: return False
    return True


