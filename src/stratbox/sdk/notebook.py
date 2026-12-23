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
from stratbox.sdk.notebook_client import install_location_resolver as install_location_resolver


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


def publication_review(manifest):
    """Explain publisher refusals separately from local exclusions and missing data."""
    metrics = manifest.get('metrics') or {}
    acquisition = metrics.get('acquisition') or {}
    diagnostics = (manifest.get('journal') or {}).get('diagnostic_counts') or {}
    traffic = (manifest.get('parallelism') or {}).get('http_traffic') or {}
    denied = acquisition.get('denied_targets') or ()
    paused = acquisition.get('paused_targets') or ()
    rejected = manifest.get('rejected') or ()
    lines = []
    if metrics.get('index_error'):
        error = metrics['index_error']
        lines.append('Publisher index unavailable: ' + str(error.get('code') if hasattr(error, 'get') else error))
    for stage, counts in (manifest.get('publisher_index_failures') or {}).items():
        for code, count in counts.items():
            lines.append(f'Publisher indexes unavailable during {stage}: {count} ({code}).')
    access = manifest.get('publisher_access') or {}
    if access:
        for host, info in access.items():
            lines.append(f"{host} | HTTP 403: {info['forbidden']} denied responses. "
                         f"Not sent after repeated denials: {info['skipped']} requests.")
    elif traffic.get('forbidden'):
        lines.append(f"HTTP 403: {traffic['forbidden']} denied responses out of {traffic['responses']} responses.")
    elif denied:
        lines.append(f"HTTP 403 affected {len(denied)} regional sources. Multiple sources can share one index.")
    elif diagnostics.get('http.forbidden'):
        lines.append('HTTP 403: publisher access was denied.')
    if not access and traffic.get('origin_suspended'):
        lines.append(f"Not sent after repeated denials: {traffic['origin_suspended']} requests.")
    elif not access and (paused or diagnostics.get('http.origin_suspended')):
        lines.append('Requests in affected collections were paused locally after repeated denials.')
    if lines:
        if manifest.get('reused_from'):
            lines.insert(0, 'Access details for the saved run:')
        lines.append('Keep the same data root. Check publisher access before retrying. '
                     'For local processing supply the original files and choose NETWORK = "offline".')
    failures = dict(metrics.get('reader_failures') or {})
    forms = metrics.get('forms') or {}
    for code, report in (forms.items() if hasattr(forms, 'items') else ()):
        for day, issue in (report.get('issues') or {}).items():
            for diagnostic in issue.get('diagnostics') or ():
                if diagnostic in ('archive.rar_extractor_unavailable', 'archive.rar_provider_missing'):
                    failures[f'{day}/form-0409{code}'] = diagnostic
    if failures:
        import re
        for coordinate, reason in list(failures.items())[:8]:
            if (re.fullmatch(r'[0-9]{4}-[0-9]{2}-[0-9]{2}/form-0409[0-9]{3}', coordinate)
                    and reason in ('archive.rar_extractor_unavailable', 'archive.rar_provider_missing')):
                lines.append(f'{coordinate} | {reason}')
        lines.append('RAR unavailable for selected inputs. Use an admitted ZIP, DBF or verified '
                     'technical CSV pair for the same issue, or a kernel with the required reader.')
    lines.extend(_regional_review(metrics))
    if acquisition.get('selected'):
        lines.append(f"Accepted inputs: {dict(acquisition['selected'])}")
    if rejected:
        lines.append(f'Excluded publications: {len(rejected)}. See rejected in the run manifest for the full list.')
        for item in rejected[:8]:
            lines.append(f"  {item['target']} | {item['issue']} | {item['name']} | {item['code']}")
    if acquisition.get('folders'):
        lines.append('Manual source folders relative to the data root:')
        lines.extend(f'  {folder}' for folder in acquisition['folders'])
    if metrics.get('publication_status') and 'exported_dbf_members' in metrics:
        lines.append(f"DBF selection: {metrics['publication_status']} | "
                     f"verified CSV pairs: {metrics['exported_dbf_members']} | "
                     f"processed issues: {metrics['processed_publications']} | "
                     f"failed issues: {metrics['failed_publications']} | not attempted: "
                     f"{metrics.get('not_attempted_publications', 0)} | reused: {metrics['reused_publications']}")
        if metrics['publication_status'] == 'blocked':
            reason = metrics.get('publication_diagnostic') or 'dbf.selection_blocked'
            lines.append(f'Delivery withheld ({reason}). Verified pairs are retained for the next run.')
    return tuple(lines)


def _regional_review(metrics):
    """Count targets separately from HTTP requests, files, sheets and planned slots."""
    access = metrics.get('acquisition') or {}
    policy = access.get('policy') or {}
    present = set(access.get('available_targets') or ())
    if not policy:
        return
    yield f"Regional sources with accepted inputs: {len(present.intersection(policy))} / {len(policy)}."
    for publisher in sorted({target.partition('.')[0] for target in policy}):
        targets = {t for t in policy if t.startswith(publisher + '.')}
        states = {policy[t] for t in targets}
        counts = ', '.join(f'{state} {sum(policy[t] == state for t in targets)}' for state in sorted(states))
        yield f"{publisher.upper()} | accepted {len(present & targets)} / {len(targets)} | network: {counts}."
    for label, key in (('Accepted', 'available_targets'), ('Missing', 'missing_targets'),
                       ('Affected by HTTP 403', 'denied_targets'), ('Paused locally', 'paused_targets'),
                       ('Retained despite delivery failures', 'fallback_targets'), ('Outside plan', 'out_of_scope')):
        if values := access.get(key):
            yield f"{label} ({len(values)}): " + ', '.join(values)
    failures = access.get('failed_targets') or {}
    for code in sorted({code for codes in failures.values() for code in codes}):
        affected = [t for t in failures if code in failures[t]]
        yield f"{code} | affected targets {len(affected)}: " + ', '.join(affected)
    for role, book in (metrics.get('books') or {}).items():
        populated = book['sheets_with_data']
        yield (f"{role} | sheets with values {populated} / {populated + book['empty_sheets']} | "
               f"empty {book['empty_sheets']} | sheets contributing to plan {book['sheets_in_scope']} | "
               f"covered {book['satisfied']} of {book['required']} | supplementary {book['supplementary']}")
    if metrics.get('values') and not metrics.get('satisfied'):
        yield 'Supplementary values only. No planned observations were supplied.'


def open_client(state, *, task, interface, revision, provisioned=False):
    """Admit an installed notebook client without provisioning packages."""
    from stratbox.sdk.notebook_client import NotebookClient
    return NotebookClient(state, task=task, interface=interface, revision=revision,
                          provisioned=provisioned)
