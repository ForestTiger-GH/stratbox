"""One bounded worker pool, resource claims and fair waiting tickets."""
from __future__ import annotations
from stratbox.shared.errors.failures import ExecutionFailure

from concurrent.futures import ThreadPoolExecutor


class Scheduling:
    def __init__(self, settings):
        self.settings = settings
        self.pool = ThreadPoolExecutor(max_workers=settings.max_workers, thread_name_prefix='stratbox')
        self.used = {}
        self.next_ticket = 0

    def capacity(self, resource):
        return self.settings.max_workers if resource == "worker" else self.settings.capacities.get(resource, 1)


    def claims(self, task):
        if getattr(task.spec, "kind", "command") != "command":
            return {}
        claims = dict(getattr(task.spec.command, "resources", {}) or {})
        if any(type(amount) is not int or amount < 0 for amount in claims.values()):
            raise ExecutionFailure("resource.invalid_claim")
        claims["worker"] = 1
        return claims


    def reservation_waiter(self, runs):
        waiting = [task for run in runs.values() for task in run.tasks.values()
            if task.state == "pending" and task.wait_ticket is not None and not task.cancelled and not run.cancel.is_set()]
        return min(waiting, key=lambda task: task.wait_ticket) if waiting else None


    def release(self,task):
        claims,task.claims = task.claims,{}
        for resource,amount in claims.items(): self.used[resource] -= amount


