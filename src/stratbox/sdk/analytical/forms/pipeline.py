"""Bounded issue continuations on the ordinary shared execution service."""

from contextlib import suppress

from stratbox.core.execution.results import RunHandle
from stratbox.shared.errors import StratboxError
from stratbox.shared.errors.failures import ExecutionFailure

from stratbox.sdk.analytical.execution.parallel import parallelism


def advance_forms(context, chains):
    return advance_chains(context, chains)


def advance_chains(context, chains, *, capacity=None, ready=None):
    """Run one stage per chain at once. Release every result before resubmission."""
    session = context.box.session
    available = session.settings.max_open_runs - session.statistics()['open_runs']
    window = min(8, parallelism(context), session.settings.max_pending_runs, available)
    if window < 1:
        raise ExecutionFailure('admission.open_runs')
    pending = {}
    progress = context._progress
    failures = (OSError, ValueError, RuntimeError, StratboxError)

    def advance(chain, value=None, error=None):
        try:
            return chain.throw(error) if error is not None else chain.send(value)
        except StopIteration:
            return None

    def admit(chain, job):
        while job is not None:
            stage, action, arguments, key = job
            try:
                handle = context.submit(action, _phase=stage, **arguments)
            except failures as exc:
                job = advance(chain, error=exc)
                continue
            pending[handle] = chain
            if progress is not None:
                progress.admitted(handle, key)
            return

    def release(handle, result):
        try:
            if progress is not None:
                progress.settle(handle, result)
        finally:
            if result is not None:
                result.close()

    remaining = iter(chains)
    try:
        while True:
            while len(pending) < (min(window, capacity()) if capacity else window):
                chain = ready.popleft() if ready else next(remaining, None)
                if chain is None:
                    break
                admit(chain, advance(chain))
            if not pending:
                break
            handle = RunHandle.wait_any(pending)[0]
            chain = pending.pop(handle)
            result = None
            try:
                try:
                    result = handle.result()
                except failures as exc:
                    job = advance(chain, error=exc)
                else:
                    job = advance(chain, result)
            finally:
                release(handle, result)
            admit(chain, job)
    finally:
        for handle in pending:
            with suppress(Exception):
                handle.cancel()
        for handle, chain in pending.items():
            result = None
            with suppress(Exception):
                result = handle.result()
            with suppress(Exception):
                release(handle, result)
            chain.close()
