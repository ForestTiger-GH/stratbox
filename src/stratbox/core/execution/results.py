"""Public result snapshots, scoped handles and independently releasable values."""
from __future__ import annotations
from collections.abc import Mapping
from concurrent.futures import FIRST_COMPLETED, wait
from dataclasses import replace
from stratbox.shared.data.expectations.fulfillment import fulfillment_page
from threading import RLock
from types import MappingProxyType
from stratbox.shared.errors import DiagnosticLocation
from stratbox.shared.errors.failures import ExecutionFailure
from stratbox.shared.data.codecs.isolation import isolate
from stratbox.core.observability.diagnostics import diagnostic_for
from stratbox.core.execution.estimation import RunEstimate
from stratbox.core.execution.progress import ObligationProgressSnapshot, ProgressSnapshot, ScopeProgressSnapshot
from stratbox.core.execution.activity import ActivitySnapshot
from stratbox.core.execution.state.snapshots import ProgressGroup, WorkloadSnapshot
from stratbox.core.execution.work_accounting import WorkAccountingSnapshot


class _OutputView(Mapping):
    def __init__(self, result): self._result = result
    def __iter__(self):
        with self._result._lock:
            return iter(tuple(self._result._outputs))
    def __len__(self):
        with self._result._lock:
            return len(self._result._outputs)
    def __getitem__(self, name):
        with self._result._lock:
            if self._result._closed: raise ExecutionFailure('value.result_closed')
            if name not in self._result._outputs: raise KeyError(name)
            return self._result.output(name)


class RunResult:
    """Detached metadata plus a single release capability for retained outputs."""
    def __init__(self, *, run_id, action_id, binding, error_catalog, outcome, outputs, diagnostics,
                 scopes, effects, effect_ids, unresolved_effect_ids, resources, failure_refs,
                 diagnostics_omitted_count, accepted_keys, accepted_uses, release, fulfillment_snapshot=((), (), 0)):
        self.run_id, self.action_id, self.binding = run_id, action_id, binding
        self.intent_id, self.plan_identity = binding.intent_id, binding.plan_identity
        self.catalog_identity, self.binding_id = binding.catalog_identity, binding.binding_id
        self.error_catalog, self.outcome, self.failure_refs = error_catalog, outcome, tuple(failure_refs)
        self._outputs, self.scopes = dict(outputs), MappingProxyType(dict(scopes))
        self.outputs = _OutputView(self)
        self.effects, self.effect_ids = MappingProxyType(dict(effects)), tuple(effect_ids)
        self.unresolved_effect_ids = tuple(unresolved_effect_ids)
        self.diagnostics = tuple(diagnostics)
        self.diagnostics_omitted_count = diagnostics_omitted_count
        self.diagnostics_truncated = bool(diagnostics_omitted_count)
        self.resources = MappingProxyType(dict(resources))
        self._accepted_keys = set(accepted_keys)
        self.accepted_uses = MappingProxyType({name: tuple(refs) for name, refs in accepted_uses.items()})
        self._release, self._closed, self._lock = release, False, RLock()
        self._work_accounting: WorkAccountingSnapshot | None = None
        self._fulfillment_snapshot = fulfillment_snapshot

    @property
    def diagnostic_codes(self): return tuple(value.code for value in self.diagnostics)

    @property
    def work_accounting(self) -> WorkAccountingSnapshot:
        """Return the immutable accounting summary captured at run publication."""
        snapshot = self._work_accounting
        if snapshot is None:
            raise RuntimeError('Work accounting is available after result publication')
        return snapshot

    def _set_work_accounting(self, snapshot: WorkAccountingSnapshot):
        if self._work_accounting is not None:
            raise RuntimeError('Work accounting has already been published')
        self._work_accounting = snapshot

    def fulfillment(self, scope_id=None, *, offset=0, limit=100, max_bytes=65536):
        return _fulfillment_page(self._fulfillment_snapshot, scope_id, offset, limit, max_bytes,
                                 availability='not_recorded')

    @property
    def has_fulfillment(self):
        return bool(self._fulfillment_snapshot[0])

    def diagnostic(self, diagnostic_id):
        for occurrence in self.diagnostics:
            if occurrence.diagnostic_id == diagnostic_id: return occurrence
        raise KeyError(diagnostic_id)

    def require(self):
        if self.outcome != 'succeeded':
            retained = {item.diagnostic_id: item for item in self.diagnostics}
            occurrence = next((retained[ref] for ref in self.failure_refs if ref in retained), None)
            if occurrence is None:
                occurrence = diagnostic_for('execution.result_unsuccessful', catalog=self.error_catalog,
                    location=DiagnosticLocation(action_id=self.action_id, run_id=self.run_id,
                        stage='execution', intent_id=self.intent_id),
                    outcome=self.outcome, cause_refs=self.failure_refs)
            raise ExecutionFailure(occurrence, outcome=self.outcome if self.outcome in {'failed','unknown','cancelled','partial'} else 'failed')
        return self

    def output(self, name='value'):
        with self._lock:
            if self._closed: raise ExecutionFailure('value.result_closed')
            if name not in self._outputs and name == 'value' and len(self._outputs) == 1:
                return isolate(next(iter(self._outputs.values())))
            return isolate(self._outputs[name])

    def accepted_use(self, name='value'):
        """Return the exact committed use of a single logical result."""
        if name not in self.accepted_uses and name == 'value' and len(self.accepted_uses) == 1:
            refs = next(iter(self.accepted_uses.values()))
        else:
            refs = self.accepted_uses[name]
        if len(refs) != 1:
            raise ExecutionFailure('acceptance.exact_use_required')
        return refs[0]

    def close(self):
        with self._lock:
            if self._closed: return
            release = self._release
            self._closed = True
            self._outputs.clear()
            self._accepted_keys.clear()
            self._release = None
        release()

    def __enter__(self): return self
    def __exit__(self, *_): self.close()


class RunHandle:
    """One run's wait, cancellation and snapshot capabilities."""
    def __init__(self, run_id, future, *, cancel, snapshot, workload_snapshot, progress, work_accounting, activity,
                 action_id, execution_domain_id, scope_progress, obligation_progress, delivery_progress, estimate,
                 fulfillment=None):
        self.run_id, self._future = run_id, future
        self.action_id, self.execution_domain_id = action_id, execution_domain_id
        self._scope_progress, self._obligation_progress = scope_progress, obligation_progress
        self._delivery_progress, self._estimate = delivery_progress, estimate
        self._cancel, self._snapshot = cancel, snapshot
        self._workload_snapshot = workload_snapshot
        self._progress = progress
        self._fulfillment = fulfillment
        self._work_accounting = work_accounting
        self._activity = activity
    def result(self, timeout=None): return self._future.result(timeout=timeout)
    def done(self): return self._future.done()
    @staticmethod
    def wait_any(handles, timeout=None):
        """Wait in the caller's thread for at least one settled run.

        Return every currently completed handle in the supplied selection. An
        empty result means the timeout expired, or the selection was empty.
        Observing completion does not consume, close or cancel any result.
        """
        selected = tuple(handles)
        if not selected:
            return ()
        completed, _ = wait((handle._future for handle in selected),
                            timeout=timeout, return_when=FIRST_COMPLETED)
        return tuple(handle for handle in selected if handle._future in completed)
    def cancel(self, scope_id=None): return self._cancel(scope_id)
    def snapshot(self): return self._snapshot()

    def fulfillment(self, scope_id=None, *, offset=0, limit=100, max_bytes=65536):
        if self.done():
            return self.result().fulfillment(scope_id, offset=offset, limit=limit, max_bytes=max_bytes)
        snapshot = self._fulfillment(scope_id) if self._fulfillment is not None else ((), (), 0)
        return _fulfillment_page(snapshot, scope_id, offset, limit, max_bytes, availability='pending')

    def workload_snapshot(self) -> WorkloadSnapshot:
        """Read the run's logical command counts and expansion state."""
        return self._workload_snapshot()

    def progress(
        self, *, group_by: ProgressGroup | None = 'stage', key: str | None = None,
        offset: int = 0, limit: int = 100,
    ) -> ProgressSnapshot:
        """Read the run summary and an optional bounded page of command groups."""
        return self._progress(group_by=group_by, key=key, offset=offset, limit=limit)

    def scope_progress(self, parent_id=None, *, offset=0, limit=50) -> ScopeProgressSnapshot:
        """Read only the registered direct children of one display scope."""
        return self._scope_progress(parent_id, offset=offset, limit=limit)

    def obligation_progress(self, scope_id=None, *, offset=0, limit=50) -> ObligationProgressSnapshot:
        """Read the operational inventory without retrieving evidence payloads."""
        return self._obligation_progress(scope_id, offset=offset, limit=limit)

    def estimate(self) -> RunEstimate | None:
        """Read a provisional completion interval when comparable timing supports one."""
        return self._estimate()

    def delivery_progress(self) -> dict:
        """Read recorded delivery counts independently of logical completion."""
        return self._delivery_progress()

    def work_accounting(
        self, *, group_by: ProgressGroup | None = 'stage', key: str | None = None,
        offset: int = 0, limit: int = 100,
    ) -> WorkAccountingSnapshot:
        """Read work counts and timing, including after this run's result closes."""
        return self._work_accounting(group_by=group_by, key=key, offset=offset, limit=limit)

    def activity(self, *, offset: int = 0, limit: int = 50) -> ActivitySnapshot:
        """Read a bounded page of active physical stages for this run."""
        return self._activity(offset=offset, limit=limit)


def _fulfillment_page(snapshot, scope_id, offset, limit, max_bytes, *, availability):
    records, references, version = snapshot
    page = fulfillment_page(records, scope_id=scope_id, offset=offset, limit=limit,
        max_bytes=max_bytes, version=version, availability=availability)
    if not page.records:
        return page
    scope_refs = dict(references)
    return replace(page, availability='recorded',
        publication_refs=tuple(dict.fromkeys(scope_refs[record.scope_id] for record in page.records)))
