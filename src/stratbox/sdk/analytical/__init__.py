"""Public analytical entry points. Load the workspace only for a standalone run."""
from stratbox.sdk.analytical.execution.progress import AnalyticalProgressSnapshot, AnalyticalTaskHandle
from stratbox.sdk.analytical.results import AnalyticalResult

__all__ = ('AnalyticalProgressSnapshot', 'AnalyticalResult', 'AnalyticalTaskHandle', 'AnalyticalWorkspace')


def __getattr__(name):
    if name == 'AnalyticalWorkspace':
        from stratbox.sdk.analytical.workspace import AnalyticalWorkspace
        return AnalyticalWorkspace
    raise AttributeError(name)
