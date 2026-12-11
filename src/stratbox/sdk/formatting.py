"""Small safe text renderers for notebooks, terminals and ordinary examples."""
from __future__ import annotations

import json

from stratbox.core.execution.progress import ProgressCounts, ProgressSnapshot
from stratbox.shared.errors import Diagnostic, StratboxTypeError, StratboxValueError, standard_error_catalog


def format_diagnostic(diagnostic, *, catalog=None, include_context=True):
    """Render an occurrence identity, selected meaning and retained causal refs."""
    if not isinstance(diagnostic, Diagnostic):
        raise StratboxTypeError('machine.unsupported_projection', context={'subject': type(diagnostic).__name__})
    catalog = standard_error_catalog() if catalog is None else catalog
    definition = catalog.resolve(diagnostic.code)
    lines = [f'{diagnostic.severity.value.upper()} {diagnostic.code}: {definition.title}',
             f'Diagnostic: {diagnostic.diagnostic_id}']
    location = diagnostic.location
    labels = [('Action', location.action_id), ('Scope', location.scope_id),
              ('Task', location.task_id), ('Stage', location.stage)]
    lines.extend(f'{name}: {value}' for name, value in labels if value is not None)
    if include_context and diagnostic.context:
        lines.append('Context: ' + json.dumps(dict(diagnostic.context), ensure_ascii=True,
                                              separators=(', ', ': '), allow_nan=False))
    if diagnostic.cause_refs:
        lines.append('Causes: ' + ', '.join(diagnostic.cause_refs))
    if diagnostic.omitted_context_fields:
        lines.append(f'Omitted context fields: {diagnostic.omitted_context_fields}')
    lines.append('Retry: ' + diagnostic.retry_advice.value)
    return '\n'.join(lines)


def format_result(result, *, max_diagnostics=20):
    """Report outcome and bounded diagnostic detail without reading output data."""
    if type(max_diagnostics) is not int or not 1 <= max_diagnostics <= 200:
        raise StratboxValueError('sdk.page_invalid')
    catalog = result.error_catalog
    outcome = getattr(result, 'outcome', getattr(result, 'status', 'unknown'))
    lines = [f'{result.action_id}: {outcome}']
    for value in result.diagnostics[:max_diagnostics]:
        lines.extend(('', format_diagnostic(value, catalog=catalog)))
    omitted = getattr(result, 'diagnostics_omitted_count', 0) + max(0, len(result.diagnostics) - max_diagnostics)
    if omitted:
        lines.extend(('', f'Omitted diagnostic details: {omitted}'))
    if getattr(result, 'truncated', False):
        lines.append('Assessment incomplete: ' + str(result.truncation_reason))
    return '\n'.join(lines)


_PROGRESS_GROUP_LABELS = {
    'stage': 'Action stage',
    'family': 'Action family',
    'command': 'Command',
    'scope': 'Execution scope',
}


def _settled_percent(counts: ProgressCounts) -> str:
    if counts.settled_fraction is None:
        return ''
    percent = f'{counts.settled_fraction:.1%}'
    total = counts.workload.total_commands
    if percent == '100.0%' and total is not None and counts.workload.settled < total:
        return '>99.9%'
    return percent


def _group_key(key: str | None) -> str:
    if key is None:
        return 'Unclassified'
    # Scope IDs can be empty or contain characters that disrupt a text table.
    return key if key.isprintable() and key else repr(key)


def _progress_table(snapshot: ProgressSnapshot) -> list[str]:
    if snapshot.group_by is None:
        return []
    label = _PROGRESS_GROUP_LABELS[snapshot.group_by]
    if not snapshot.rows:
        return ['', f'{label} groups: no rows on this page']

    rows = [(label, 'Commands', 'Settled', '% settled')]
    for row in snapshot.rows:
        workload = row.counts.workload
        volume = (str(workload.total_commands) if workload.total_status == 'exact'
                  else f'{workload.known_commands} known ({workload.total_status})')
        rows.append((_group_key(row.key), volume, str(workload.settled), _settled_percent(row.counts)))
    key_width = max(len(row[0]) for row in rows)
    volume_width = max(len(row[1]) for row in rows)
    lines = ['']
    lines.extend(f'{key:<{key_width}}  {volume:>{volume_width}}  {settled:>7}  {percent:>9}'.rstrip()
                 for key, volume, settled, percent in rows)
    if snapshot.next_offset is not None:
        lines.append(f'More {label.lower()} groups at offset {snapshot.next_offset} ({snapshot.group_count} total)')
    return lines


def _activity_line(command, phase, unit, completed, total, estimate):
    amount = str(completed) if total is None else f'{completed}/{total}'
    remaining = '' if estimate is None else f" · about {round(estimate / 1e9)} s remaining"
    return f"{command} · {phase.replace('_', ' ')}: {amount} {unit.replace('_', ' ')}{remaining}"


def format_progress(snapshot: ProgressSnapshot, *, activity=None) -> str:
    """Render bounded logical progress and optional physical stages as plain text."""
    counts = snapshot.total
    workload = counts.workload
    outcomes = workload.outcomes
    lines = [f'Run {snapshot.run_id}', f'Phase: {snapshot.phase}']
    if snapshot.cancel_requested:
        lines.append('Cancellation requested')
    if snapshot.run_outcome is not None:
        lines.append(f'Run outcome: {snapshot.run_outcome}')

    if workload.total_status == 'open':
        lines.append(f'Volume is still being determined ({workload.known_commands} known commands) | '
                     f'Settled: {workload.settled}')
    elif workload.total_status == 'incomplete':
        lines.append(f'Full volume is undetermined ({workload.known_commands} known commands) | '
                     f'Settled: {workload.settled}')
    elif workload.total_commands == 0:
        lines.append('0 commands')
    else:
        lines.append(f'Settled: {workload.settled}/{workload.total_commands} commands ({_settled_percent(counts)})')

    lines.append(f'Registered: {workload.registered_commands} | Pending: {workload.pending} | Active: {workload.active}')
    lines.append(f'Remaining known: {counts.remaining_known_commands} | '
                 f'Awaiting registration: {workload.known_unregistered_commands} | '
                 f'Closed before registration: {workload.closed_unregistered_commands}')
    lines.append(f'Succeeded: {outcomes.succeeded} | Partial: {outcomes.partial} | Failed: {outcomes.failed} | '
                 f'Skipped: {outcomes.skipped} | Blocked: {outcomes.blocked} | '
                 f'Cancelled: {outcomes.cancelled} | Unknown: {outcomes.unknown}')
    lines.extend(_progress_table(snapshot))
    if activity is not None:
        for row in activity.rows[:2]:
            lines.append(_activity_line(row.command_id, row.phase, row.unit, row.completed,
                row.total, None if row.estimate is None else row.estimate.remaining_ns))
    return '\n'.join(lines)


def format_analytical_progress(snapshot) -> str:
    """Format coverage and logical and physical work in their own units."""
    state = snapshot.status
    if snapshot.cancel_requested and snapshot.outcome is None:
        state = 'cancellation requested'
    lines = [f'{snapshot.task} [{snapshot.run_id}] · {state} · {int(snapshot.elapsed_seconds)} s']
    for name, group in snapshot.coverage.items():
        total = (f"{group['expected']} expected, {group['remaining']} remaining" if group['closed']
                 else f"{group['known']} known, inventory open")
        lines.append(f"{name}: {group['processed']} processed, {group['missing']} missing, "
                     f"{group['failed']} failed, {total}")
    logical = snapshot.logical
    if logical.get('known', 0) or logical.get('active_plans', 0):
        lines.append(f"Logical commands: {logical.get('known', 0)} known, "
                     f"{logical.get('settled', 0)} settled, {logical.get('succeeded', 0)} succeeded, "
                     f"{logical.get('remaining', 0)} known remaining")
    physical = snapshot.physical
    if physical:
        lines.append(f"Physical work: {physical.get('invocations_finished', 0)} finished, "
                     f"{physical.get('invocations_active', 0)} active handler calls, "
                     f"{physical.get('cache_hits', 0)} cache hits, "
                     f"{physical.get('joined_with_invocation', 0)} shared calls")
    for name, phase in snapshot.phases.items():
        if phase['active']:
            lines.append(f"{name}: active, {int(phase['elapsed_seconds'])} s")
            action = phase.get('active_action')
            if action is not None:
                for stage in action['stages']:
                    lines.append(f"  {action['action']} · {stage['stage']}: "
                                 f"{stage['settled']} of {stage['known']} known settled")
                for row in action.get('activity', ()):
                    estimate = row['estimate']
                    lines.append('  ' + _activity_line(row['command_id'], row['phase'], row['unit'],
                        row['completed'], row['total'], None if estimate is None else estimate['remaining_ns']))
        if phase.get('products'):
            statuses = ', '.join(f'{count} {status}' for status, count in sorted(phase['products'].items()))
            lines.append(f'Products: {statuses}')
    if snapshot.outcome is not None:
        lines.append(f"Coverage: {snapshot.outcome['coverage']}")
    return '\n'.join(lines)
