"""Bounded local capacity policy and independent owner maintenance."""
import shutil
from stratbox.shared.errors import StratboxValueError

def _commands(plan):
    """Visit finite authored templates for admission only; never expand work."""
    from stratbox.actions.plan.models import CommandTask, MapTask, RepeatTask, DispatchTask
    for task in plan.tasks:
        if isinstance(task, CommandTask):
            yield task
        elif isinstance(task, (MapTask, RepeatTask)):
            yield from _commands(task.template)
        elif isinstance(task, DispatchTask):
            for alternative in task.alternatives.values():
                yield from _commands(alternative)


def admit_profile(profile, context):
    from stratbox.shared.errors.failures import ExecutionFailure
    from stratbox.core.execution.admission.binding import AdmissionDecision
    plan = context.plan
    if profile._closed:
        raise ExecutionFailure('profile.closed')
    if context.effect is not None:
        from stratbox.shared.data.codecs.identity import fingerprint
        previous = profile.providers['effect_state'].get(context.effect.effect_id)
        if (previous is not None and previous.status in {'unknown', 'confirmed'}
                and previous.kind == context.effect.kind
                and previous.resource == context.effect.resource
                and fingerprint(previous.intent) == context.effect.intent_identity):
            # Its durable claim already reserves settlement space. Reuse or
            # reconciliation must remain available below the new-work reserve.
            return AdmissionDecision.accept(context)
    # Receipt reconciliation consumes already reserved settlement capacity.
    # Blocking it at a low watermark would prevent the recovery that frees
    # that capacity. New claims still pass the effect owner's atomic gate.
    recovery_commands = {'command.artifact.reconcile', 'command.notification.reconcile'}
    if plan.tasks and all(getattr(task, 'kind', None) == 'command'
                          and task.command.id in recovery_commands for task in plan.tasks):
        return AdmissionDecision.accept(context)
    for root in (profile.directory, profile.artifact_root, profile.dataset_root):
        if shutil.disk_usage(root).free < profile.limits.min_free_bytes:
            raise ExecutionFailure('profile.settlement_disk_reserve')
    usage = profile.providers['source_state'].storage_usage()
    if (usage['hot_records'] + profile.limits.projection_reserve_records >= usage['max_hot_records']
            or usage['hot_bytes'] + profile.limits.projection_reserve_bytes >= usage['max_hot_bytes']):
        raise ExecutionFailure('profile.projection_maintenance_required')
    # The effect owner atomically reserves each unknown receipt's maximum
    # terminal body at begin; settled work can complete below this threshold.
    effects = profile.providers['effect_state'].usage()
    effectful = context.effect is not None or any(task.command.effects for task in _commands(plan))
    if effectful and effects.get('effective_hot_bytes', effects['hot_bytes']) >= effects['max_hot_bytes']:
        raise ExecutionFailure('profile.effect_maintenance_required')
    return AdmissionDecision.accept(context)

def maintain_profile(profile, *, disposition='archive', through=None, max_pages=10, page_limit=1000, prune_through=None,
             retire_current_accepted_ids=(), protected_accepted_ids=(), protected_authority=(),
             retire_persistent=False):
    """Bound projection, effect-body and journal maintenance independently."""
    from stratbox.core.storage.source_state import SourceStateRetention
    if type(max_pages) is not int or not 1 <= max_pages <= 1000 or type(page_limit) is not int or not 1 <= page_limit <= 10000:
        raise StratboxValueError('profile.maintenance_limit_invalid')
    from stratbox.core.observability.projections import SourceStateIndex
    checkpoint = SourceStateIndex(profile.providers['source_state']).advance(
        profile.journal, max_pages=max_pages, page_limit=page_limit)
    through = checkpoint.applied_through if through is None else through
    reports = []
    for _ in range(max_pages):
        report = profile.providers['source_state'].maintain(stream_id=profile.journal.stream_id,
            policy=SourceStateRetention(through, disposition, page_limit,
                retire_persistent=retire_persistent, protected_accepted_ids=protected_accepted_ids,
                protected_authority=protected_authority, retire_current_accepted_ids=retire_current_accepted_ids))
        reports.append(report)
        if not report.has_more:
            break
    effects = profile.providers['effect_state']
    archived_effects = 0
    for status in ('confirmed', 'rejected'):
        page = effects.page(limit=page_limit, status=status, archived=False)
        if page:
            effects.archive(tuple(item['effect_id'] for item in page))
            archived_effects += len(page)
    archived = profile.journal.archive(through, max_segments=max_pages)
    pruned = profile.journal.prune(prune_through, max_segments=max_pages) if prune_through is not None else None
    return {'projection': tuple(reports), 'effect_receipts_archived': archived_effects,
            'journal_archive': archived, 'journal_prune': pruned, 'usage': profile.usage()}
