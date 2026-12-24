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


def require_source_check(result):
    """Preserve the single reported HTTP cause of a failed source check for availability decisions."""
    try:
        return result.require()
    except ExecutionFailure as error:
        if (error.code == 'acceptance.required_obligation_failed' and error.outcome == 'failed'
                and len(error.cause_refs) == 1 and not result.unresolved_effect_ids):
            cause = next((item for item in result.diagnostics if item.diagnostic_id == error.cause_refs[0]), None)
            if cause is not None and cause.code in ('http.origin_suspended', 'http.forbidden', 'http.not_found'):
                raise ExecutionFailure(cause, outcome=error.outcome) from error
        raise
