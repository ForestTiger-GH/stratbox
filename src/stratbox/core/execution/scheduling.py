"""One bounded worker pool, resource claims and fair waiting tickets."""
from __future__ import annotations
from stratbox.shared.errors.failures import ExecutionFailure

from concurrent.futures import ThreadPoolExecutor
from threading import Lock
from time import monotonic
from stratbox.actions.model.stages import ACTION_STAGES


class Scheduling:
    def __init__(self, settings):
        self.settings = settings
        self.pool = ThreadPoolExecutor(max_workers=settings.max_workers, thread_name_prefix='stratbox')
        self.used = {}
        self.resource_revision = 0
        self.next_ticket = 0
        self._metrics_lock = Lock()
        self._active_resources, self._peak_resources = {}, {}
        self._work_seconds, self._completed_work = {}, {}
        self._metric_resources = frozenset(settings.capacities) | {'worker'}

    def submit(self, phase, claims, operation, *args):
        """Measure actual worker occupation, including exceptional completion.

        Reservations remain separate from work that has entered a worker.
        Durations are summed per physical invocation and may overlap in time.
        Resource and phase labels are bounded by configuration and vocabulary.
        """
        phase = phase if phase in ACTION_STAGES | {'input_preparation', 'acceptance'} else 'other'
        resources = {}
        for resource, amount in claims.items():
            name = resource if resource in self._metric_resources else 'other'
            resources[name] = resources.get(name, 0) + amount
        return self.pool.submit(self._observed, phase, resources, operation, args)

    def _observed(self, phase, resources, operation, args):
        started = monotonic()
        with self._metrics_lock:
            for name, amount in resources.items():
                active = self._active_resources.get(name, 0) + amount
                self._active_resources[name] = active
                self._peak_resources[name] = max(self._peak_resources.get(name, 0), active)
        try:
            return operation(*args)
        finally:
            elapsed = monotonic() - started
            with self._metrics_lock:
                for name, amount in resources.items():
                    self._active_resources[name] -= amount
                self._work_seconds[phase] = self._work_seconds.get(phase, 0.0) + elapsed
                self._completed_work[phase] = self._completed_work.get(phase, 0) + 1

    def statistics(self):
        """Return lifetime physical counters without retaining tasks or values."""
        with self._metrics_lock:
            return {
                'active_workers': self._active_resources.get('worker', 0),
                'peak_workers': self._peak_resources.get('worker', 0),
                'active_resources': dict(self._active_resources),
                'peak_resources': dict(self._peak_resources),
                'work_seconds_by_phase': dict(self._work_seconds),
                'completed_work_by_phase': dict(self._completed_work),
            }

    def capacity(self, resource):
        return self.settings.max_workers if resource == "worker" else self.settings.capacities.get(resource, 1)


    def claims(self, spec):
        if getattr(spec, "kind", "command") != "command":
            return {}
        claims = dict(getattr(spec.command, "resources", {}) or {})
        if any(type(amount) is not int or amount < 0 for amount in claims.values()):
            raise ExecutionFailure("resource.invalid_claim")
        claims["worker"] = 1
        return claims


    def reservation_waiter(self, runs):
        waiting = [task for run in runs.values() for task in run.tasks.values()
            if task.state == "pending" and task.wait_ticket is not None and run.requests_execution(task.spec.task_id)]
        return min(waiting, key=lambda task: task.wait_ticket) if waiting else None


    def issue_ticket(self):
        self.next_ticket += 1
        return self.next_ticket


    def acquire(self, claims):
        owned = dict(claims)
        for resource, amount in owned.items():
            self.used[resource] = self.used.get(resource, 0) + amount
        if owned:
            self.resource_revision += 1
        return owned


    def release(self, claims):
        for resource, amount in claims.items():
            self.used[resource] -= amount
        if claims:
            self.resource_revision += 1
            claims.clear()
