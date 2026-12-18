"""Bounded duration estimates over a registered, closed execution graph."""
from __future__ import annotations

from collections import Counter
from dataclasses import dataclass, replace
from heapq import heappop, heappush

from stratbox.core.execution.state.transitions import is_terminal

MAX_ESTIMATE_TASKS = 64
ESTIMATE_TTL_NS = 2_000_000_000


@dataclass(frozen=True, slots=True)
class EstimateJob:
    task_id: str
    predecessors: frozenset[str]
    claims: tuple[tuple[str, int], ...]
    lower_ns: int
    upper_ns: int
    active: bool = False


@dataclass(frozen=True, slots=True)
class RunEstimate:
    remaining_lower_ns: int
    remaining_upper_ns: int
    confidence: str
    reason: str
    state_revision: int
    sample_count: int
    age_ns: int
    sample_age_ns: int
    finalization_lower_ns: int
    finalization_upper_ns: int


def schedule_duration(jobs, capacities, *, percentile):
    """Simulate ready commands with bounded worker and resource capacities."""
    waiting = {job.task_id: job for job in jobs if not job.active}
    running, reserved, completed = [], Counter(), set()
    now = 0

    def start(job):
        reserved.update(dict(job.claims))
        estimate = job.lower_ns if percentile == 'p50' else job.upper_ns
        heappush(running, (now + estimate, job.task_id, job.claims))

    for job in jobs:
        if job.active:
            start(job)
    if any(amount > capacities[resource] for resource, amount in reserved.items()):
        return None

    while waiting or running:
        for key, job in tuple(waiting.items()):
            if (job.predecessors <= completed and all(
                    reserved[resource] + amount <= capacities[resource] for resource, amount in job.claims)):
                start(job)
                del waiting[key]
        if not running:
            return None
        now, task_id, claims = heappop(running)
        reserved.subtract(dict(claims))
        completed.add(task_id)
        while running and running[0][0] == now:
            _, task_id, claims = heappop(running)
            reserved.subtract(dict(claims))
            completed.add(task_id)
    return now


@dataclass(frozen=True, slots=True)
class TaskSample:
    key: str
    predecessors: frozenset[str]
    claims: tuple[tuple[str, int], ...]
    state: str
    generation: str | None
    started: int | None
    ended: int | None
    command_key: str
    acceptance_key: str


@dataclass(frozen=True, slots=True)
class EstimateSnapshot:
    now: int
    revision: int
    finalization_key: str
    finishing_since: int | None
    tasks: tuple[TaskSample, ...]
    activity: tuple
    capacities: tuple[tuple[str, int], ...]
    used: tuple[tuple[str, int], ...]


def capture_estimate(run, scheduler, activity, now):
    """Detach immutable observations while the coordinator holds its condition."""
    if len(run.tasks) > MAX_ESTIMATE_TASKS:
        return None
    pending = {key: task for key, task in run.tasks.items() if not is_terminal(task.state)}
    tasks, capacities = [], {}
    for key, task in pending.items():
        spec, runtime = task.spec, task.runtime
        if (task.descriptor.kind != 'command' or task.cancelled or spec.condition
                or spec.guards or spec.input_guards or task.state == 'waiting_shared'):
            return None
        claims = task.claims if task.state != 'pending' else scheduler.claims(spec)
        capacities.update((name, scheduler.capacity(name)) for name in claims)
        tasks.append(TaskSample(key, frozenset(dep for dep in spec.deps if dep in pending),
            tuple(claims.items()), task.state, task.physical_id, runtime.first_active_ns,
            runtime.invocation_ended_ns, run.command_timing_key(task, 'command'),
            run.command_timing_key(task, 'acceptance_tail')))
    return EstimateSnapshot(now, run.revision, run.finalization_timing_key(),
        run._finalization_started_ns if run.finishing else None,
        tuple(tasks), activity, tuple(capacities.items()), tuple(scheduler.used.items()))


def project_estimate(snapshot, history):
    """Compute intervals and resource schedules without access to live run state."""
    if snapshot is None:
        return None
    now = snapshot.now
    tail = history.interval(snapshot.finalization_key)
    if tail is None:
        return None
    rows = {generation: report.row(generation, command, consumers, now, producer)
            for report, generation, command, consumers, producer in snapshot.activity}
    jobs, intervals, active_claims = [], [tail], Counter()
    for task in snapshot.tasks:
        active = task.state != 'pending'
        full = history.interval(task.command_key)
        if full is None:
            return None
        intervals.append(full)
        lower, upper = full.p50, full.p90
        if task.state == 'running':
            stage = rows.get(task.generation)
            acceptance = history.interval(task.acceptance_key)
            if (stage is None or stage.estimate is None or acceptance is None
                    or stage.consumers != 1 or task.started is None):
                return None
            intervals.append(acceptance)
            elapsed = now - task.started
            lower = max(lower - elapsed, stage.estimate.remaining_ns + acceptance.p50)
            upper = max(upper - elapsed, stage.estimate.remaining_ns + acceptance.p90)
        elif active:
            if task.ended is not None:
                acceptance = history.interval(task.acceptance_key)
                if acceptance is None:
                    return None
                intervals.append(acceptance)
                lower, upper, elapsed = acceptance.p50, acceptance.p90, now - task.ended
            elif task.started is not None:
                elapsed = now - task.started
            else:
                return None
            if elapsed >= upper:
                return None
            lower, upper = max(0, lower - elapsed), upper - elapsed
        if active:
            active_claims.update(dict(task.claims))
        jobs.append(EstimateJob(task.key, task.predecessors, task.claims, lower, upper, active))
    if any(used > active_claims[resource] for resource, used in snapshot.used):
        return None
    if snapshot.finishing_since is not None:
        elapsed = now - snapshot.finishing_since
        if elapsed >= tail.p90:
            return None
        tail = replace(tail, p50=max(0, tail.p50 - elapsed), p90=tail.p90 - elapsed)
    capacities = dict(snapshot.capacities)
    lower = schedule_duration(jobs, capacities, percentile='p50')
    upper = schedule_duration(jobs, capacities, percentile='p90')
    if lower is None or upper is None:
        return None
    return RunEstimate(lower + tail.p50, max(lower, upper) + tail.p90, 'provisional',
        'comparable_history_and_resource_schedule', snapshot.revision,
        min(interval.sample_count for interval in intervals), 0,
        max(interval.age_ns for interval in intervals), tail.p50, tail.p90)
