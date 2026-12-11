"""Display one run's logical-command progress from the calling thread."""

from __future__ import annotations

from collections.abc import Callable
from html import escape
from math import isfinite
from threading import TIMEOUT_MAX
from time import monotonic

from stratbox.core.execution.progress import ProgressSnapshot
from stratbox.core.execution.results import RunHandle
from stratbox.core.execution.state.snapshots import ProgressGroup
from stratbox.sdk.formatting import format_progress


def _seconds(value: int | float, name: str) -> float:
    if type(value) in (int, float):
        try:
            if isfinite(value):
                return float(value)
        except OverflowError:
            pass
    raise ValueError(f'{name} must be a finite number of seconds')


def _display_output(text: str) -> Callable[[str], None]:
    try:
        from IPython import get_ipython
        from IPython.display import HTML, display
    except ImportError:
        pass
    else:
        # Terminal IPython has no notebook output area.
        if getattr(get_ipython(), 'kernel', None) is not None:
            def pre(value: str) -> HTML:
                return HTML(f'<pre>{escape(value)}</pre>')

            area = display(pre(text), display_id=True)
            if area is not None:
                return lambda value: area.update(pre(value))
    print(text)
    return print


def display_progress(
    handle: RunHandle,
    *,
    poll_interval: float = 0.5,
    timeout: float | None = None,
    group_by: ProgressGroup | None = 'stage',
    key: str | None = None,
    offset: int = 0,
    limit: int = 100,
    show_activity: bool = False,
) -> ProgressSnapshot:
    """Show progress until the run finishes or the caller's wait budget expires.

    Return the freshest snapshot. Result retrieval and cancellation remain
    available through the handle.
    """
    interval = _seconds(poll_interval, 'poll_interval')
    if interval <= 0:
        raise ValueError('poll_interval must be positive')
    interval = min(interval, TIMEOUT_MAX)
    budget = None if timeout is None else _seconds(timeout, 'timeout')
    if budget is not None and budget < 0:
        raise ValueError('timeout must be nonnegative')
    deadline = None if budget is None else monotonic() + budget

    query = {'group_by': group_by, 'key': key, 'offset': offset, 'limit': limit}
    snapshot = handle.progress(**query)
    visible = format_progress(snapshot, activity=handle.activity(limit=2) if show_activity else None)
    update = _display_output(visible)
    while snapshot.finalization_status != 'finished':
        wait_for = interval if deadline is None else min(interval, deadline - monotonic())
        if wait_for <= 0:
            break
        RunHandle.wait_any((handle,), timeout=wait_for)
        snapshot = handle.progress(**query)
        text = format_progress(snapshot, activity=handle.activity(limit=2) if show_activity else None)
        if text != visible:
            update(text)
            visible = text
    return snapshot


def display_analytical_progress(handle, *, poll_interval=1.0, timeout=None):
    """Display analytical task snapshots while the caller waits."""
    from stratbox.sdk.formatting import format_analytical_progress

    interval = _seconds(poll_interval, 'poll_interval')
    if interval <= 0:
        raise ValueError('poll_interval must be positive')
    interval = min(interval, TIMEOUT_MAX)
    budget = None if timeout is None else _seconds(timeout, 'timeout')
    if budget is not None and budget < 0:
        raise ValueError('timeout must be nonnegative')
    deadline = None if budget is None else monotonic() + budget

    snapshot = handle.progress()
    visible = format_analytical_progress(snapshot)
    update = _display_output(visible)
    while snapshot.outcome is None:
        remaining = interval if deadline is None else min(interval, deadline - monotonic())
        if remaining <= 0:
            break
        handle._wait(remaining)
        snapshot = handle.progress()
        text = format_analytical_progress(snapshot)
        if text != visible:
            update(text)
            visible = text
    return snapshot
