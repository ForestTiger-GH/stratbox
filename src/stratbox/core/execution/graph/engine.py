"""Finite graph expansion and structural transitions under the coordinator."""
from __future__ import annotations
from dataclasses import replace
from threading import local
from collections.abc import Mapping
from stratbox.actions.plan.models import ValueRef
from stratbox.shared.errors import DiagnosticLocation
from stratbox.shared.errors.failures import ExecutionFailure
from stratbox.core.observability.diagnostics import normalize_exception
from stratbox.core.execution.admission.binding import AdmissionContext
from stratbox.core.execution.admission.plans import inspect_plan, replace_record, AdmissionRejected
from stratbox.core.execution.acceptance.uses import output_use, referenced_uses, member_assessment, unsuccessful

from stratbox.core.execution.coordinator.state import _Task, _TaskSummary
from stratbox.core.execution.graph.expressions import resolve, condition_matches


class GraphEngine:
    def __init__(self, *, settings, condition, values, staging, admission, scheduler, scopes, effects,
                 record, diagnostic, findings, failure, scope_diagnostic, failed):
        self.settings, self.condition, self.values, self.staging = settings, condition, values, staging
        self.admission, self.scheduler, self.scopes, self.effects = admission, scheduler, scopes, effects
        self.record, self.diagnostic, self.findings = record, diagnostic, findings
        self.failure, self.scope_diagnostic, self.failed = failure, scope_diagnostic, failed

    def _pin_value(self, run, task, value):
        """Capture a resolved payload once before releasing its child owner.

        The existing output owner remains responsible for its lifetime. Map
        bookkeeping contains no payload authority and needs no repeated walk.
        """
        owner = 'output:' + run.run_id + ':' + task.spec.task_id
        references = self.values.references(value)
        self.staging.pin(references, owner, extend=True)
        self.values.pin_graph(value, owner)

    def ready(self, run, task):
        deps = [run.tasks[key] for key in getattr(task.spec, "deps", ())]
        collection = getattr(task.spec, "kind", "command") == "collect"
        cancelled_structure = (run.cancel.is_set() or task.cancelled) and getattr(task.spec, 'kind', 'command') in {'collect', 'map'}
        if not collection and not cancelled_structure and any(dep.state in {"failed", "cancelled", "blocked", "unknown"} for dep in deps):
            causes = tuple(value.diagnostic_id for dep in deps for value in dep.findings)[-32:]
            task.state,task.findings = 'blocked',(self.failure(run,
                ExecutionFailure('execution.dependency_failed',cause_refs=causes),task,stage='dependency'),)
            return False
        if any(dep.state in {"pending", "expanding", "running", "waiting_shared", "awaiting_acceptance", "accepting", "committing", "preparing_inputs"} for dep in deps): return False
        if cancelled_structure:
            return True
        try:
            if not condition_matches(run, getattr(task.spec, "condition", None)):
                task.state = "skipped"; return False
        except KeyError as error:
            task.state, task.findings = "blocked", (self.failure(run,
                ExecutionFailure('input.condition_unavailable'),task,stage='condition'),)
            return False
        for guard in getattr(task.spec, "input_guards", ()):
            try:
                from stratbox.actions.model.contracts import canonical_input_refs
                from stratbox.core.execution.inputs.canonical import restore_binding
                value = resolve(run, guard.value)
                if canonical_input_refs(value, guard.contract):
                    if not task.inputs_prepared:
                        continue
                    value = restore_binding(value, guard.contract, task.restored_input_values)
                guard.contract.validate(value)
            except (KeyError, ValueError, TypeError, ExecutionFailure) as error:
                task.state, task.findings = "blocked", (self.failure(run,error,task),)
                return False
        scopes = {scope.scope_id: scope for scope in (*run.plan.scopes, *run.extra_scopes)}
        for guard in getattr(task.spec, "guards", ()):
            scope = scopes[guard.scope_id]
            values, errors, pending = self.scopes.assess(run, scope)
            if guard.port in pending: return False
            if guard.port in errors or guard.port not in values:
                task.state = 'blocked'
                values = errors.get(guard.port)
                if values is None:
                    values = (self.scope_diagnostic(run, scope, ('output', guard.port),
                        'acceptance.output_unavailable', context={'output': guard.port}),)
                task.findings = self.findings(run, values, scope=scope)
                return False
            self.scopes.publish(run, scope, tuple(name for name in values
                if name not in errors and name not in pending))
        return True


    def template_values(self, run, outputs, prefix):
        for scope in run.extra_scopes:
            if scope.scope_id.startswith(prefix) and scope.required:
                _, errors, pending = self.scopes.assess(run, scope)
                if errors or pending:
                    references = tuple(dict.fromkeys(item.diagnostic_id
                        for values in errors.values() for item in values))[-32:]
                    raise ExecutionFailure('acceptance.dynamic_scope_rejected', cause_refs=references)
        return resolve(run, outputs)


    def instantiate(self, run, template, bindings, prefix, parent_task):
        """Unroll a bounded member; its commands use the ordinary admission path."""
        from stratbox.actions.plan.models import TemplateInput, ValueRef
        from stratbox.actions.plan.seal import verify_seal, seal_plan
        verify_seal(template, runtime_descriptor=self.values.descriptor)
        local = {item.task_id for item in template.tasks}
        def substitute(value):
            if isinstance(value, TemplateInput): return bindings[value.name]
            if isinstance(value, ValueRef):
                return replace(value, task_id=prefix + value.task_id) if value.task_id in local else value
            descriptor = self.values.descriptor(value)
            if descriptor is not None and not descriptor.expressions:
                return value
            if isinstance(value, Mapping): return {k: substitute(v) for k, v in value.items()}
            if isinstance(value, tuple): return tuple(substitute(v) for v in value)
            if isinstance(value, list): return [substitute(v) for v in value]
            if type(value).__name__ == "Condition":
                return replace(value, value=substitute(value.value))
            return value
        children,scopes = [],[]
        local_scopes = {scope.scope_id for scope in template.scopes}
        def captured(plan, input_names, shadow_tasks=(), shadow_scopes=()):
            """Rebind parent captures while preserving each nested namespace."""
            task_names = set(shadow_tasks) | {child.task_id for child in plan.tasks}
            scope_names = set(shadow_scopes) | {scope.scope_id for scope in plan.scopes}
            def task_key(key):
                return prefix + key if key in local and key not in task_names else key
            def scope_key(key):
                return prefix + key if key in local_scopes and key not in scope_names else key
            def expression(value):
                if isinstance(value, TemplateInput):
                    return bindings[value.name] if value.name in bindings and value.name not in input_names else value
                if isinstance(value, ValueRef):
                    return replace(value, task_id=task_key(value.task_id))
                descriptor = self.values.descriptor(value)
                if descriptor is not None and not descriptor.expressions:
                    return value
                if isinstance(value, Mapping): return {key: expression(part) for key, part in value.items()}
                if isinstance(value, tuple): return tuple(expression(part) for part in value)
                if isinstance(value, list): return [expression(part) for part in value]
                if type(value).__name__ == 'Condition': return replace(value, value=expression(value.value))
                return value
            nested_tasks = []
            for child in plan.tasks:
                changes = {'deps': tuple(task_key(key) for key in child.deps),
                    'guards': tuple(replace(guard, scope_id=scope_key(guard.scope_id)) for guard in child.guards),
                    'input_guards': tuple(replace(guard, value=expression(guard.value)) for guard in child.input_guards)}
                for name in ('inputs', 'items', 'initial', 'selector', 'forwarded', 'condition'):
                    if hasattr(child, name): changes[name] = expression(getattr(child, name))
                if hasattr(child, 'command'):
                    changes['command'] = replace_record(child.command, parameters=expression(child.command.parameters))
                if hasattr(child, 'item_guards'):
                    changes['item_guards'] = {index: tuple(replace(guard, scope_id=scope_key(guard.scope_id))
                        for guard in guards) for index, guards in child.item_guards.items()}
                if getattr(child, 'template', None) is not None:
                    name = child.item_input if child.kind == 'map' else child.state_input
                    changes['template'] = captured(child.template, {*input_names, name}, task_names, scope_names)
                if getattr(child, 'alternatives', None) is not None:
                    changes['alternatives'] = {key: captured(branch, {*input_names, child.input_name}, task_names, scope_names)
                        for key, branch in child.alternatives.items()}
                nested_tasks.append(replace_record(child, **changes))
            nested_scopes = tuple(replace_record(scope, parent_id=scope_key(scope.parent_id),
                outputs=expression(scope.outputs), condition=expression(scope.condition),
                required_tasks=tuple(task_key(key) for key in scope.required_tasks),
                required_scopes=tuple(scope_key(key) for key in scope.required_scopes),
                required_checks=tuple(task_key(key) for key in scope.required_checks),
                required_effects=tuple(task_key(key) for key in scope.required_effects)) for scope in plan.scopes)
            return replace_record(plan, tasks=tuple(nested_tasks), scopes=nested_scopes, outputs=expression(plan.outputs))
        for original in template.tasks:
            updates = {"task_id":prefix+original.task_id,
                "deps":tuple(prefix+key if key in local else key for key in original.deps),
                "scope_id":prefix+original.scope_id}
            for name in ("inputs","items","initial","selector","forwarded","condition"):
                if hasattr(original,name): updates[name] = substitute(getattr(original,name))
            if hasattr(original,"command"):
                updates["command"] = replace_record(original.command,parameters=substitute(original.command.parameters))
            if getattr(original, 'template', None) is not None:
                name = original.item_input if original.kind == 'map' else original.state_input
                updates['template'] = captured(original.template, {name})
            if getattr(original, 'alternatives', None) is not None:
                updates['alternatives'] = {key: captured(branch, {original.input_name})
                    for key, branch in original.alternatives.items()}
            updates["guards"] = tuple(replace(guard,scope_id=prefix+guard.scope_id) if guard.scope_id in local_scopes else guard
                for guard in original.guards)
            updates["input_guards"] = tuple(replace(guard,value=substitute(guard.value)) for guard in original.input_guards)
            if hasattr(original,"item_guards"):
                updates["item_guards"] = {index:tuple(replace(guard,scope_id=prefix+guard.scope_id) if guard.scope_id in local_scopes else guard
                    for guard in guards) for index,guards in original.item_guards.items()}
            child = replace_record(original,**updates)
            for resource,amount in self.scheduler.claims(_Task(child)).items():
                if amount > self.scheduler.capacity(resource): raise ExecutionFailure('resource.impossible_claim', context={"subject":resource})
            children.append(child)
        for scope in template.scopes:
            scopes.append(replace_record(scope,scope_id=prefix+scope.scope_id,
                parent_id=(prefix + scope.parent_id if scope.parent_id in local_scopes
                    else scope.parent_id or parent_task),
                outputs=substitute(scope.outputs),
                required_tasks=tuple(prefix+key if key in local else key for key in scope.required_tasks),
                required_scopes=tuple(prefix+key if key in local_scopes else key for key in scope.required_scopes),
                required_checks=tuple(prefix+key if key in local else key for key in scope.required_checks),
                required_effects=tuple(prefix+key if key in local else key for key in scope.required_effects),
                condition=substitute(scope.condition)))
        candidate = replace_record(template,tasks=tuple(children),scopes=tuple(scopes),outputs=substitute(template.outputs),
            intent_id=run.binding.intent_id, catalog_identity=run.binding.catalog_identity,
            effect_constraints=run.binding.constraints)
        try:
            owned = candidate
            footprint = inspect_plan(owned,max_nodes=self.settings.max_plan_nodes-run.admission_nodes,
                max_bytes=self.settings.max_plan_bytes-run.admission_bytes,
                owned_descriptor=self.values.descriptor)
        except AdmissionRejected as error: raise ExecutionFailure(normalize_exception(error,catalog=run.error_catalog,location=DiagnosticLocation(stage='admission'))[-1]) from error
        ids = {child.task_id for child in owned.tasks}
        if len(ids) != len(owned.tasks) or ids & run.tasks.keys(): raise ExecutionFailure("plan.duplicate_task")
        if any(set(child.deps)-(run.tasks.keys()|ids) for child in owned.tasks): raise ExecutionFailure("plan.unknown_dependency")
        from stratbox.actions.plan.validation import validate_plan, output_names
        external_ports = {key: output_names(task.spec) if not isinstance(task.spec, _TaskSummary)
            else frozenset(task.outputs) for key, task in run.tasks.items()}
        try:
            owned = seal_plan(owned, runtime_descriptor=self.values.descriptor, external_ports=external_ports,
                external_scopes={scope.scope_id: scope for scope in (*run.plan.scopes, *run.extra_scopes)},
                capacities={**dict(self.settings.capacities), 'worker': self.settings.max_workers})
        except ValueError as error:
            raise ExecutionFailure(self.failure(run,error,run.tasks.get(parent_task),stage='instance_admission')) from error
        binding = self.admission.bind(owned, parent=run.binding)
        admission_context = AdmissionContext('instance', owned, binding, run.run_id, parent_task,
            claims=self.admission.claims(owned), obligations=self.admission.obligations(owned))
        # The coordinator is the sole graph writer. A bounded trusted guard runs
        # without its lock; cancellation and provider assumptions are rechecked
        # before the validated graph slice becomes visible.
        from stratbox.core.execution.coordinator.synchronization import outside
        with outside(self.condition):
            self.admission.admit(admission_context, run=run)
        if run.cancel.is_set() or run.tasks[parent_task].cancelled:
            raise ExecutionFailure('execution.cancelled', outcome='cancelled')
        if self.failed() or run.future.done():
            raise ExecutionFailure('execution.service_failed')
        references = {item.role: item for item in binding.providers}
        self.admission.verify_providers(run)
        self.admission.verify_providers(run, references)
        if any(role in run.provider_references and run.provider_references[role] != value
               for role, value in references.items()):
            raise ExecutionFailure('binding.provider_changed')
        instance_reservation = self.admission.reserve_instance(run, owned.fingerprint)
        try:
            if run.cancel.is_set() or run.tasks[parent_task].cancelled:
                raise ExecutionFailure('execution.cancelled', outcome='cancelled')
            if self.failed() or run.future.done():
                raise ExecutionFailure('execution.service_failed')
            self.admission.reserve(footprint.nodes,footprint.bytes,run)
            owners = set()
            try:
                for child in owned.tasks:
                    for name in ('inputs', 'items', 'initial', 'selector', 'forwarded'):
                        value = getattr(child, name, None)
                        owner = 'plan-input:' + run.run_id + ':' + child.task_id
                        owners.add(owner)
                        self.values.pin_graph(value, owner)
                        self.staging.pin(self.values.references(value), owner)
            except BaseException:
                for owner in owners:
                    self.values.release(owner)
                    self.staging.release(owner)
                self.admission.unreserve(footprint.nodes, footprint.bytes, run)
                raise
            # Publish the complete validated slice atomically under the coordinator.
            run.provider_references.update(references)
            original_binding = run.binding
            run.binding = self.admission.refine(original_binding, run.provider_references)
            if run.binding is not original_binding:
                self.record(run, 'binding.resolved', binding_id=run.binding.binding_id,
                    reservation_id=instance_reservation,
                    parent_binding_id=original_binding.binding_id,
                    provider_roles=tuple(sorted(references)))
            run.tasks.update({child.task_id:_Task(child, binding=binding) for child in owned.tasks})
            run.extra_scopes.extend(owned.scopes)
            run.diagnostic_contracts.update({scope.scope_id: scope.diagnostic_contract for scope in owned.scopes})
            self.record(run, 'instance.admitted', scope_id=parent_task,
                reservation_id=instance_reservation,
                instance_identity=owned.fingerprint, binding_id=binding.binding_id,
                parent_binding_id=binding.parent_binding_id)
        finally:
            self.admission.release_instance(instance_reservation)
        return tuple(child.task_id for child in owned.tasks),owned.outputs


    def member_effect_state(self, children):
        keys = {key for child in children for key in child.effect_ids}
        receipts = [self.effects.cached(key) for key in keys]
        if any(receipt is None or receipt.status == 'unknown' for receipt in receipts):
            return 'unknown'
        if any(receipt.status == 'rejected' for receipt in receipts):
            return 'rejected'
        return 'confirmed' if receipts else None


    def advance(self, run, task):
        from stratbox.core.execution.graph.members import outcome as member_outcome, dependency_members, referenced_tasks
        spec, kind = task.spec, getattr(task.spec, "kind", "command")
        def assess_member(outputs, children, port):
            reference = outputs[port]
            required = {child.spec.task_id for child in children if child.spec.required}
            relevant = [run.tasks[key] for key in required | referenced_tasks(reference)]
            effects = self.member_effect_state(relevant)
            status, uses = member_assessment(run, reference, required_tasks=required, effects=effects)
            return status, uses, effects
        if kind == "collect":
            values, bindings, outcomes, required_failures = [], [], [], []
            scopes = {scope.scope_id: scope for scope in (*run.plan.scopes, *run.extra_scopes)}
            for index, item in enumerate(spec.items):
                children = dependency_members(run, item)
                required = set()
                def member_scope(scope):
                    required.update(scope.required_tasks)
                    for child in scope.required_scopes:
                        member_scope(scopes[child])
                for guard in spec.item_guards.get(index, ()):
                    member_scope(scopes[guard.scope_id])
                from stratbox.core.execution.graph.members import referenced_tasks
                relevant = [run.tasks[key] for key in required or referenced_tasks(item)]
                effect_state = self.member_effect_state(relevant)
                status, value = 'succeeded', None
                try:
                    value = resolve(run, item)
                    status, uses = member_assessment(run, item, required_tasks=required, effects=effect_state)
                    if status is None:
                        return
                    accepted = True
                    for guard in spec.item_guards.get(index, ()):
                        _, errors, pending = self.scopes.assess(run, scopes[guard.scope_id])
                        if guard.port in pending: return
                        accepted &= guard.port not in errors
                    if not accepted:
                        status = unsuccessful((status, 'failed'))
                    if status in {'succeeded', 'partial'} or spec.completion == 'diagnostic':
                        values.append(value)
                        bindings.append(item)
                    elif index not in spec.optional_items and spec.completion == 'all_selected':
                        required_failures.append(status)
                except (KeyError, ValueError, TypeError, ExecutionFailure):
                    value = None
                    status = ('unknown' if effect_state == 'unknown' or any(child.state == 'unknown' for child in children)
                              else 'cancelled' if any(child.state == 'cancelled' for child in children)
                              else 'failed')
                    if index not in spec.optional_items and spec.completion != 'eligible_subset':
                        required_failures.append(status)
                outcomes.append(member_outcome(item, index, status, children, value,
                    effect_state=effect_state, identity=self.values.identity(item)))
            task.outputs = {"items": tuple(values), "outcomes": tuple(outcomes)}
            task.expansion = {'output_bindings': {'items': tuple(bindings)}}
            if 'unknown' in required_failures:
                task.state = 'unknown'
            elif run.cancel.is_set() or task.cancelled or 'cancelled' in required_failures:
                task.state = 'cancelled'
            elif required_failures or len(values) < spec.min_items:
                task.state = 'failed'
            else:
                task.state = 'partial' if spec.completion != 'diagnostic' and any(value.outcome == 'partial' for value in outcomes) else 'succeeded'
            task.findings = ()  # MemberOutcome retains ordinal/status and causal occurrence references.
            if len(values) < spec.min_items:
                task.findings = (self.diagnostic(run,'collection.minimum_members_not_met',task,stage='collection'),)
                task.findings = self.findings(run, task.findings, task)
            self.record(run, 'collection.completed', units=len(spec.items), statuses={item.ordinal: item.outcome for item in outcomes})
            return
        if task.expansion is None:
            if kind == "map":
                try:
                    resolved_items = resolve(run, spec.items)
                    items = tuple(resolved_items)
                except KeyError:
                    if not (run.cancel.is_set() or task.cancelled):
                        raise
                    task.outputs, task.state = {'items': (), 'outcomes': ()}, 'cancelled'
                    task.findings = (self.diagnostic(run,'map.membership_unavailable',task,stage='map'),)
                    task.findings = self.findings(run, task.findings, task)
                    return
                if len(items) > spec.max_items: raise ExecutionFailure("map.item_limit")
                self._pin_value(run, task, items)
                task.expansion = {"items": items, "indexed_items": isinstance(resolved_items, (tuple, list)), "next": 0, "active": {}, "results": {}, "bindings": {}, "statuses": {}, "outcomes": {}, "origins": {}}
            elif kind == "repeat":
                initial = resolve(run, spec.initial)
                self._pin_value(run, task, initial)
                task.expansion = {"state": initial, "reference": spec.initial, "pass": 0, "active": None}
            elif kind == "dispatch":
                selected = resolve(run, spec.selector)
                from stratbox.core.materials.selection import select_dispatch
                forwarded = resolve(run, spec.forwarded) if spec.forwarded is not None else None
                selection = select_dispatch(spec.selector_kind, selected, forwarded)
                fmt, forwarded = selection.key, selection.value
                template = spec.alternatives.get(fmt)
                if template is None:
                    raise ExecutionFailure(selection.missing_code, context={'subject': fmt})
                prefix = f"{spec.task_id}/{fmt}/"
                # Selection validates the resolved request/material. The
                # selected branch retains its original accepted data binding.
                reference = spec.selector if spec.selector_kind == 'acquisition_kind' else spec.forwarded
                task.expansion = {"active": self.instantiate(run, template, {spec.input_name: reference}, prefix, spec.task_id), "prefix":prefix}
            else:
                raise ExecutionFailure("plan.unknown_structural_kind")
            task.state = "expanding"
        state = task.expansion
        if kind == "dispatch":
            keys, outputs = state["active"]
            children = [run.tasks[key] for key in keys]
            if not all(child.state in {"succeeded", "partial", "failed", "cancelled", "blocked", "unknown", "skipped"} for child in children): return
            status, uses, _ = assess_member(outputs, children, spec.output_port)
            if status not in {'succeeded', 'partial'}:
                task.state = status; return
            task.outputs = {spec.output_port: self.template_values(run, outputs, state["prefix"])[spec.output_port]}
            state['output_bindings'] = {spec.output_port: outputs[spec.output_port]}
            state['origins'] = tuple(origin for use in uses for origin in (use.origins or (use.origin,)))
            task.state = status
            return
        if kind == "map":
            if run.cancel.is_set() or task.cancelled:
                for keys, _ in state['active'].values():
                    for key in keys:
                        child = run.tasks[key]
                        child.cancelled = True
                        if child.state in {'pending', 'expanding'} and getattr(child.spec, 'kind', 'command') not in {'map', 'collect'}:
                            child.state = 'cancelled'
            for index, (keys, outputs) in tuple(state["active"].items()):
                children = [run.tasks[key] for key in keys]
                if all(child.state in {"succeeded", "partial", "failed", "cancelled", "blocked", "unknown", "skipped"} for child in children):
                    status, uses, effect_state = assess_member(outputs, children, spec.item_output)
                    state["statuses"][index] = status
                    if status in {'succeeded', 'partial'}:
                        try:
                            value = self.template_values(run, outputs, f"{spec.task_id}/item{index}/")[spec.item_output]
                            self._pin_value(run, task, value)
                            state["results"][index] = value
                            state['bindings'][index] = outputs[spec.item_output]
                            state['origins'][index] = tuple(origin for use in uses for origin in (use.origins or (use.origin,)))
                        except (ExecutionFailure, KeyError, ValueError, TypeError):
                            status = "failed"; state["statuses"][index] = status
                    if status == "failed":
                        if effect_state == 'unknown' or any(child.state == "unknown" for child in children): status = "unknown"
                        elif any(child.state == "cancelled" for child in children): status = "cancelled"
                        state["statuses"][index] = status
                    state["outcomes"][index] = member_outcome(state["items"][index],index,status,
                        children,state["results"].get(index), effect_state=effect_state,
                        identity=self.values.identity(state['items'][index]))
                    self._pin_value(run, task, state['outcomes'][index])
                    del state["active"][index]
            if run.cancel.is_set() or task.cancelled:
                for index in range(state['next'], len(state['items'])):
                    state['statuses'][index] = 'cancelled'
                    state['outcomes'][index] = member_outcome(state['items'][index], index, 'cancelled',
                        identity=self.values.identity(state['items'][index]))
                state['next'] = len(state['items'])
            while len(state["active"]) < spec.window and state["next"] < len(state["items"]):
                index = state["next"]
                if isinstance(spec.items, ValueRef) and state['indexed_items']:
                    reference = replace(spec.items, path='.'.join(filter(None, (spec.items.path, str(index)))))
                elif isinstance(spec.items, (tuple, list)):
                    reference = spec.items[index]
                else:
                    reference = state['items'][index]
                state["active"][index] = self.instantiate(run, spec.template, {spec.item_input: reference}, f"{spec.task_id}/item{index}/", spec.task_id)
                state["next"] += 1
            if not state["active"] and state["next"] == len(state["items"]):
                task.outputs = {"items": tuple(state["results"][index] for index in sorted(state["results"])),
                                "outcomes": tuple(state["outcomes"][index] for index in sorted(state["outcomes"]))}
                state['output_bindings'] = {'items': tuple(state['bindings'][index] for index in sorted(state['results']))}
                subset = spec.completion == "eligible_subset" and (bool(state["results"]) or not state["items"])
                accepted = subset or all(s in {'succeeded', 'partial'} for s in state['statuses'].values())
                task.state = ('unknown' if 'unknown' in state['statuses'].values()
                              else 'cancelled' if run.cancel.is_set() or task.cancelled
                              else ('partial' if 'partial' in state['statuses'].values() else 'succeeded') if accepted else 'failed')
                task.findings = ()  # MemberOutcome retains ordinal/status and causal occurrence references.
                self.record(run, "map.completed", units=len(state["items"]), statuses=state["statuses"])
        else:
            if state["active"] is not None:
                keys, outputs = state["active"]
                children = [run.tasks[key] for key in keys]
                if not all(child.state in {"succeeded", "partial", "failed", "cancelled", "blocked", "unknown", "skipped"} for child in children): return
                status, uses, _ = assess_member(outputs, children, spec.state_output)
                if status not in {'succeeded', 'partial'}:
                    task.state = status; return
                value = self.template_values(run, outputs, f"{spec.task_id}/pass{state['pass']}/")[spec.state_output]
                self._pin_value(run, task, value)
                state["state"] = value
                # The next pass consumes this exact logical occurrence. A
                # resolved scalar alone cannot select authority by equality.
                state["reference"] = outputs[spec.state_output]
                state['origins'] = tuple(origin for use in uses for origin in (use.origins or (use.origin,)))
                stop = spec.stop
                converged = stop.accepts(state["state"]) if hasattr(stop, "accepts") else bool(stop(state["state"])) if callable(stop) else bool(getattr(state["state"], "converged", False))
                self.record(run, "iteration.assessed", pass_number=state["pass"], converged=converged)
                if converged:
                    state['output_bindings'] = {'state': state['reference']}
                    task.outputs, task.state = {"state": state["state"]}, "succeeded"; return
                if state["pass"] >= spec.max_passes:
                    task.state, task.findings = "failed", (self.diagnostic(run,'iteration.limit_without_convergence',task,stage='repeat'),)
                    task.findings = self.findings(run, task.findings, task); return
            state["pass"] += 1
            state["active"] = self.instantiate(run, spec.template, {spec.state_input: state["reference"]}, f"{spec.task_id}/pass{state['pass']}/", spec.task_id)


    def output_uses(self, run, task):
        """Structural forwarding retains origin, while reports have their own purpose."""
        if not task.outputs:
            task.output_uses = {}
            return
        references = getattr(task.spec, 'items', ())
        origins = tuple(origin for use in referenced_uses(run, references)
            for origin in (use.origins or (use.origin,)))
        if task.expansion and 'origins' in task.expansion:
            nested = task.expansion['origins']
            origins = tuple(origin for values in nested.values() for origin in values) if isinstance(nested, Mapping) else nested
        task.output_uses = {name: output_use(run, task, name,
            role='diagnostic' if name == 'outcomes' or getattr(task.spec, 'completion', None) == 'diagnostic' else 'data',
            accepted=True if name == 'outcomes' else None, origins=origins) for name in task.outputs}


