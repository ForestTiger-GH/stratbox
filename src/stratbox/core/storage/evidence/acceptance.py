"""Establish the canonical outcome of one exact acceptance candidate."""
from __future__ import annotations

from stratbox.shared.data.journal import JournalFact
from stratbox.shared.errors.failures import ExecutionFailure, error_code


_COMMIT_CONFLICTS = frozenset({'evidence.commit_conflict', 'acceptance.commit_conflict'})


def commit_acceptance(
    store, *, commit_id, records, kind, run_id, scope_id='', command_id=None,
    physical_work_id=None, attempt_id=None, data=None, reservation_id=None,
) -> JournalFact:
    """Commit once and resolve the exact candidate if the response is interrupted."""
    expected = dict(records=records, kind=kind, run_id=run_id, scope_id=scope_id,
        command_id=command_id, physical_work_id=physical_work_id, attempt_id=attempt_id, data=data)
    try:
        return store.commit_acceptance(commit_id=commit_id, reservation_id=reservation_id, **expected)
    except Exception as failure:
        if error_code(failure) in _COMMIT_CONFLICTS:
            raise ExecutionFailure('acceptance.commit_conflict') from failure
        try:
            committed = store.resolve_commit(commit_id, **expected)
        except Exception as error:
            if error_code(error) in _COMMIT_CONFLICTS:
                raise ExecutionFailure('acceptance.commit_conflict') from error
            raise ExecutionFailure('acceptance.commit_unknown', outcome='unknown') from error
        if committed is not None:
            return committed
        raise
