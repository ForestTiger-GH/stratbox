"""Public run handles and independently owned, explicitly closable results."""
from __future__ import annotations

from collections.abc import Mapping
from types import MappingProxyType

from .errors import ExecutionFailure
from .owned_values import _isolate, _value_keys


class _OutputView(Mapping):
    def __init__(self, result): self._result = result
    def __iter__(self): return iter(self._result._outputs)
    def __len__(self): return len(self._result._outputs)
    def __getitem__(self, name):
        if name not in self._result._outputs: raise KeyError(name)
        return self._result.output(name)


class RunResult:
    def __init__(self, service, run, outcome, outputs, diagnostics, scopes, retention_charge):
        self._service, self._run = service, run
        self.run_id, self.outcome = run.run_id, outcome
        self.action_id = run.action_id
        self.binding = run.binding
        self.intent_id = run.binding.intent_id
        self.plan_identity = run.binding.plan_identity
        self.catalog_identity = run.binding.catalog_identity
        self.binding_id = run.binding.binding_id
        self.error_catalog = run.error_catalog
        self.failure_refs = run.failure_refs
        self._outputs, self.scopes = dict(outputs), MappingProxyType(dict(scopes))
        self.outputs = _OutputView(self)
        self._closed = False
        self._retention_charge = retention_charge
        effects,unresolved = {},[]
        for key in run.effect_ids:
            try: receipt=service.lookup_effect(key)
            except Exception as error:
                receipt=service._effects.get(key)
                cause=service._record_failure(run,error,stage='effect_lookup',emergency=True,emit=False)
                service._retain_diagnostic(run, service._diagnostic(run,'effect.lookup_unavailable',
                    stage='effect_lookup',cause_refs=(cause.diagnostic_id,)), emergency=True, emit=False)
            if receipt is None: unresolved.append(key)
            else: effects[key]=receipt
        self.effect_ids=tuple(run.effect_ids)
        self.unresolved_effect_ids=tuple(unresolved)
        self.effects=MappingProxyType(effects)
        self.diagnostics=tuple({value.diagnostic_id:value for value in (*diagnostics,*run.diagnostics)}.values())
        self.diagnostics_omitted_count=getattr(run.diagnostics,'omitted_count',0)
        self.diagnostics_truncated=bool(self.diagnostics_omitted_count)
        self.resources = MappingProxyType(dict(run.meter.usage()))
        self._accepted_keys = service._values.keys(outputs.values())
        service.staging.pin(service._values.references(self._outputs), "result:" + self.run_id)
        service._values.pin_graph(self._outputs, "result:" + self.run_id)

    @property
    def diagnostic_codes(self):
        """A display projection; occurrence identities remain in diagnostics."""
        return tuple(value.code for value in self.diagnostics)

    def diagnostic(self, diagnostic_id):
        """Resolve one retained occurrence; omitted history is never fabricated."""
        for occurrence in self.diagnostics:
            if occurrence.diagnostic_id == diagnostic_id:
                return occurrence
        raise KeyError(diagnostic_id)

    def require(self):
        """Require successful completion while retaining the original occurrence."""
        if self.outcome != 'succeeded':
            retained = {item.diagnostic_id:item for item in self.diagnostics}
            diagnostic = next((retained[ref] for ref in self.failure_refs if ref in retained), None)
            if diagnostic is None:
                diagnostic = self._service._diagnostic(self._run,'execution.result_unsuccessful',
                    outcome=self.outcome, cause_refs=self.failure_refs)
            raise ExecutionFailure(diagnostic,outcome=self.outcome if self.outcome in {'failed','unknown','cancelled','partial'} else 'failed')
        return self

    def output(self, name="value"):
        if self._closed:
            raise ExecutionFailure("value.result_closed")
        if name not in self._outputs and name == "value" and len(self._outputs) == 1:
            return _isolate(next(iter(self._outputs.values())))
        return _isolate(self._outputs[name])

    def close(self):
        if not self._closed:
            with self._service._condition:
                if self._closed: return
                self._service._retained_bytes -= self._retention_charge
                self._outputs = {}
                self._service.staging.release("result:" + self.run_id)
                self._service._values.release("result:" + self.run_id)
                for task in self._run.tasks.values():
                    task.outputs.clear()
                    task.accepted_keys.clear()
                self._closed = True
                self._accepted_keys.clear()
                self._service._runs.pop(self.run_id, None)
                self._run.catalog_snapshot = None
                self._service._release_admission(self._run)
                try: self._service._order.remove(self.run_id)
                except ValueError: pass
                self._service._condition.notify_all()

    def __enter__(self):
        return self

    def __exit__(self, *_):
        self.close()


class RunHandle:
    def __init__(self, service, run):
        self.service, self._run, self.run_id = service, run, run.run_id

    def result(self, timeout=None):
        return self._run.future.result(timeout=timeout)

    def done(self):
        return self._run.future.done()

    def cancel(self, scope_id=None):
        with self.service._condition:
            if self.done():
                return False
            if scope_id is None:
                self._run.cancel.set()
            else:
                matches = [task for task in self._run.tasks.values()
                    if task.spec.scope_id == scope_id or task.spec.scope_id.startswith(scope_id + "/")]
                if not matches: raise ExecutionFailure("execution.unknown_scope")
                for task in matches:
                    task.cancelled = True
                    if task.state in {"pending", "expanding"} and getattr(task.spec, 'kind', 'command') not in {'map', 'collect'}:
                        task.state = "cancelled"
            self.service._condition.notify_all()
            return True

    def snapshot(self):
        with self.service._condition:
            return {"run_id": self.run_id, "tasks": {k: t.state for k, t in self._run.tasks.items()},
                    "scopes": dict(self._run.scopes), "done": self.done(),
                    "action_id": self._run.action_id, "intent_id": self._run.binding.intent_id,
                    "plan_identity": self._run.binding.plan_identity,
                    "catalog_identity": self._run.binding.catalog_identity,
                    "binding_id": self._run.binding.binding_id}
