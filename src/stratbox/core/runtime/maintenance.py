"""Bounded local capacity policy and independent owner maintenance."""
from contextlib import nullcontext
from pathlib import Path
import shutil
from stratbox.shared.errors import StratboxValueError


def physical_usage(profile):
    """Report each actual volume once and SQLite sidecars separately."""
    volumes = {}
    for root in (profile.directory, profile.artifact_root, profile.dataset_root):
        path = Path(root)
        while not path.exists():
            path = path.parent
        device = path.stat().st_dev
        usage = shutil.disk_usage(path)
        if device not in volumes:
            volumes[device] = {'volume_id': device, 'roots': [], 'free_bytes': usage.free,
                               'total_bytes': usage.total}
        volumes[device]['roots'].append(str(root))
        # Independent probes can observe intervening writes. Keep the most
        # conservative sample instead of summing the same filesystem space.
        volumes[device]['free_bytes'] = min(volumes[device]['free_bytes'], usage.free)
    database_bytes = wal_bytes = shared_memory_bytes = 0
    for relative in ('source-state.sqlite', 'journal/ledger.sqlite',
                     'effects/effects.sqlite', 'notifications/dispatch.sqlite'):
        path = profile.directory / relative
        database_bytes += path.stat().st_size if path.exists() else 0
        wal, shared = Path(str(path) + '-wal'), Path(str(path) + '-shm')
        wal_bytes += wal.stat().st_size if wal.exists() else 0
        shared_memory_bytes += shared.stat().st_size if shared.exists() else 0
    objects = profile.store.usage()['object_bytes']
    return {'volumes': tuple({**entry, 'roots': tuple(entry['roots'])} for entry in volumes.values()),
            'database_bytes': database_bytes, 'wal_bytes': wal_bytes,
            'shared_memory_bytes': shared_memory_bytes,
            'object_bytes': objects,
            'owner_database_bytes': database_bytes + wal_bytes + shared_memory_bytes,
            'owner_accounted_bytes': database_bytes + wal_bytes + shared_memory_bytes + objects}


def _pressure(profile, dimension, used, capacity):
    """Separate admission stop and resume thresholds to avoid oscillation."""
    with profile._capacity_lock:
        if dimension in profile._backpressure:
            if used <= capacity * profile.limits.admission_low_watermark:
                profile._backpressure.discard(dimension)
        elif used >= capacity * profile.limits.admission_high_watermark:
            profile._backpressure.add(dimension)
        return dimension in profile._backpressure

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
    if plan.tasks and all(getattr(task, 'kind', None) == 'command'
                          and task.command.settlement_only for task in plan.tasks):
        return AdmissionDecision.accept(context)
    physical = physical_usage(profile)
    for volume in physical['volumes']:
        if volume['free_bytes'] < profile.limits.min_free_bytes:
            raise ExecutionFailure('profile.settlement_disk_reserve')
    if _pressure(profile, 'physical', physical['owner_accounted_bytes'], profile.limits.max_owner_physical_bytes):
        raise ExecutionFailure('profile.physical_maintenance_required')
    checkpoint = profile.journal.checkpoint()
    applied = profile.providers['source_state'].checkpoint(profile.journal.stream_id)
    backlog = checkpoint.tail - (applied.applied_through if applied else 0)
    if _pressure(profile, 'projection_backlog', backlog, profile.limits.max_projection_backlog):
        raise ExecutionFailure('profile.projection_backlog_exhausted')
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

def preview_maintenance(profile, *, policy=None):
    """Return a finite proposal bound to the exact visible owner generations."""
    from stratbox.core.runtime.profiles.contracts import MaintenancePolicy
    from stratbox.core.storage.checkpoints import metadata
    from stratbox.shared.data.codecs.identity import fingerprint
    from stratbox.shared.errors.failures import ExecutionFailure
    if profile._closed:
        raise ExecutionFailure('profile.closed')
    policy = policy or MaintenancePolicy()
    if not isinstance(policy, MaintenancePolicy):
        raise StratboxValueError('profile.maintenance_policy_invalid')
    owners = {'journal': profile.store.recovery_metadata(),
              'projection': profile.providers['source_state'].recovery_metadata(),
              'effects': profile.providers['effect_state'].recovery_metadata(),
              'notifications': profile.providers['notification_state'].recovery_metadata()}
    blocked = _retirement_blockers(profile, policy)
    return {'preview_id': fingerprint(metadata((policy, owners))),
            'policy': policy, 'canonical_retirements': len(policy.retire_accepted_uses),
            'group_retirements': len(policy.retire_groups), 'blocked_roots': blocked,
            'observation_proof_retirements': len(policy.retire_observation_proofs),
            'conditional': bool(policy.retire_accepted_uses or policy.retire_groups or policy.retire_observation_proofs),
            'usage': profile.usage()}


def _retirement_blockers(profile, policy):
    canonical = bool(policy.retire_accepted_uses or policy.retire_groups or policy.retire_observation_proofs)
    if not canonical and policy.prune_through is None:
        return {}
    # Until an exact cross-owner link exists, a pending external obligation
    # conservatively protects the canonical graph. A fresh occurrence ID can
    # never be used to bypass this barrier.
    unknown = profile.providers['effect_state'].usage()['unknown_receipts'] if canonical else 0
    notifications = profile.providers['notification_state'].recovery_metadata()
    pending = notifications['pending_count'] if canonical else 0
    notification_cursors = (sum(item['stream_id'] != profile.journal.stream_id or item['sequence'] < policy.prune_through
        for item in notifications['subscriptions']) if policy.prune_through is not None else 0)
    active = (len(profile._session.protected_accepted_uses(policy.retire_accepted_uses))
              if profile._session is not None and policy.retire_accepted_uses else 0)
    state = profile.providers['source_state']
    evidence = profile.store.evidence
    protected = set(policy.protected_accepted_ids)
    indexed = explicit = 0
    for ref in policy.retire_accepted_uses:
        from stratbox.shared.data.state_evidence import AuthorityQuery
        if evidence.authority(AuthorityQuery('source_use', 'retention.check', ref)).status == 'retired':
            continue
        evidence.accepted_record(ref)
        indexed += state.result(ref) is not None
        explicit += ref.accepted_value_id in protected
    observations = sum(state.observation_proof_referenced(ref) for ref in policy.retire_observation_proofs)
    return {name: count for name, count in (('effect_unsettled', unknown), ('notification_pending', pending),
            ('projection', indexed), ('explicit_pin', explicit), ('observation', observations),
            ('runtime_active', active), ('notification_cursor', notification_cursors)) if count}


def maintain_profile(profile, *, policy=None, max_pages=10, page_limit=1000,
                     expected_preview=None, timeout=60):
    """Take one quiescent profile cut before changing retention horizons."""
    from stratbox.shared.errors.failures import ExecutionFailure
    if profile._closed:
        raise ExecutionFailure('profile.closed')
    from stratbox.core.runtime.profiles.contracts import MaintenancePolicy
    policy = policy or MaintenancePolicy()
    if not isinstance(policy, MaintenancePolicy):
        raise StratboxValueError('profile.maintenance_policy_invalid')
    if (policy.retire_accepted_uses or policy.retire_groups or policy.retire_observation_proofs) and expected_preview is None:
        raise StratboxValueError('profile.maintenance_preview_required')
    pause = profile._session.admission_pause(timeout=timeout) if profile._session is not None else nullcontext()
    with pause:
        if expected_preview is not None and preview_maintenance(profile, policy=policy)['preview_id'] != expected_preview:
            raise StratboxValueError('profile.maintenance_preview_expired')
        blockers = _retirement_blockers(profile, policy)
        if any(name != 'projection' for name in blockers):
            raise StratboxValueError('profile.maintenance_retention_protected')
        return _maintain_quiescent(profile, policy=policy, max_pages=max_pages, page_limit=page_limit)


def _maintain_quiescent(profile, *, policy, max_pages, page_limit):
    """Bound projection, effect-body and journal maintenance independently."""
    from stratbox.core.runtime.source_projection import advance_source_state
    from stratbox.core.storage.source_state import SourceStateRetention
    if type(max_pages) is not int or not 1 <= max_pages <= 1000 or type(page_limit) is not int or not 1 <= page_limit <= 10000:
        raise StratboxValueError('profile.maintenance_limit_invalid')
    before = profile.usage()
    store = profile.store
    journal, evidence = store.journal, store.evidence
    state = profile.providers['source_state']
    reconcile_capacity = store.capacity.reconcile_projection_capacity
    checkpoint = advance_source_state(state, journal, evidence, reconcile_capacity,
        max_pages=max_pages, page_limit=page_limit)
    through = checkpoint.applied_through if policy.through is None else policy.through
    reports = []
    for _ in range(max_pages):
        report = state.maintain(stream_id=journal.stream_id,
            policy=SourceStateRetention(through, policy.disposition, page_limit,
                retire_persistent=policy.retire_persistent, protected_accepted_ids=policy.protected_accepted_ids,
                retire_current_accepted_ids=policy.retire_current_accepted_ids))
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
    state.validate_integrity()
    store.validate_integrity()
    if _retirement_blockers(profile, policy):
        raise StratboxValueError('profile.maintenance_retention_protected')
    retired_uses = store.retire_accepted(policy.retire_accepted_uses) if policy.retire_accepted_uses else 0
    if profile._session is not None and policy.retire_accepted_uses:
        # Canonical retirement also removes derivative qualifications in this
        # session before admission resumes. Repeat this on an idempotent retry
        # even when the durable retirement transaction was already committed.
        profile._session.invalidate_accepted_uses(policy.retire_accepted_uses)
    if retired_uses:
        checkpoint = advance_source_state(state, journal, evidence, reconcile_capacity,
            max_pages=max_pages, page_limit=page_limit)
        if checkpoint.applied_through != journal.checkpoint().tail:
            raise StratboxValueError('profile.retirement_projection_incomplete')
    archived = journal.archive(through, max_records=max_pages * page_limit)
    pruned = (journal.prune(policy.prune_through, max_records=max_pages * page_limit)
              if policy.prune_through is not None else None)
    retired_groups = sum(store.retire_group(group) for group in policy.retire_groups)
    retired_observations = (store.retire_observation_proofs(policy.retire_observation_proofs)
                            if policy.retire_observation_proofs else 0)
    collected = store.collect_objects(limit=page_limit) if policy.collect_objects else None
    after = profile.usage()
    return {'projection': tuple(reports), 'effect_receipts_archived': archived_effects,
            'journal_archive': archived, 'journal_prune': pruned,
            'objects': collected,
            'accepted_uses_retired': retired_uses, 'acceptance_groups_retired': retired_groups,
            'observation_proofs_retired': retired_observations,
            'through': through, 'before': before, 'usage': after,
            'remaining_projection_backlog': after['projection_backlog'],
            'remaining_work': bool(reports[-1].has_more or after['projection_backlog']
                or archived.archived_through < through
                or policy.prune_through is not None and pruned.retained_after < policy.prune_through),
            'blocked_roots': {},
            'pending_obligations': {'unknown_effects': after['effects']['unknown_receipts'],
                                    'notifications': after['notifications']['pending_count']}}
