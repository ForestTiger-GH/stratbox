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



def _work_amount(work):
    completed = work.get('completed', work.get('settled', 0))
    known = work.get('known', 0)
    status = work.get('total_status', 'open')
    if status == 'exact':
        return f'{completed}/{work.get("planned", known)} commands settled'
    return f'{completed} settled, {known} known commands ({status})'


def _timing_line(timing):
    elapsed = timing.get('elapsed_ns')
    if elapsed is None:
        return None
    text = f'{elapsed // 10**9} s elapsed'
    estimate = timing.get('estimate')
    if estimate:
        lower = estimate.get('remaining_lower_ns')
        upper = estimate.get('remaining_upper_ns')
        if type(lower) is int and type(upper) is int:
            text += f' · approximately {lower / 10**9:.1f}–{upper / 10**9:.1f} s remaining'
    return text


def _activity_rows(view):
    for row in view.get('items', ()):
        estimate = row.get('estimate') or {}
        yield _activity_line(row['command_id'], row['phase'], row['unit'], row['completed'],
                             row.get('total'), estimate.get('remaining_ns'))


def _delivery_line(delivery):
    products = delivery.get('products', delivery)
    counts = ', '.join(f'{amount} {status}' for status, amount in sorted(products.items()) if type(amount) is int)
    return f'Products: {counts}' if counts else None


def _obligation_line(row):
    expected = row.get('expected')
    counts = row.get('counts') or {}
    status = row.get('coverage_status') or row.get('status') or 'pending'
    if 'expected' not in row and status in {'complete', 'partial'}:
        expected = counts.get('required')
    quantity = f'{expected} expected' if expected is not None else 'open inventory'
    matched = f"{counts['satisfied']} confirmed, " if 'satisfied' in counts else ''
    return f"  {row['rule_id']}: {matched}{quantity} · {status}"


def format_progress_view(view, *, detail='standard', include_activity=True):
    """Render a common action or group projection with independent sections."""
    outcome = view['outcome']
    phase = outcome['phase']
    action_id = view.get('action_id')
    identity = f"{action_id} [{view['run_id']}]" if action_id else f"Run {view['run_id']}"
    lines = [f"{identity} · {phase} · {_work_amount(view['logical'])}"]
    if outcome.get('cancellation_requested') and phase != 'finished':
        lines.append('Cancellation requested')
    state = outcome.get('state')
    if state is not None:
        lines.append(f'Run outcome: {state}')
    if (timing := _timing_line(view.get('timing', {}))) is not None:
        lines.append(timing)
    if detail != 'compact':
        hierarchy = view.get('hierarchy', {})
        for row in hierarchy.get('items', ()):
            label = row.get('label') or row.get('action_id') or row.get('scope_id') or row.get('slot_id')
            step = row.get('confirmed_outcome') or row.get('phase') or row.get('state', 'pending')
            lines.append(f"  {label} · {step} · {_work_amount(row.get('logical', {}))}")
        if hierarchy.get('next_offset') is not None:
            lines.append(f"More steps at offset {hierarchy['next_offset']}")
        for row in view.get('obligations', {}).get('items', ()):
            lines.append(_obligation_line(row))
        physical = view.get('physical', {})
        if physical.get('invocations_started'):
            lines.append(f"Physical work: {physical.get('invocations_finished', 0)} finished, "
                         f"{physical.get('cache_hits', 0)} cache hits")
        if (delivery := _delivery_line(view.get('delivery', {}))) is not None:
            lines.append(delivery)
    if include_activity:
        lines.extend(_activity_rows(view.get('activity', {})))
    return '\n'.join(lines)


def format_analytical_progress(snapshot, *, detail='standard') -> str:
    """Format coverage and logical and physical work in their own units."""
    state = snapshot.status
    if snapshot.cancel_requested and snapshot.outcome is None:
        state = 'cancellation requested'
    lines = [f'{snapshot.task} [{snapshot.run_id}] · {state} · {int(snapshot.elapsed_seconds)} s']
    # A growing graph can be almost settled while most files have yet
    # to enter it. Keep the primary source obligations visible in compact mode.
    groups = [entry for name, entry in snapshot.coverage.items()
              if (name.startswith('form_') and name.endswith('_issues'))
              or name in ('debt_publications', 'issuance_publications')
              or (snapshot.task == 'escrow_history' and name == 'publications')]
    if groups:
        known = sum(g['known'] for g in groups)
        done = sum(g['processed'] for g in groups)
        open_inventory = any(not g['closed'] for g in groups)
        lines.append(f'Publications processed: {done}/{known} ' +
                     ('currently known (inventory open)' if open_inventory else 'expected'))
    if detail == 'compact' and (latest := (snapshot.units or {}).get('latest')):
        lines.append(f"{latest['group']} · {latest['key']} · {latest['stage']}")
    logical = snapshot.logical
    if logical.get('known', 0) or logical.get('active_plans', 0):
        lines.append(f'Logical commands: {_work_amount(logical)}')
    if detail != 'compact':
        for name, group in snapshot.coverage.items():
            total = (f"{group['expected']} expected, {group['remaining']} remaining" if group['closed']
                     else f"{group['known']} known, inventory open")
            lines.append(f"{name}: {group['processed']} processed, {group['missing']} missing, "
                         f"{group['failed']} failed, {total}")
        physical = snapshot.physical
        if physical:
            lines.append(f"Physical work: {physical.get('invocations_finished', 0)} finished, "
                         f"{physical.get('invocations_active', 0)} active handler calls, "
                         f"{physical.get('cache_hits', 0)} cache hits, "
                         f"{physical.get('joined_with_invocation', 0)} shared calls")
        active = snapshot.active_work or {}
        if active.get('phases'):
            lines.append('In progress: ' + ', '.join(f'{key}={value}' for key, value in active['phases'].items()))
        if oldest := active.get('oldest'):
            label = str(oldest.get('unit') or oldest['run_id'])
            stage = ', '.join(oldest['phases']) or 'awaiting settlement'
            lines.append(f"Longest active: {oldest['action']} · {label} · {int(oldest['elapsed_seconds'])} s · {stage}")
        units = snapshot.units or {}
        if units.get('stages'):
            lines.append('Unit milestones: ' + ', '.join(f'{key}={n}' for key, n in units['stages'].items()))
        if latest := units.get('latest'):
            age = max(0, int(snapshot.elapsed_seconds - latest['elapsed_seconds']))
            lines.append(f"Last change: {latest['group']} · {latest['key']} · {latest['stage']} · {age} s ago")
        for issue in units.get('recent_issues', ()):
            lines.append(f"  {issue['group']} · {issue['key']} · {issue['stage']} "
                         f"{issue.get('diagnostic') or issue.get('detail') or ''}".rstrip())
        if units.get('journal_error'):
            lines.append(f"Stage journal unavailable: {units['journal_error']}")
        for name, phase in snapshot.phases.items():
            if phase['active']:
                lines.append(f"{name}: active, {int(phase['elapsed_seconds'])} s")
                actions = phase.get('active_actions', ())
                visible = actions[:3] if detail == 'standard' else actions
                for action in visible:
                    label = f" · {action['unit']}" if action.get('unit') else ''
                    lines.append(f"  {action['action_id']} [{action['run_id']}]{label}")
                if len(actions) > len(visible):
                    lines.append(f'  +{len(actions) - len(visible)} more on this page')
        if snapshot.active_runs_remaining:
            lines.append(f'{snapshot.active_runs_remaining} more active runs beyond this page')
        from stratbox.sdk.analytical.machine import fulfillment_summary
        primary = fulfillment_summary(snapshot.confirmed)
        records = (*(primary or {}).get('records', ()), *snapshot.related_obligations)
        keyed = {}
        for row in records:
            identity = (row['run_id'], row['scope_id'], row['rule_id'], row['phase'])
            keyed.setdefault(identity, row)
        lines.extend(_obligation_line(row) for row in tuple(keyed.values())[:16])
        if (delivery := _delivery_line(snapshot.phases.get('delivery', {}).get('products', {}))) is not None:
            lines.append(delivery)
    activity = snapshot.activity[:1] if detail == 'compact' else snapshot.activity
    lines.extend(_activity_rows({'items': activity}))
    if snapshot.outcome is not None:
        lines.append(f"Coverage: {snapshot.outcome['coverage']}")
    return '\n'.join(lines)
