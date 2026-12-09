"""Synchronous boundary for invoking a bound command method."""
from collections.abc import Mapping
from typing import Protocol

from stratbox.core.execution.context import CommandContext
from stratbox.core.execution.runner.methods import PythonMethod


class ExecutionBackend(Protocol):
    def execute(
        self,
        method: PythonMethod,
        inputs: Mapping[str, object],
        settings: object,
        context: CommandContext,
    ) -> object:
        """Return the method's raw answer on the calling worker."""
        ...
