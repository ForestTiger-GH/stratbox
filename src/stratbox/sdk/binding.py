"""Neutral host admission. A named object is never a directory."""
from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path
from typing import Callable


@dataclass(frozen=True, slots=True)
class RootRequest:
    """A resolver receives intent only. The host owns the location and rights."""
    task: str
    action: str
    run_id: str | None = None

    def __post_init__(self):
        if (type(self.task) is not str or self.run_id is not None and (
                type(self.run_id) is not str or not self.run_id or self.run_id != self.run_id.strip())):
            raise ValueError("binding.invalid_request")
        if self.action == "run" and self.run_id is not None:
            raise ValueError("binding.unexpected_run")
        if self.action not in {"preview", "run", "open", "resume"}:
            raise ValueError("binding.invalid_action")
        if self.action in {"open", "resume"} and not self.run_id:
            raise ValueError("binding.missing_run")


@dataclass(frozen=True, slots=True)
class ObjectGrant:
    """Capability view for an application-owned channel. No file path implied."""
    resource_id: str
    revision: str
    principal: str = field(repr=False)
    operations: frozenset[str]
    limits: tuple[tuple[str, int], ...]
    current: Callable[[], tuple[str, str, str]] = field(repr=False, compare=False)

    def __post_init__(self):
        if (any(type(value) is not str or not value.strip() for value in
                (self.resource_id, self.revision, self.principal)) or not callable(self.current)):
            raise ValueError("binding.missing_identity")
        operations = frozenset(self.operations)
        limits = tuple((key, limit) for key, limit in self.limits)
        if (not operations <= {"read", "replace", "export", "reconcile"}
                or len(limits) != len(operations) or set(dict(limits)) != operations
                or any(type(limit) is not int or limit < 0 for key, limit in limits)):
            raise ValueError("binding.invalid_limits")
        object.__setattr__(self, "operations", operations)
        object.__setattr__(self, "limits", limits)

    def require(self, operation: str, *, size: int = 0):
        if not all((self.resource_id, self.revision, self.principal)):
            raise PermissionError("binding.missing_identity")
        if self.current() != (self.resource_id, self.revision, self.principal):
            raise PermissionError("binding.changed")
        if operation not in {"read", "replace", "export", "reconcile"} or operation not in self.operations:
            raise PermissionError("binding.operation_denied")
        if type(size) is not int or size < 0 or size > dict(self.limits).get(operation, 0):
            raise ValueError("binding.size_limit")


def bind_local(path, *, check=None):
    """Admit an existing local directory, optionally under a live host grant."""
    from stratbox.sdk.space.location import HostRoot
    if not isinstance(path, (str, Path)) or not Path(path).is_absolute():
        raise ValueError("directory.absolute_root_required")
    root = HostRoot(Path(path), check=check)
    root.revalidate()
    return root
