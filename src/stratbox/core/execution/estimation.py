"""Bounded duration estimates over a registered, closed execution graph."""
from __future__ import annotations

from collections import Counter
from dataclasses import dataclass
from heapq import heappop, heappush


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
