"""Capabilities used by analytical runs inside a managed space."""
from __future__ import annotations

from typing import Any, Protocol


class CaptureSpace(Protocol):
    store: Any
    _catalog: Any
    routes: Any
    mode: str
    reuse: str

    def capture(self, target, issue, payload, **options): ...
    def network_allowed(self, target): ...


class TaskSelectionError(RuntimeError):
    """Report a withheld product selection together with completed route metrics."""

    def __init__(self, message, metrics):
        super().__init__(message)
        self.metrics = metrics
