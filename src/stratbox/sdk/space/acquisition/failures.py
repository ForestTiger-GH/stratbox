"""Classify provider failures independently of session ownership."""
from __future__ import annotations
from stratbox.shared.errors.failures import ExecutionFailure


_FATAL = {'execution.coordinator_failed', 'execution.service_failed', 'execution.service_closed'}


class InputConflict(ValueError):
    """The source selection contradicts a local edition."""


def session_failed(error):
    return getattr(error, 'code', '') in _FATAL


def source_failure(error):
    """Cancellation and unknown effects must never be treated as source outages."""
    if getattr(error, 'outcome', None) in {'cancelled', 'unknown'}:
        raise error
    if isinstance(error, ExecutionFailure):
        if not session_failed(error):
            return error.code
        diagnostic = getattr(error.diagnostic, 'diagnostic_id', '')
        refs = ', '.join(filter(None, (diagnostic, *error.cause_refs[:2])))
        return f'{error.code} [{refs[:180]}]' if refs else error.code
    return str(error)[:180] or type(error).__name__
