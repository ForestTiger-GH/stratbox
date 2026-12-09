"""Direct command execution, owned values and explicit failure contracts."""
from stratbox.core.observability.diagnostics import Diagnostic
from stratbox.shared.errors.failures import OperationFailure
from stratbox.core.execution.service import ExecutionService
from stratbox.core.execution.results import RunResult, RunHandle
from stratbox.core.execution.progress import ProgressCounts, ProgressRow, ProgressSnapshot
from stratbox.core.execution.work_accounting import (
    SessionWorkAccountingSnapshot, WorkAccountingCounts, WorkAccountingRow, WorkAccountingSnapshot,
    WorkPhase, WorkPhases, WorkPhaseTotals, WorkTimingDetail,
)
from stratbox.core.execution.context import CommandContext
from stratbox.core.execution.contracts import ExecutionSettings, CommandCompletion
from stratbox.core.execution.state.snapshots import WorkloadSnapshot

__all__ = (
    "Diagnostic", "OperationFailure", "ExecutionService", "ExecutionSettings",
    "RunResult", "RunHandle", "WorkloadSnapshot", "CommandContext", "CommandCompletion",
    "ProgressCounts", "ProgressRow", "ProgressSnapshot",
    "SessionWorkAccountingSnapshot", "WorkAccountingCounts", "WorkAccountingRow", "WorkAccountingSnapshot",
    "WorkPhase", "WorkPhases", "WorkPhaseTotals", "WorkTimingDetail",
)
