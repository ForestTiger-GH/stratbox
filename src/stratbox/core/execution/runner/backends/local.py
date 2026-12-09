"""Run trusted Python command methods in the current process."""
from collections.abc import Mapping

from stratbox.core.execution.context import CommandContext
from stratbox.core.execution.runner.methods import PythonMethod


class LocalPythonBackend:
    def execute(
        self,
        method: PythonMethod,
        inputs: Mapping[str, object],
        settings: object,
        context: CommandContext,
    ) -> object:
        return method(inputs, settings, context)
