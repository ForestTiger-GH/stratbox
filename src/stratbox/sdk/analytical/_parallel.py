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


_BATCH_BYTES = 128 * 1024**2


def _weight(arguments):
    """Approximate known staged input sizes without opening a file or expanding a container."""
    from stratbox.shared.data.materials.carriers import Material, ImmutableMaterialRef
    size = 0
    for value in arguments.get('inputs', {}).values():
        if isinstance(value, bytes):
            size += len(value)
        elif isinstance(value, Material):
            size += len(value.data)
        elif isinstance(value, ImmutableMaterialRef):
            size += value.identity.size
    return size


@contextmanager
def completed(box, jobs, *, window, reserve=0, max_jobs=10000, submit=None, settle=None, admitted=None):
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
    managed = getattr(getattr(submit, '__self__', None), 'capture', None) is not None
    if managed:
        window = min(window, 12 if all(job[1] == 'operation.material.receive' for job in selected) else 8)
    weights = {}
    remaining = iter(selected)
    queued = None

    def fill():
        nonlocal queued
        while len(pending) < window:
            if queued is None:
                queued = next(remaining, None)
            if queued is None:
                return
            key, action, arguments = queued
            weight = _weight(arguments) if managed else 0
            # One oversize item can run alone. The executor still enforces the hard budgets.
            if pending and weight and sum(weights.values()) + weight > _BATCH_BYTES:
                return
            handle = submit(action, **arguments)
            pending[handle] = key
            weights[handle] = weight
            queued = None
            if admitted is not None:
                admitted(handle, key)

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
                weights.pop(handle)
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
