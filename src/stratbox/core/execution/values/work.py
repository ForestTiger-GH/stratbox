"""Physical work sharing, descriptor lifetimes and independent logical demand."""
from __future__ import annotations
from time import monotonic
from collections.abc import Mapping
from stratbox.shared.data.codecs.identity import fingerprint

from stratbox.core.execution.graph.expressions import task_origin
from stratbox.core.execution.coordinator.state import _TaskSummary


class WorkValues:
    def __init__(self, *, values, staging, condition, providers):
        self.values, self.staging, self.condition, self.providers = values, staging, condition, providers
        self.inflight, self.completed, self.generations = {}, {}, {}
        self.retained_bytes = self.cache_bytes = 0

    def resident_size(self):
        return self.values.resident_bytes + self.values.working_bytes


    def release_unused(self, runs):
        def refs(value):
            if hasattr(value, "task_id") and hasattr(value, "port"): return {value.task_id}
            descriptor = self.values.descriptor(value)
            if descriptor is not None and not descriptor.expressions:
                return set()
            parts = value.values() if isinstance(value, Mapping) else value if isinstance(value, (tuple, list)) else ()
            return set().union(*(refs(part) for part in parts)) if parts else set()
        for run in runs.values():
            if run.future.done(): continue
            needed = refs(run.plan.outputs)
            for scope in (*run.plan.scopes, *run.extra_scopes): needed.update(refs(scope.outputs))
            for task in run.tasks.values():
                if task.state in {"pending", "expanding", "preparing_inputs"}:
                    active = (task.expansion or {}).get('active')
                    members = active.values() if isinstance(active, Mapping) else (active,) if active is not None else ()
                    for keys, outputs in members:
                        needed.update(keys)
                        needed.update(refs(outputs))
                    if getattr(task.spec, 'kind', 'command') == 'collect':
                        from stratbox.core.execution.graph.members import dependency_members
                        for item in task.spec.items:
                            needed.update(child.spec.task_id for child in dependency_members(run, item))
                    for name in ("inputs", "items", "initial", "selector", "forwarded"):
                        needed.update(refs(getattr(task.spec, name, ())))
                    if hasattr(task.spec, "command"): needed.update(refs(task.spec.command.parameters))
            for key, task in run.tasks.items():
                if key not in needed and task.state not in {"pending", "expanding", "running", "waiting_shared", "awaiting_acceptance", "accepting", "preparing_inputs"}:
                    self.staging.release("output:" + run.run_id + ":" + key)
                    self.values.release("output:" + run.run_id + ":" + key)
                    task.outputs.clear()
                    task.accepted_keys.clear()
                    task.spec = _TaskSummary(task.spec.task_id, task.spec.scope_id, task.spec.required, task_origin(task))


    def key(self, run, task, inputs):
        command = task.spec.command
        reuse = getattr(command, "reuse", None)
        if reuse is not None and not getattr(reuse, "inflight_eligible", getattr(reuse, "shareable", True)):
            return None
        if command.effects and not command.effects <= frozenset({"network.receive", "network.read"}):
            return None
        try:
            parameters, settings = task.bound_parameters, command.settings
            logical = frozenset(command.logical_output.neutral_parameters) if not command.qualified_method else frozenset()
            # Physical decode is neutral to source-use attribution; semantic work is not.
            if command.logical_output.kind == "acquisition":
                request = inputs[command.logical_output.input_name]
                if request.freshness == "fresh": return None
                descriptor = self.values.descriptor(request)
                basis = (descriptor.physical_identity, request.freshness,
                         request.observation_id or run.run_id, request.metadata.get("access_scope"),
                         {name: self.values.work_identity(value) for name, value in inputs.items()
                          if name != command.logical_output.input_name})
                placement = parameters.get('placement',settings.get('placement','buffered')
                    if isinstance(settings,Mapping) else getattr(settings,'placement','buffered'))
                if placement == "staged" or "retained" in inputs:
                    basis = (*basis, request.source_id, self.values.work_identity(request.metadata))
                parameters = {key:value for key,value in parameters.items() if key not in logical}
                if command.logical_output.ignore_settings and not command.qualified_method: settings = None
            elif command.logical_output.kind == "material_binding":
                basis = {name: (self.values.descriptor(item).physical_identity,
                    getattr(getattr(item, "material", item), "charset", None))
                    if name == command.logical_output.input_name else self.values.work_identity(item)
                    for name, item in inputs.items()}
                parameters = {key:value for key,value in parameters.items() if key not in logical}
            else:
                basis = {name: self.values.work_identity(item) for name, item in inputs.items()}
            from stratbox.core.execution.values.identity import code_identity
            neutral = command.logical_output.ignore_target and not command.qualified_method
            target = command.target if command.target is not None else run.plan.target
            return fingerprint((command.id, code_identity(command.method),
                self.values.work_identity(settings), self.values.work_identity(parameters),
                None if neutral else self.values.work_identity(target),
                basis, getattr(run.plan, "build_identity", ""), run.binding.catalog_identity,
                tuple((key, id(value)) for key, value in sorted(self.providers.items()))))
        except Exception:
            return None


    def producer_needed(self,task):
        with self.condition:
            generation = self.generations.get(task.generation_id)
            return bool(generation and self.active_demands(generation))


    def active_demands(self, generation):
        """Detach ended demand once; cancellation makes a generation non-joinable."""
        now = monotonic()
        for key, (run, task) in tuple(generation.demands.items()):
            if (run.future.done() or run.cancel.is_set() or task.cancelled
                    or run.deadline is not None and now >= run.deadline):
                generation.demands.pop(key)
        if not generation.demands and generation.state == 'running':
            generation.state = 'cancelling'
            generation.cancel.set()
            if self.inflight.get(generation.work_key) is generation:
                self.inflight.pop(generation.work_key, None)
        return tuple(generation.demands.values())


    def remaining_seconds(self, task):
        with self.condition:
            generation = self.generations.get(task.generation_id)
            demands = self.active_demands(generation) if generation is not None else ()
            now = monotonic()
            return max((float('inf') if run.deadline is None else max(0.0, run.deadline - now)
                for run, _ in demands), default=0.0)


