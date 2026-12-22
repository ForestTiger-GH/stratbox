"""Lower admitted source obligations through the regular managed writer and Core."""
from __future__ import annotations

from collections import Counter
from dataclasses import asdict, dataclass
from threading import RLock

from stratbox.sdk._requests import logical
from stratbox.sdk.analytical.execution.progress import TaskCancelled
from stratbox.sdk.space.acquisition.failures import session_failed
from stratbox.sdk.space.execution import series
from stratbox.sdk.space.planning.goals import PAIR
from stratbox.sdk.space.planning.objectives import resolve_goals
from stratbox.sdk.space.planning.requirements import thaw, _ACQUIRE
from stratbox.sdk.space.planning.routes import project
from stratbox.sdk.space.results.receipts import receipt
from stratbox.shared.errors import StratboxError


@dataclass(frozen=True)
class Produced:
    refs: tuple
    keys: tuple
    dataset: object = None
    assessment: object = None
    failure: str = ''


class _Progress:
    """Expose requested and settled uses independently of the Core work counters."""
    def __init__(self, total):
        self._lock = RLock()
        self._counts = Counter(expected=total, settled=0, verified=0, rejected=0, shared=0)
        self.obligations = self.timings = self.units = self

    def summary(self):
        with self._lock:
            return dict(self._counts)

    def settle(self, verified, shared):
        with self._lock:
            self._counts['settled'] += 1
            self._counts['verified' if verified else 'rejected'] += 1
            self._counts['shared'] += int(shared)

    def groups(self):
        return {'goals': self.summary()}

    def progress(self):
        row = self.summary()
        return {'delivery': {'active': row['settled'] < row['expected']}}

    @property
    def fulfillment(self):
        return self.summary()

    def product_counts(self):
        return self.summary()


def _produce(space, run, unit, accepted, observations):
    run.check_cancelled()
    source = unit.source
    if unit.route.projected:
        members = unit.route.projected
        direct_read = source.records and not source.original and not source.derived
        for ref in members:
            run.check_cancelled()
            if ref in source.restore:
                space.store.restore(ref)
            # Direct readers already authenticate the exact bytes they consume.
            if not direct_read:
                space.store.verify(ref)
        keys = tuple(ref.key for ref in source.members)
        if unit.task == 'operation.records.open':
            restored = space.open_records(source.records[0], profile=unit.arguments['profile'],
                                          selection=unit.arguments['record_scope'], purpose=unit.goal.use)
            return Produced(members, keys, restored['dataset'], restored['assessment'])
        if direct_read:
            from stratbox.sdk.space.acquisition.records import records_dataset
            from stratbox.sdk.space.acquisition.sources import invoke
            with space.box() as box:
                restored = records_dataset(space, source.records[0], box=box)
                accepted_result = invoke(box, 'command.observations.validate', {'dataset': restored})
                return Produced(members, keys, accepted_result['dataset'], accepted_result.get('assessment'))
        if unit.task == PAIR:
            from stratbox.sdk.space.acquisition.population import pair_assessment
            assessment = pair_assessment(source.derived)
            parents = (r.parent_path for r in source.derived if r.parent_path)
            keys = tuple(dict.fromkeys((*keys, *parents)))
            return Produced(members, keys, assessment=assessment)
        return Produced(members, keys)

    arguments = thaw(unit.arguments)
    arguments['_observations'] = observations
    if unit.task in _ACQUIRE:
        refs = series.acquire(space, resolution=source, **arguments)
        return Produced(refs, tuple(r.key for r in refs))
    outputs = series.refresh(space, resolution=source, _accepted=accepted, **arguments)
    refs = tuple(r for key, group in outputs.items() if key.endswith('_refs') for r in group)
    return Produced(refs, tuple(r.key for r in refs), outputs.get('dataset'), outputs.get('assessment'))


def _describe(unit, index):
    method = unit.route
    operation = method.operation if method else unit.goal.operation or unit.task
    row = dict(goal_id=unit.goal.goal_id, ordinal=index, target=unit.target,
        requested_target=unit.goal.target, issue=unit.issue, output=unit.goal.output,
        select=list(unit.goal.select), retain=list(unit.goal.retain), use=unit.goal.use,
        operation=operation, variant=method.variant if method else '', action=unit.action,
        status=unit.action, reason=unit.reason, primary_keys=[], group_keys=[],
        alternatives=logical(unit.alternatives))
    if unit.source and unit.source.validation:
        ref, pin = unit.source.validation
        row.update(candidate=ref.key, candidate_sha256=ref.sha256, observation_pin=pin)
    if method:
        answer = method.answer
        row.update(joins=answer.joins, rejected=logical(answer.rejected), residual=logical(answer.residual))
        if answer.binding:
            row.update(steps=logical(answer.binding.steps), pending=list(answer.binding.pending),
                       estimated_cost=list(answer.binding.rank[1]))
    return row


def _outcome(rows, policy, stopped):
    verified = sum(row['status'] == 'verified' for row in rows)
    coverage = 'none' if not verified else 'complete' if verified == len(rows) else 'partial'
    if any(row['status'] == 'conflict' for row in rows):
        coverage = 'conflicted'
    if stopped == 'unknown':
        coverage = 'unknown'
    if stopped:
        execution = stopped
    elif not verified or verified < len(rows) and policy.coverage == 'complete':
        execution = 'failed'
    elif verified < len(rows):
        execution = 'partial'
    else:
        execution = 'succeeded'
    return dict(execution=execution, coverage=coverage, expected=len(rows), verified=verified,
                rejected=len(rows) - verified)


def _verify_projection(space, unit, produced):
    primary = project(produced.refs, unit.goal)
    if not primary or set(unit.goal.retain) - {ref.role for ref in produced.refs}:
        raise ValueError('space.incomplete_goal')
    if unit.issue and any(r.metadata.get('issue') != unit.issue for r in primary):
        raise ValueError('space.occurrence_changed')
    for ref in produced.refs:
        space.store.verify(ref)
    return primary


def execute_goals(space, run):
    plan = run.plan
    decision = resolve_goals(space, plan, check=run.check_cancelled)
    expected = getattr(run, 'witness', '')
    if expected and expected != decision.witness:
        raise ValueError('space.preview_changed')
    units = decision.units
    track = _Progress(len(units))
    run.progress.attach(track)
    results, rows, cached = {}, [], {}
    primary_keys = {}
    consumers = Counter(u.work_key for u in units if u.admissible)
    dataset = assessment = stopped = interrupted = None
    from stratbox.sdk.space.execution.staged import stage_conversions
    with run.segment_session(), stage_conversions(space):
        for index, unit in enumerate(units):
            row = _describe(unit, index)
            rows.append(row)
            shared = False
            try:
                if stopped:
                    row.update(status='skipped', reason=stopped)
                    continue
                run.check_cancelled()
                if not unit.admissible:
                    continue
                owner = units[unit.producer] if unit.producer is not None else unit
                key = unit.work_key
                shared = key in cached
                if shared:
                    producer, produced = cached[key]
                    row['shared_from'] = producer
                    row['source_observations'] = rows[producer].get('source_observations', [])
                else:
                    accepted = []
                    try:
                        row['source_observations'] = []
                        produced = _produce(space, run, owner, accepted, row['source_observations'])
                    except (ValueError, KeyError, OSError, StratboxError) as exc:
                        if session_failed(exc) or getattr(exc, 'outcome', None) in ('cancelled', 'unknown'):
                            raise
                        produced = Produced(tuple(accepted), tuple(ref.key for ref in accepted),
                            failure=getattr(exc, 'code', '') or type(exc).__name__)
                    if consumers[key] > 1:
                        # Keep only verified references and group evidence for later uses.
                        cached[key] = (index, Produced(produced.refs, produced.keys, failure=produced.failure))
                consumers[key] -= 1
                if not consumers[key]:
                    cached.pop(key, None)
                if produced.failure and not any(r.role == unit.goal.output for r in produced.refs):
                    row.update(status='failed', reason=produced.failure)
                    continue
                selected = _verify_projection(space, unit, produced)
                results.update((r.key, r) for r in produced.refs)
                primary_keys.update(dict.fromkeys(r.key for r in selected))
                row.update(status='verified', issue=selected[0].metadata.get('issue', unit.issue),
                           primary_keys=[r.key for r in selected], group_keys=list(produced.keys))
                if len(units) == 1:
                    dataset, assessment = produced.dataset, produced.assessment
            except (TaskCancelled, StratboxError) as exc:
                stopped = 'cancelled' if isinstance(exc, TaskCancelled) else exc.outcome
                row.update(status=stopped, reason=getattr(exc, 'code', '') or stopped)
                interrupted = exc
            except (ValueError, KeyError, OSError) as exc:
                row.update(status='failed', reason=str(exc)[:240])
            finally:
                track.settle(row['status'] == 'verified', shared)
    if run.progress.close_admission() and not stopped:
        stopped = 'cancelled'
    outcome = _outcome(rows, plan.policy, stopped)
    manifest = dict(goals=rows, goal_result_keys=list(primary_keys), outcome=outcome,
        inventory_witness=decision.witness, request_digest=plan.digest, work=run.progress.terminal_work())
    if stopped == 'unknown':
        manifest['retry'] = 'reconcile_before_retry'
    request = dict(goals=[asdict(g) for g in plan.goals], policy=asdict(plan.policy), **plan.arguments)
    result = receipt(space, plan.task, tuple(results.values()), manifest=manifest,
                     request=request, dataset=dataset, assessment=assessment)
    run.progress.finish(outcome, groups=track.groups(), confirmed=track.summary())
    if interrupted is not None:
        interrupted.space_run_id = result.run_id
        raise interrupted
    return result
