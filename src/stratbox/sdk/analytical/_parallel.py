"""Finite admission and result ownership over the ordinary execution service.

This adapter owns no workers, resources or retry policy. Heterogeneous requests
retain their normal prepared plans, targets, diagnostics and acceptance scopes.
"""
from __future__ import annotations

from contextlib import contextmanager, suppress
from itertools import islice

from stratbox.core.execution.results import RunHandle
from stratbox.shared.execution import DEFAULT_PARALLELISM
from stratbox.shared.errors.failures import ExecutionFailure


def parallelism(context, override=None):
    value = getattr(context, 'parallelism', DEFAULT_PARALLELISM) if override is None else override
    if type(value) is not int or value < 1:
        raise ValueError('Parallelism must be a positive integer.')
    return value


@contextmanager
def completed(box, jobs, *, window, reserve=0, max_jobs=10000, submit=None, settle=None):
    """Yield ``(key, result)`` pairs as a frozen selection finishes.

    Jobs are ``(key, action, invocation_arguments)`` triples. Each result stays
    open until the caller advances the iterator. Capture durable references, or
    consume staged outputs before advancing. Leaving this context cancels and
    drains every admitted run, including results the caller has not visited.
    ``reserve`` leaves result slots for a nested operation while the current
    result owns staged data. Existing open results also reduce available room.
    """
    if type(window) is not int or window < 1:
        raise ValueError('Parallelism must be a positive integer.')
    if type(reserve) is not int or reserve < 0:
        raise ValueError('Reserved result capacity must be a nonnegative integer.')
    if type(max_jobs) is not int or not 1 <= max_jobs <= 100000:
        raise ValueError('A finite analytical selection limit must be from 1 to 100,000 jobs.')
    selected = tuple(islice(jobs, max_jobs + 1))
    if len(selected) > max_jobs:
        raise ValueError(f'The finite analytical selection exceeds its {max_jobs:,}-job limit.')
    if any(not isinstance(job, (tuple, list)) or len(job) != 3 for job in selected):
        raise ValueError('Each analytical job requires a key, action and invocation arguments.')
    settings = box.session.settings
    available = settings.max_open_runs - box.session.statistics()['open_runs'] - reserve
    if selected and available < 1:
        raise ExecutionFailure('admission.open_runs')
    window = min(window, max(1, available), settings.max_pending_runs)
    submit = box.submit if submit is None else submit
    pending = {}
    remaining = iter(selected)

    def fill():
        while len(pending) < window:
            job = next(remaining, None)
            if job is None:
                return
            key, action, arguments = job
            handle = submit(action, **arguments)
            pending[handle] = key

    def iterate():
        fill()
        while pending:
            handle = RunHandle.wait_any(pending)[0]
            key = pending[handle]
            result = None
            try:
                result = handle.result()
                yield key, result
            finally:
                pending.pop(handle)
                try:
                    if settle is not None:
                        settle(handle, result)
                finally:
                    if result is not None:
                        result.close()
            fill()

    results = iterate()
    try:
        yield results
    finally:
        try:
            results.close()
        finally:
            for handle in pending:
                with suppress(Exception):
                    handle.cancel()
            for handle in pending:
                result = None
                with suppress(Exception):
                    result = handle.result()
                try:
                    if settle is not None:
                        with suppress(Exception):
                            settle(handle, result)
                finally:
                    if result is not None:
                        result.close()
