"""Display SDK progress in one output area owned by the calling thread."""

from __future__ import annotations

from collections.abc import Callable
from html import escape
from math import isfinite
from threading import TIMEOUT_MAX
from time import monotonic

from stratbox.core.execution.progress import ProgressSnapshot
from stratbox.core.execution.results import RunHandle
from stratbox.core.execution.state.snapshots import ProgressGroup
from stratbox.sdk.formatting import format_analytical_progress, format_progress, format_progress_view
from stratbox.sdk.machine import progress_view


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



def _display(read, render, finished, wait, *, poll_interval, timeout):
    interval = _seconds(poll_interval, 'poll_interval')
    if interval <= 0:
        raise ValueError('poll_interval must be positive')
    interval = min(interval, TIMEOUT_MAX)
    budget = None if timeout is None else _seconds(timeout, 'timeout')
    if budget is not None and budget < 0:
        raise ValueError('timeout must be nonnegative')
    deadline = None if budget is None else monotonic() + budget

    snapshot = read()
    visible = render(snapshot)
    update = _display_output(visible)
    while not finished(snapshot):
        remaining = interval if deadline is None else min(interval, deadline - monotonic())
        if remaining <= 0:
            break
        wait(remaining)
        snapshot = read()
        content = render(snapshot)
        if content != visible:
            update(content)
            visible = content
    return snapshot


def _check_detail(detail):
    if detail not in {'compact', 'standard', 'detailed'}:
        raise ValueError('detail must be compact, standard or detailed')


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
    detail: str = 'standard',
    parent_id: str | None = None,
) -> ProgressSnapshot:
    """Display bounded progress, returning the last logical snapshot.

    Select a scope in detailed mode with parent_id. A timeout ends display
    polling while the same handle remains available for result retrieval.
    """
    _check_detail(detail)
    query = {'group_by': group_by, 'key': key, 'offset': offset, 'limit': limit}

    def render(snapshot):
        if not isinstance(handle, RunHandle):
            return format_progress(snapshot, activity=handle.activity(limit=2) if show_activity else None)
        detailed = detail == 'detailed'
        view = progress_view(handle, parent_id=parent_id if detailed else 'root',
                             offset=offset if detailed else 0, limit=min(limit, 16),
                             logical_snapshot=snapshot)
        text = format_progress_view(view, detail=detail, include_activity=show_activity or detail != 'compact')
        if detailed:
            text += '\n' + format_progress(snapshot)
        return text

    return _display(lambda: handle.progress(**query), render,
        lambda snapshot: snapshot.finalization_status == 'finished',
        lambda remaining: RunHandle.wait_any((handle,), timeout=remaining),
        poll_interval=poll_interval, timeout=timeout)


def display_analytical_progress(handle, *, poll_interval=1.0, timeout=None,
                                detail='standard', run_id=None, parent_id=None, offset=0, limit=16):
    """Display a task's coverage and activity, optionally opening a related run."""
    _check_detail(detail)

    def render(snapshot):
        text = format_analytical_progress(snapshot, detail=detail)
        if detail == 'detailed' and run_id is not None:
            view = handle.run_progress(run_id, parent_id=parent_id, offset=offset, limit=limit)
            if view is not None:
                text += '\n' + format_progress_view(view, detail=detail)
        return text

    return _display(handle.progress, render, lambda snapshot: snapshot.outcome is not None,
        handle._wait, poll_interval=poll_interval, timeout=timeout)


def display_group_progress(group, *, poll_interval=0.5, timeout=None,
                           detail='standard', offset=0, limit=16):
    """Display an explicitly assembled group of related action runs."""
    _check_detail(detail)
    return _display(lambda: group.progress(offset=offset, limit=limit),
        lambda view: format_progress_view(view, detail=detail),
        lambda view: view['outcome']['phase'] == 'finished', group._wait,
        poll_interval=poll_interval, timeout=timeout)
