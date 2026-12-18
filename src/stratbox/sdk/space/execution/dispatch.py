"""Dispatch only prepared plans inside an active managed run."""
from __future__ import annotations
from stratbox.sdk.space.session import ManagedRun, new_progress
from stratbox.sdk.space.planning.requirements import _ACQUIRE, _REFRESH
from stratbox.sdk.space.results.receipts import receipt


class ManagedExecution:
    def _execute(self, plan, *, observe=None, progress=None):
        self._plan(plan, {})
        run = ManagedRun(self, plan, progress or new_progress(plan.task), observe)
        if self._execution_depth:
            raise RuntimeError('A nested task must borrow the active managed run.')
        self._publisher_access = self._index_pool.begin(plan, preview=False)
        self._execution_depth = 1
        try:
            with run.activate():
                result = self._dispatch(run)
                if hasattr(result, 'manifest'):
                    run.progress.finish(result.manifest['outcome'])
                return result
        finally:
            self._execution_depth = 0
            self._publisher_access = None
            self._index_pool.close()

    def _dispatch(self, run):
        from stratbox.sdk.space.planning.requirements import thaw
        run.check_cancelled()
        task, args = run.plan.task, thaw(run.plan.arguments)
        if task == 'universe.integrate':
            return self.universe.integrate(**args)
        if task == 'sources_batch':
            from stratbox.sdk.space.execution.batch import execute
            return execute(self, run)
        if task in _REFRESH | _ACQUIRE:
            result = self._series(task, args)
            run.progress.close_admission()
            return result
        from stratbox.sdk.space.execution.analytical import run_analytical
        return run_analytical(self, task, args, run.observe, run.progress)

    def _series(self, task, args):
        from stratbox.sdk.space.execution import series
        from stratbox.sdk.space.planning.inventory import InventoryAccess
        from stratbox.sdk.space.planning.resolution import resolve_series
        resolution = resolve_series(task, args, InventoryAccess(self))
        if task in _ACQUIRE:
            refs = series.acquire(self, resolution=resolution, **args)
            return receipt(self, task, refs, request=args)
        result = series.refresh(self, resolution=resolution, **args)
        refs = tuple(r for key, group in result.items() if key.endswith('_refs') for r in group)
        return receipt(self, task, refs, request=args, dataset=result['dataset'], assessment=result['assessment'])
