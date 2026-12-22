"""Managed heterogeneous tasks have independent receipts and explicit coverage."""
from __future__ import annotations

from stratbox.shared.errors import ErrorCategory, Severity, StratboxError
from stratbox.shared.errors.failures import ExecutionFailure

from stratbox.sdk.space.contracts import SpacePlan
from stratbox.sdk._requests import logical, request_digest
from stratbox.sdk.space.results.receipts import receipt, reopen
from stratbox.sdk.space.acquisition.failures import InputConflict
from stratbox.sdk.analytical.execution.progress import TaskCancelled

TASK = 'sources_batch'


def description():
    return {'task': TASK, 'kind': 'space_task', 'members': 'ordered_source_or_analytical',
            'default_action': 'scenario.series.refresh', 'required_default': True,
            'optional_failure': 'partial_with_useful_results', 'empty': 'failed',
            'unknown_effect': 'reconcile_before_retry', 'resume': 'verify_children_and_resolve_inputs_again'}


def prepare(space, options, allowed):
    members = options.get('members')
    if set(options) != {'members'} or not isinstance(members, (list, tuple)) or not 1 <= len(members) <= 10000:
        raise ValueError('A bounded nonempty sequence of requests is required.')
    children = []
    for member in members:
        args = {'target': member} if isinstance(member, str) else dict(member)
        required = args.pop('required', True)
        if type(required) is not bool:
            raise ValueError('A member requires a boolean required flag.')
        action = args.pop('action_id', 'scenario.series.refresh')
        if action not in allowed:
            raise ValueError('Expected source operations or analytical tasks.')
        children.append((required, space.prepare(action, **args)))
    return tuple(children)


def arguments(children):
    """Bind the normalized child request, including external-path intent, by digest."""
    return {'members': tuple({'required': required, 'action_id': plan.task, 'digest': plan.digest}
                             for required, plan in children)}


def validate(space, plan):
    if not plan.children or logical(plan.arguments) != logical(arguments(plan.children)):
        raise ValueError('space.binding_changed')
    for required, member in plan.children:
        if type(required) is not bool or member.task == TASK:
            raise ValueError('space.binding_changed')
        space._plan(member, {})


def _verified_child(space, parent, row, member, *, preview):
    """Open one direct child only. A receipt can never redirect this call to another batch."""
    if (member['action_id'] == TASK or row['task'] != member['action_id']
            or row['run_id'] == parent.run_id):
        raise ValueError('Invalid batch child reference.')
    child = reopen(space, row['task'], row['run_id'], preview=preview)
    branch = child.manifest.get('space_lineage', {})
    if (row['snapshot'] != child.snapshot_id or branch.get('request_digest') != member['digest']
            or branch.get('parent_id') != parent.run_id or branch.get('ordinal') != row['ordinal']):
        raise ValueError('Prior batch child does not match the confirmed request.')
    return child


def open_child(space, run_id, ordinal):
    """Resolve the original zero-based plan position, including gaps for skipped members."""
    with space._gate:
        space._check()
        parent = reopen(space, TASK, run_id, preview=True)
        request = parent.manifest['space_request']
        if request_digest([TASK, request]) != parent.manifest['space_lineage']['request_digest']:
            raise ValueError('Batch request changed.')
        if type(ordinal) is not int or not 0 <= ordinal < len(request['members']):
            raise ValueError('Invalid batch ordinal.')
        rows = [row for row in parent.manifest['children'] if row['ordinal'] == ordinal]
        if len(rows) != 1:
            raise LookupError('No unique receipt for this batch member.')
        return _verified_child(space, parent, rows[0], request['members'][ordinal], preview=False)


def resume(space, plan, run_id, *, observe=None):
    """Continue an interrupted batch from a verified parent and its exact child receipts.

    Prepare the same logical request on the current DataSpace first. The writer gate
    covers receipt validation and admission. No previous child is trusted by ordinal
    alone. Normal source resolution and analytical reuse recheck the *current* inputs
    and publication policy, instead of copying a stale result or repeating an unknown
    effect. A fresh run retains the normal observation and cancellation semantics.
    """
    if not isinstance(plan, SpacePlan) or plan.task != TASK:
        raise ValueError('Prepare a sources_batch request before resuming.')
    with space._gate:
        space._plan(plan, {})
        previous = reopen(space, TASK, run_id, preview=True)
        if previous.outcome == 'unknown':
            raise ValueError('Reconcile the unknown effect before resuming a managed batch.')
        if previous.outcome not in {'cancelled', 'failed', 'partial'}:
            raise ValueError('Only an interrupted or incomplete batch can be resumed.')
        scope = previous.manifest.get('space_lineage', {})
        if scope.get('request_digest') != plan.digest or previous.manifest['routes_digest'] != space.routes.digest:
            raise ValueError('Batch request or routes changed.')
        seen = set()
        for row in previous.manifest['children']:
            ordinal = row['ordinal']
            if type(ordinal) is not int or ordinal in seen or not 0 <= ordinal < len(plan.children):
                raise ValueError('Invalid prior batch ordinal.')
            seen.add(ordinal)
            child = _verified_child(space, previous, row, plan.arguments['members'][ordinal], preview=True)
            if child.outcome == 'unknown':
                raise ValueError('Reconcile the unknown child effect before resuming.')
            for ref in child.selection:
                if space.store.probe(ref) == 'conflict':
                    raise InputConflict(f'Changed prior batch member: {ref.relative_path}')
        result = space._execute(plan, observe=observe)
    # The transfer worker needs the gate to stage the confirmed members.
    # Preserve the receipt-to-execution lock, then release it before handoff.
    return space._complete(result)


def _member_failure(catalog, code):
    """Only publisher availability and known data problems are local to a member."""
    from stratbox.sdk.space.acquisition.indexes import INDEX_FAILURES
    definition = catalog.get(code)
    if definition is None or definition.default_severity == Severity.CRITICAL:
        return False
    if code in INDEX_FAILURES or code in {
        'source.publication_missing', 'source.selection_empty', 'source.selection_incomplete',
        'source.charset_invalid', 'source.content_invalid', 'selection.period_unavailable',
    }:
        return True
    return definition.owner.startswith('stratbox.domains.') and definition.category in {
        ErrorCategory.INPUT, ErrorCategory.SOURCE, ErrorCategory.FORMAT, ErrorCategory.SCHEMA,
        ErrorCategory.SEMANTIC, ErrorCategory.VALIDATION, ErrorCategory.CALCULATION,
    }


def _child(space, run):
    try:
        return space._dispatch(run)
    except InputConflict as exc:
        return receipt(space, run.plan.task, (), manifest={
            'outcome': {'execution': 'failed', 'coverage': 'conflicted'},
            'conflict': str(exc)[:240],
        })
    except StratboxError as exc:
        if (exc.outcome != 'failed' or not _member_failure(space._catalog.errors, exc.code)
                or getattr(exc.diagnostic, 'severity', None) == Severity.CRITICAL):
            raise
        failure = {'code': exc.code}
        if exc.diagnostic is not None:
            failure['diagnostic_id'] = exc.diagnostic.diagnostic_id
        return receipt(space, run.plan.task, (), outcome='failed', request={
            key: value for key, value in run.plan.arguments.items() if key != 'archive_folder'
        }, manifest={'failure': failure, 'journal': {'diagnostic_counts': {exc.code: 1}}})


def _outcome(children, failures, stopped=None):
    useful = any(child.outcome in {'succeeded', 'partial'} and (child.selection or child.manifest.get('value_proof') or child.dataset is not None) for child in children)
    statuses = {child.manifest['outcome'].get('coverage') for child in children}
    statuses.update(getattr(child.assessment, 'status', None) for child in children)
    if 'conflicted' in statuses:
        coverage = 'conflicted'
    elif stopped == 'unknown' or (useful and 'unknown' in statuses):
        coverage = 'unknown'
    elif not useful:
        coverage = 'none'
    elif failures or stopped or 'partial' in statuses or 'none' in statuses:
        coverage = 'partial'
    else:
        coverage = 'complete'
    if stopped:
        execution = stopped
    elif not useful or any(f['required'] for f in failures):
        execution = 'failed'
    elif coverage != 'complete':
        execution = 'partial'
    else:
        execution = 'succeeded'
    return {'execution': execution, 'coverage': coverage}


def execute(space, run):
    children, failures = [], []

    def finish(stopped=None):
        if run.progress.close_admission() and stopped is None:
            stopped = 'cancelled'
        outcome = _outcome(children, failures, stopped)
        manifest = {'outcome': outcome, 'failures': failures, 'children': [
            {'run_id': c.run_id, 'task': c.manifest['task']['name'], 'snapshot': c.snapshot_id,
             'ordinal': c.manifest['space_lineage']['ordinal']} for c in children]}
        if stopped == 'unknown':
            manifest['retry'] = 'reconcile_before_retry'
        manifest['batch_result_keys'] = list(dict.fromkeys(
            ref.key for child in children for ref in child._file_refs('result')))
        roles = {path: role for child in children for path, role in child.manifest['space_roles'].items()}
        return receipt(space, TASK, [r for c in children for r in c.selection], roles=roles,
                       children=children, request=run.plan.arguments, manifest=manifest)

    for i, (required, plan) in enumerate(run.plan.children):
        branch = run.child(plan, i)
        try:
            branch.check_cancelled()
            with run.progress.follow(branch.progress), branch.activate():
                child = _child(space, branch)
        except FileNotFoundError as exc:
            if exc.filename is not None:
                raise
            failures.append({'ordinal': i, 'error': str(exc), 'required': required, 'action': plan.task})
            continue
        except (TaskCancelled, StratboxError) as exc:
            state = 'cancelled' if isinstance(exc, TaskCancelled) else exc.outcome
            if state in {'cancelled', 'unknown'}:
                failures.append({'ordinal': i, 'error': state, 'required': required, 'action': plan.task})
                saved = finish(state)
                exc.batch_run_id = saved.run_id
                if hasattr(exc, 'add_note'):
                    exc.add_note(f'Open the batch receipt with space.open_result("sources_batch", "{saved.run_id}")')
            raise
        children.append(child)
        if child.outcome != 'succeeded':
            code = (child.manifest.get('failure') or {}).get('code')
            failures.append({'ordinal': i, 'error': code or child.outcome, 'required': required,
                             'run_id': child.run_id, 'action': plan.task})
            if child.outcome in {'cancelled', 'unknown'}:
                return finish(child.outcome)
            if code and not _member_failure(space._catalog.errors, code):
                raise ExecutionFailure(code, outcome=child.outcome)
    return finish()
