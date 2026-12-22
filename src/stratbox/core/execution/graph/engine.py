"""Finite graph expansion and structural transitions under the coordinator."""
from __future__ import annotations
from collections import Counter
from collections.abc import Mapping
from dataclasses import dataclass, field, replace
from typing import Literal

from stratbox.actions.model.references import CanonicalValueRef
from stratbox.actions.plan.models import (
    ControlSource, OutputGuard, PreparedCondition, PreparedPlan, ValueRef,
)
from stratbox.actions.plan.validation import output_names, validate_plan
from stratbox.shared.data.codecs.identity import fingerprint
from stratbox.shared.errors import DiagnosticLocation
from stratbox.shared.errors.failures import ExecutionFailure
from stratbox.core.observability.diagnostics import normalize_exception
from stratbox.core.execution.admission.binding import AdmissionContext
from stratbox.core.execution.admission.plans import inspect_plan, replace_record, AdmissionRejected
from stratbox.core.execution.acceptance.uses import output_use, referenced_uses, member_assessment, unsuccessful

from stratbox.core.execution.coordinator.synchronization import outside
from stratbox.core.execution.graph.control import ControlPending, control_failure_stage
from stratbox.core.execution.graph.expressions import append_control_path, predicate_matches, project, resolve
from stratbox.core.execution.graph.members import dependency_members, outcome as member_outcome, referenced_tasks
from stratbox.core.execution.state.task import TaskDescriptor, command_classification
from stratbox.core.execution.state.transitions import (
    StateProtocolError, is_active, is_terminal, is_usable_completion,
)
from stratbox.core.execution.state.workload import EXPANSION_KINDS, ExpansionStep, TemplateShape


@dataclass(frozen=True)
class Readiness:
    status: Literal['ready', 'waiting', 'skipped', 'blocked']
    findings: tuple = ()
    wait_reason: Literal['dependencies', 'scope_obligations'] | None = None


@dataclass(frozen=True)
class StructureResult:
    outcome: str
    outputs: Mapping = field(default_factory=dict)
    findings: tuple = ()
    output_bindings: Mapping = field(default_factory=dict)
    origins: tuple | None = None
    fact: tuple[str, dict] | None = None


@dataclass(frozen=True)
class PreparedExpansion:
    plan: object
    footprint: object
    registry_size: tuple[int, int]


def _template_shape(template: PreparedPlan) -> TemplateShape:
    counts = Counter()
    has_dynamic_children = False
    for child in template.tasks:
        if child.kind == 'command':
            counts[command_classification(child)] += 1
        elif child.kind in EXPANSION_KINDS:
            has_dynamic_children = True
    return TemplateShape(counts, has_dynamic_children)


class GraphEngine:
    def __init__(self, *, settings, condition, values, staging, admission, scheduler, scopes, effects,
                 record, diagnostic, findings, failure, scope_diagnostic, failed, refresh_deadline,
                 control):
        self.settings, self.condition, self.values, self.staging = settings, condition, values, staging
        self.admission, self.scheduler, self.scopes, self.effects = admission, scheduler, scopes, effects
        self.record, self.diagnostic, self.findings = record, diagnostic, findings
        self.failure, self.scope_diagnostic, self.failed = failure, scope_diagnostic, failed
        self.refresh_deadline = refresh_deadline
        self.control = control

    def _pin_value(self, run, task, value):
        """Capture a resolved payload once before releasing its child owner.

        The existing output owner remains responsible for its lifetime. Map
        bookkeeping contains no payload authority and needs no repeated walk.
        """
        owner = 'output:' + run.run_id + ':' + task.spec.task_id
        references = self.values.references(value)
        self.staging.pin(references, owner, extend=True)
        self.values.pin_graph(value, owner)

    def compact_unused_outputs(self, runs):
        def refs(value):
            if isinstance(value, ControlSource):
                return refs(value.reference)
            if isinstance(value, PreparedCondition):
                return refs(value.source) | refs(value.expected)
            if isinstance(value, ValueRef):
                return {value.task_id}
            descriptor = self.values.descriptor(value)
            if descriptor is not None and not descriptor.expressions:
                return set()
            parts = value.values() if isinstance(value, Mapping) else value if isinstance(value, (tuple, list)) else ()
            return set().union(*(refs(part) for part in parts)) if parts else set()

        def condition_refs(run, clauses):
            needed = set()
            for clause in clauses:
                decision = run.control_result(('condition', clause.site_id))
                if decision is None:
                    needed.update(refs(clause))
                elif decision.outcome in {'false', 'rejected'}:
                    break
            return needed

        for run in runs.values():
            if run.phase == 'finished':
                continue
            needed = refs(run.plan.outputs)
            for scope in (*run.plan.scopes, *run.extra_scopes):
                needed.update(refs(scope.outputs))
                for item in scope.fulfillment:
                    needed.update(refs(item.expectation))
                needed.update(condition_refs(run, scope.condition))
            for task in run.tasks.values():
                if task.state not in {'pending', 'expanding', 'preparing_inputs'}:
                    continue
                spec = task.spec
                active = (task.expansion or {}).get('active')
                members = active.values() if isinstance(active, Mapping) else (active,) if active is not None else ()
                for keys, outputs in members:
                    needed.update(keys)
                    needed.update(refs(outputs))
                if spec.kind == 'collect':
                    for item in spec.items:
                        needed.update(child.spec.task_id for child in dependency_members(run, item))
                if spec.kind in {'map', 'repeat', 'dispatch'}:
                    # Validation adds captured parent values to these dependencies.
                    needed.update(spec.deps)
                for name in ('inputs', 'items', 'initial', 'selector', 'forwarded'):
                    needed.update(refs(getattr(spec, name, ())))
                for guard in spec.input_guards:
                    needed.update(refs(guard.value))
                needed.update(condition_refs(run, spec.condition))
                if hasattr(spec, 'command'):
                    needed.update(refs(spec.command.parameters))
            for key, task in run.tasks.items():
                if key not in needed and is_terminal(task.state) and task.spec is not task.descriptor:
                    owner = 'output:' + run.run_id + ':' + key
                    self.staging.release(owner)
                    self.values.release(owner)
                    run.compact_task(key)

    def _cancelled(self, run, task):
        self.refresh_deadline(run)
        return run.cancel.is_set() or task.cancelled

    @staticmethod
    def _scopes(run):
        return {scope.scope_id: scope for scope in (*run.plan.scopes, *run.extra_scopes)}

    def _blocked(self, run, task, findings, deps=()):
        if self._cancelled(run, task) and task.spec.kind in {'collect', 'map'}:
            return Readiness('waiting' if any(is_active(dep.state) for dep in deps) else 'ready')
        return Readiness('blocked', findings)

    def ready(self, run, task):
        deps = [run.tasks[key] for key in getattr(task.spec, "deps", ())]
        collection = getattr(task.spec, "kind", "command") == "collect"
        cancelled_structure = self._cancelled(run, task) and task.spec.kind in {'collect', 'map'}
        if any(is_active(dep.state) for dep in deps):
            return Readiness('waiting', wait_reason='dependencies')
        if cancelled_structure:
            return Readiness('ready')
        try:
            if not self.control.conditions(run, task.spec.condition, task=task):
                return Readiness('skipped')
        except ControlPending:
            return Readiness('waiting', wait_reason='scope_obligations')
        except ExecutionFailure as error:
            finding = self.failure(run, error, task, stage=control_failure_stage('condition', error))
            return self._blocked(run, task, (finding,))
        failed_deps = tuple(dep for dep in deps if dep.state in {'failed', 'cancelled', 'blocked', 'unknown'})
        if not collection and failed_deps:
            spec = task.spec
            controls = {'map': ('items',), 'repeat': ('initial',), 'dispatch': ('selector', 'forwarded')}
            sources = (getattr(spec, name) for name in controls.get(spec.kind, ()))
            control_producers = set().union(*(referenced_tasks(source.reference)
                for source in sources if isinstance(source, ControlSource)))
            failed_deps = tuple(dep for dep in failed_deps if dep.descriptor.task_id not in control_producers)
        if not collection and failed_deps:
            causes = tuple(value.diagnostic_id for dep in failed_deps for value in dep.findings)[-32:]
            finding = self.failure(run, ExecutionFailure('execution.dependency_failed', cause_refs=causes),
                task, stage='dependency')
            return self._blocked(run, task, (finding,), deps)
        guard_scopes = None
        for guard in getattr(task.spec, "input_guards", ()):
            try:
                from stratbox.actions.model.contracts import canonical_input_refs
                from stratbox.core.execution.inputs.canonical import restore_binding
                value = resolve(run, guard.value)
                if canonical_input_refs(value, guard.contract):
                    if not task.inputs_prepared:
                        continue
                    value = restore_binding(value, guard.contract, task.runtime.restored_input_values)
                guard.contract.validate(value)
                if guard.owner is not None:
                    from stratbox.actions.model.transitions import check_value
                    if guard_scopes is None:
                        guard_scopes = self._scopes(run)
                    claim = guard_scopes[guard.owner].transition
                    need = next(item for item in claim.inputs if item.port == guard.port)
                    check_value(need, guard.contract, value, claim)
            except (KeyError, ValueError, TypeError, ExecutionFailure) as error:
                return self._blocked(run, task, (self.failure(run, error, task),))
        guards = getattr(task.spec, "guards", ())
        scopes = (guard_scopes or self._scopes(run)) if guards else {}
        for guard in guards:
            scope = scopes[guard.scope_id]
            values, errors, pending = self.scopes.assess(run, scope)
            if self._cancelled(run, task) or run.journal_failed or self.failed():
                break
            if guard.port in pending:
                return Readiness('waiting', wait_reason='scope_obligations')
            if guard.port in errors or guard.port not in values:
                findings = errors.get(guard.port)
                if findings is None:
                    findings = (self.scope_diagnostic(run, scope, ('output', guard.port),
                        'acceptance.output_unavailable', context={'output': guard.port}),)
                return self._blocked(run, task, self.findings(run, findings, scope=scope))
            published = self.scopes.publish(run, scope, tuple(name for name in values
                if name not in errors and name not in pending))
            if not published:
                return self._blocked(run, task, ())
            if self._cancelled(run, task) or run.journal_failed or self.failed():
                break
        # The coordinator rechecks demand before it applies this decision.
        return Readiness('ready')


    def _assess_template_scopes(self, run, prefix, *, publish=False):
        for scope in run.extra_scopes:
            if not scope.scope_id.startswith(prefix) or not scope.required:
                continue
            if publish and not scope.outputs:
                # The final scope check owns outputless obligations. They
                # cannot establish or invalidate a forwarded state occurrence.
                continue
            values, errors, pending = self.scopes.assess(run, scope)
            if errors or pending:
                references = tuple(dict.fromkeys(item.diagnostic_id
                    for findings in errors.values() for item in findings))[-32:]
                raise ExecutionFailure('acceptance.dynamic_scope_rejected', cause_refs=references)
            if publish and not self.scopes.publish(run, scope, tuple(values)):
                raise ExecutionFailure('journal.publication_failed')

    def template_values(self, run, outputs, prefix):
        self._assess_template_scopes(run, prefix)
        return resolve(run, outputs)


    @staticmethod
    def _ports(run):
        return {key: frozenset(task.outputs) if isinstance(task.spec, TaskDescriptor)
            else output_names(task.spec) for key, task in run.tasks.items()}

    def _prepare_expansion(self, run, template, bindings, prefix, parent_task):
        """Close a member's expressions and validate its private slice."""
        from stratbox.actions.plan.models import TemplateInput
        from stratbox.actions.plan.seal import verify_seal, seal_plan
        verify_seal(template, runtime_descriptor=self.values.descriptor)
        local = {item.task_id for item in template.tasks}
        local_scopes = {scope.scope_id for scope in template.scopes}

        def remap_source(source, expression, scope_key):
            def remap_guard(guard):
                return replace(guard, scope_id=scope_key(guard.scope_id))

            return replace_record(source, reference=expression(source.reference),
                guards=tuple(remap_guard(guard) for guard in source.guards),
                scope_use=remap_guard(source.scope_use) if source.scope_use is not None else None)

        def substitute_scope(key):
            return prefix + key if key in local_scopes else key

        def substitute(value):
            if isinstance(value, TemplateInput): return bindings[value.name]
            if isinstance(value, ValueRef):
                return replace(value, task_id=prefix + value.task_id) if value.task_id in local else value
            if isinstance(value, ControlSource):
                return remap_source(value, substitute, substitute_scope)
            if isinstance(value, PreparedCondition):
                return replace_record(value, site_id=prefix + value.site_id,
                    source=substitute(value.source), expected=substitute(value.expected))
            descriptor = self.values.descriptor(value)
            if descriptor is not None and not descriptor.expressions:
                return value
            if isinstance(value, Mapping): return {k: substitute(v) for k, v in value.items()}
            if isinstance(value, tuple): return tuple(substitute(v) for v in value)
            if isinstance(value, list): return [substitute(v) for v in value]
            return value
        children, scopes = [], []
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
                if isinstance(value, ControlSource):
                    return remap_source(value, expression, scope_key)
                if isinstance(value, PreparedCondition):
                    return replace_record(value, source=expression(value.source),
                        expected=expression(value.expected))
                descriptor = self.values.descriptor(value)
                if descriptor is not None and not descriptor.expressions:
                    return value
                if isinstance(value, Mapping): return {key: expression(part) for key, part in value.items()}
                if isinstance(value, tuple): return tuple(expression(part) for part in value)
                if isinstance(value, list): return [expression(part) for part in value]
                return value
            nested_tasks = []
            for child in plan.tasks:
                changes = {'deps': tuple(task_key(key) for key in child.deps),
                    'guards': tuple(replace(guard, scope_id=scope_key(guard.scope_id)) for guard in child.guards),
                    'input_guards': tuple(replace(guard, owner=scope_key(guard.owner), value=expression(guard.value)) for guard in child.input_guards)}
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
                fulfillment_guards={name: tuple(replace(guard, scope_id=scope_key(guard.scope_id))
                    for guard in guards) for name, guards in scope.fulfillment_guards.items()},
                fulfillment=tuple(replace_record(item, expectation=expression(item.expectation))
                                  for item in scope.fulfillment),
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
            updates["input_guards"] = tuple(replace(guard, owner=substitute_scope(guard.owner), value=substitute(guard.value)) for guard in original.input_guards)
            if hasattr(original,"item_guards"):
                updates["item_guards"] = {index:tuple(replace(guard,scope_id=prefix+guard.scope_id) if guard.scope_id in local_scopes else guard
                    for guard in guards) for index,guards in original.item_guards.items()}
            child = replace_record(original,**updates)
            for resource,amount in self.scheduler.claims(child).items():
                if amount > self.scheduler.capacity(resource): raise ExecutionFailure('resource.impossible_claim', context={"subject":resource})
            children.append(child)
        for scope in template.scopes:
            scopes.append(replace_record(scope,scope_id=prefix+scope.scope_id,
                parent_id=(prefix + scope.parent_id if scope.parent_id in local_scopes
                    else scope.parent_id or parent_task),
                outputs=substitute(scope.outputs),
                fulfillment_guards={name: tuple(replace(guard, scope_id=substitute_scope(guard.scope_id))
                    for guard in guards) for name, guards in scope.fulfillment_guards.items()},
                fulfillment=tuple(replace_record(item, expectation=substitute(item.expectation))
                                  for item in scope.fulfillment),
                required_tasks=tuple(prefix+key if key in local else key for key in scope.required_tasks),
                required_scopes=tuple(prefix+key if key in local_scopes else key for key in scope.required_scopes),
                required_checks=tuple(prefix+key if key in local else key for key in scope.required_checks),
                required_effects=tuple(prefix+key if key in local else key for key in scope.required_effects),
                condition=substitute(scope.condition)))
        candidate = replace_record(template,tasks=tuple(children),scopes=tuple(scopes),outputs=substitute(template.outputs),
            intent_id=run.binding.intent_id, catalog_identity=run.binding.catalog_identity,
            effect_constraints=run.binding.constraints)
        try:
            footprint = inspect_plan(candidate, max_nodes=self.settings.max_plan_nodes-run.runtime.admission_nodes,
                max_bytes=self.settings.max_plan_bytes-run.runtime.admission_bytes,
                owned_descriptor=self.values.descriptor)
        except AdmissionRejected as error: raise ExecutionFailure(normalize_exception(error,catalog=run.error_catalog,location=DiagnosticLocation(stage='admission'))[-1]) from error
        external_ports, external_scopes = self._ports(run), self._scopes(run)
        self._check_expansion_identities(run, candidate)
        registry_size = self._registry_size(run)
        try:
            owned = seal_plan(candidate, runtime_descriptor=self.values.descriptor, external_ports=external_ports,
                external_scopes=external_scopes,
                capacities={**dict(self.settings.capacities), 'worker': self.settings.max_workers})
        except ValueError as error:
            raise ExecutionFailure(self.failure(run,error,run.tasks.get(parent_task),stage='admission.instance')) from error
        return PreparedExpansion(owned, footprint, registry_size)

    @staticmethod
    def _registry_size(run):
        return len(run.tasks), len(run.diagnostic_contracts)

    @staticmethod
    def _check_expansion_identities(run, plan):
        task_ids = {child.task_id for child in plan.tasks}
        scope_ids = {scope.scope_id for scope in plan.scopes}
        if len(task_ids) != len(plan.tasks) or task_ids & run.tasks.keys():
            raise ExecutionFailure('plan.duplicate_task')
        if len(scope_ids) != len(plan.scopes) or scope_ids & run.diagnostic_contracts.keys():
            raise ExecutionFailure('plan.duplicate_scope')

    def _check_expansion(self, run, parent, stage, expansion):
        if self._cancelled(run, parent):
            raise ExecutionFailure('execution.cancelled', outcome='cancelled')
        if (self.failed() or run.journal_failed or not run.requests_execution(parent.spec.task_id)
                or parent.state != stage or parent.expansion is not expansion):
            raise ExecutionFailure('execution.service_failed')

    def _expansion_providers(self, run, binding):
        if binding.runtime_activation_id != run.binding.runtime_activation_id:
            raise ExecutionFailure('binding.provider_changed')
        references = {item.role: item for item in binding.providers}
        self.admission.verify_providers(run)
        self.admission.verify_providers(run, references)
        if any(role in run.provider_references and run.provider_references[role] != value
               for role, value in references.items()):
            raise ExecutionFailure('binding.provider_changed')
        return references

    def instantiate(self, run, template, bindings, prefix, parent, step: ExpansionStep, update, *,
                    decision_id):
        """Admit and apply the slice and parent cursor under one graph write."""
        parent_id, stage, expansion = parent.spec.task_id, parent.state, parent.expansion
        self._check_expansion(run, parent, stage, expansion)
        try:
            with run.measure('preparation', 'expansion', descriptor=parent.descriptor):
                prepared = self._prepare_expansion(run, template, bindings, prefix, parent_id)
        except (ExecutionFailure, AdmissionRejected) as error:
            self._check_expansion(run, parent, stage, expansion)
            error.control_stage = 'admission.instance'
            raise
        except Exception:
            self._check_expansion(run, parent, stage, expansion)
            raise
        try:
            with run.measure('admission', 'expansion', descriptor=parent.descriptor):
                self._admit_expansion(run, prepared, parent, parent_id, stage, expansion, step, update, decision_id)
        except (ExecutionFailure, AdmissionRejected) as error:
            error.control_stage = 'admission.instance'
            raise

    def _admit_expansion(self, run, prepared, parent, parent_id, stage, expansion, step, update, decision_id):
        owned, footprint = prepared.plan, prepared.footprint
        parent_binding = parent.binding or run.binding
        try:
            with outside(self.condition):
                binding = self.admission.bind(owned, parent=parent_binding)
        except Exception:
            self._check_expansion(run, parent, stage, expansion)
            raise
        self._check_expansion(run, parent, stage, expansion)
        self._expansion_providers(run, binding)
        self._check_expansion_identities(run, owned)
        context = AdmissionContext('instance', owned, binding, run.run_id, parent_id,
            claims=self.admission.claims(owned), obligations=self.admission.obligations(owned))
        try:
            with outside(self.condition):
                self.admission.admit(context, run=run)
        except Exception:
            self._check_expansion(run, parent, stage, expansion)
            raise
        self._check_expansion(run, parent, stage, expansion)
        self._expansion_providers(run, binding)
        try:
            instance_reservation = self.admission.reserve_instance(run, owned.fingerprint)
        except Exception:
            self._check_expansion(run, parent, stage, expansion)
            raise
        try:
            self._check_expansion(run, parent, stage, expansion)
            references = self._expansion_providers(run, binding)
            self._check_expansion_identities(run, owned)
            # Port and scope declarations stay fixed while this coordinator
            # waits. Cancellation and provider refinement do not alter them.
            if self._registry_size(run) != prepared.registry_size:
                validate_plan(owned, external_ports=self._ports(run), external_scopes=self._scopes(run),
                    capacities={**dict(self.settings.capacities), 'worker': self.settings.max_workers})
            previous_binding = run.binding
            providers = {**run.provider_references, **references}
            revised_binding = self.admission.refine(previous_binding, providers)
            member = tuple(child.task_id for child in owned.tasks), owned.outputs
            next_expansion = update(member)
            self.admission.reserve(footprint.nodes, footprint.bytes, run)
            owners = []
            try:
                for child in owned.tasks:
                    owner = 'plan-input:' + run.run_id + ':' + child.task_id
                    owners.append(owner)
                    literals = tuple(getattr(child, name, None)
                        for name in ('inputs', 'items', 'initial', 'selector', 'forwarded', 'condition'))
                    command = getattr(child, 'command', None)
                    if command is not None:
                        literals = (*literals, command.parameters)
                    self.values.pin_graph(literals, owner)
                    self.staging.pin(self.values.references(literals), owner)
                run.register_expansion(parent_id, step, owned.tasks, owned.scopes, binding=binding,
                    expansion=next_expansion, run_binding=revised_binding, provider_references=providers)
            except BaseException:
                for owner in owners:
                    self.values.release(owner)
                    self.staging.release(owner)
                self.admission.unreserve(footprint.nodes, footprint.bytes, run)
                raise
            # The registered slice stays in the run even if a mandatory
            # instance fact subsequently fails.
            if revised_binding is not previous_binding:
                fact = self.record(run, 'binding.resolved', binding_id=revised_binding.binding_id,
                    reservation_id=instance_reservation,
                    parent_binding_id=previous_binding.binding_id,
                    provider_roles=tuple(sorted(references)))
                if fact is None:
                    if not run.journal_failed:
                        raise ExecutionFailure('execution.service_failed')
                    return
            selection = {'decision_id': decision_id}
            if step.kind == 'map':
                selection.update(member_index=step.key,
                    member_binding_identity=fingerprint(('map/member-binding', decision_id,
                        next_expansion['sequence_identity'], step.key)))
            elif step.kind == 'dispatch':
                selection['branch'] = step.key
            else:
                selection['pass_number'] = step.key
            fact = self.record(run, 'instance.admitted', task=parent, scope_id=parent_id,
                reservation_id=instance_reservation, instance_identity=owned.fingerprint,
                binding_id=binding.binding_id, parent_binding_id=binding.parent_binding_id,
                **selection)
            if fact is None and not run.journal_failed:
                raise ExecutionFailure('execution.service_failed')
        finally:
            self.admission.release_instance(instance_reservation)


    def member_effect_state(self, children):
        keys = {key for child in children for key in child.runtime.effect_ids}
        receipts = [self.effects.cached(key) for key in keys]
        if any(receipt is None or receipt.status == 'unknown' for receipt in receipts):
            return 'unknown'
        if any(receipt.status == 'rejected' for receipt in receipts):
            return 'rejected'
        return 'confirmed' if receipts else None


    @staticmethod
    def _terminal_children(run, keys):
        children = [run.tasks[key] for key in keys]
        return children if all(is_terminal(child.state) for child in children) else None

    def _assess_member(self, run, reference, children):
        required = {child.spec.task_id for child in children if child.spec.required}
        relevant = [run.tasks[key] for key in required | referenced_tasks(reference)]
        effects = self.member_effect_state(relevant)
        status, uses = member_assessment(run, reference, required_tasks=required, effects=effects)
        unsuccessful_status = self._unsuccessful_member(children, effects, relevant=relevant)
        if status is not None and unsuccessful_status == 'unknown':
            # A selected producer can be uncertain without having a published use.
            status = 'unknown'
        return status, uses, effects, unsuccessful_status

    def registered_outcome(self, run, task) -> Literal['unknown', 'blocked'] | None:
        """Settle a registered expansion from existing state after a journal failure."""
        spec, state = task.spec, task.expansion
        if spec.kind == 'map':
            members, port = state['active'].values(), spec.item_output
            unknown = 'unknown' in state['statuses'].values()
        else:
            members = (state['active'],)
            port = spec.state_output if spec.kind == 'repeat' else spec.output_port
            unknown = False
        for keys, outputs in members:
            children = self._terminal_children(run, keys)
            if children is None:
                return None
            status, _, _, _ = self._assess_member(run, outputs.get(port), children)
            unknown = unknown or status == 'unknown'
        return 'unknown' if unknown else 'blocked'

    @staticmethod
    def _origins(uses):
        return tuple(origin for use in uses for origin in (use.origins or (use.origin,)))

    def advance(self, run, task):
        """Advance structural work or return an unpublished result candidate."""
        kind = task.spec.kind
        try:
            if kind == 'collect':
                return self._collect(run, task)
            if kind == 'map':
                return self._map(run, task)
            if kind == 'repeat':
                return self._repeat(run, task)
            if kind == 'dispatch':
                return self._dispatch(run, task)
        except ControlPending:
            if kind == 'map' and task.expansion is None and self._cancelled(run, task):
                return self._cancelled_map(run, task)
            return None
        raise ExecutionFailure('plan.unknown_structural_kind')

    def _collect(self, run, task):
        spec = task.spec
        values, bindings, outcomes, required_failures = [], [], [], []
        scopes = self._scopes(run)
        for index, item in enumerate(spec.items):
            children = dependency_members(run, item)
            required = set()

            def member_scope(scope):
                required.update(scope.required_tasks)
                for child in scope.required_scopes:
                    member_scope(scopes[child])

            guards = spec.item_guards.get(index, ())
            for guard in guards:
                member_scope(scopes[guard.scope_id])
            relevant = [run.tasks[key] for key in required or referenced_tasks(item)]
            effects = self.member_effect_state(relevant)
            try:
                value = resolve(run, item)
                status, _ = member_assessment(run, item, required_tasks=required, effects=effects)
                if status is None:
                    return None
                accepted = True
                for guard in guards:
                    _, errors, pending = self.scopes.assess(run, scopes[guard.scope_id])
                    if guard.port in pending:
                        return None
                    accepted &= guard.port not in errors
                if not accepted:
                    status = unsuccessful((status, 'failed'))
                if is_usable_completion(status) or spec.completion == 'diagnostic':
                    values.append(value)
                    bindings.append(item)
                elif index not in spec.optional_items and spec.completion == 'all_selected':
                    required_failures.append(status)
            except (KeyError, ValueError, TypeError, ExecutionFailure):
                value = None
                status = self._unsuccessful_member(children, effects)
                if index not in spec.optional_items and spec.completion != 'eligible_subset':
                    required_failures.append(status)
            outcomes.append(member_outcome(item, index, status, children, value,
                effect_state=effects, identity=self.values.identity(item)))
        findings = ()
        if len(values) < spec.min_items:
            finding = self.diagnostic(run, 'collection.minimum_members_not_met', task, stage='collection')
            findings = self.findings(run, (finding,), task)
        if 'unknown' in required_failures:
            status = 'unknown'
        elif self._cancelled(run, task) or 'cancelled' in required_failures:
            status = 'cancelled'
        elif required_failures or len(values) < spec.min_items:
            status = 'failed'
        else:
            status = 'partial' if spec.completion != 'diagnostic' and any(
                item.outcome == 'partial' for item in outcomes) else 'succeeded'
        return StructureResult(status, {'items': tuple(values), 'outcomes': tuple(outcomes)}, findings,
            {'items': tuple(bindings)}, fact=('collection.completed',
                {'units': len(spec.items), 'statuses': {item.ordinal: item.outcome for item in outcomes}}))

    @staticmethod
    def _unsuccessful_member(children, effects, *, relevant=None):
        relevant = children if relevant is None else relevant
        if effects == 'unknown' or any(child.state == 'unknown' for child in relevant):
            return 'unknown'
        if any(child.state == 'cancelled' for child in children):
            return 'cancelled'
        return 'failed'

    @staticmethod
    def _check_map_size(value, maximum):
        if type(value) not in {tuple, list}:
            raise ExecutionFailure('graph.control_invalid', context={'kind': 'map', 'subject': 'items'})
        if len(value) > maximum:
            error = ExecutionFailure('map.item_limit')
            error.control_stage = 'graph.control.map'
            raise error

    def _cancelled_map(self, run, task):
        """Describe only available bounded members without declaring graph work."""
        spec = task.spec
        source = spec.items
        try:
            if (source.guards or source.qualifications or isinstance(source.reference, CanonicalValueRef)):
                raise KeyError
            if not source.basis_projection and not source.projection and type(source.reference) in {tuple, list}:
                self._check_map_size(source.reference, spec.max_items)
            value = resolve(run, source.reference)
            value = project(project(value, source.basis_projection), source.projection)
            self._check_map_size(value, spec.max_items)
            items = tuple(value)
        except (KeyError, ValueError, TypeError, ExecutionFailure):
            finding = self.diagnostic(run, 'map.membership_unavailable', task, stage='map')
            return StructureResult('cancelled', {'items': (), 'outcomes': ()},
                self.findings(run, (finding,), task))
        outcomes = tuple(member_outcome(item, index, 'cancelled', identity=self.values.identity(item))
            for index, item in enumerate(items))
        statuses = dict.fromkeys(range(len(items)), 'cancelled')
        return StructureResult('cancelled', {'items': (), 'outcomes': outcomes},
            fact=('map.completed', {'units': len(items), 'statuses': statuses}))

    def _map(self, run, task):
        spec = task.spec
        state = task.expansion
        if state is None:
            if self._cancelled(run, task):
                return self._cancelled_map(run, task)
            source = spec.items
            if not source.basis_projection and not source.projection and type(source.reference) in {tuple, list}:
                self._check_map_size(source.reference, spec.max_items)

            def membership(value):
                self._check_map_size(value, spec.max_items)
                items = tuple(value)
                identity = self.control.identity(items)
                return 'membership', {'count': len(items), 'sequence_identity': identity,
                    'template_identity': spec.template.fingerprint}, items

            decision = self.control.decide(run, task, kind='map', site_id=spec.task_id,
                sources=(('items', source),), evaluate=membership)
            items = decision.value
            run.declare_map_membership(
                spec.task_id, count=len(items), template_shape=_template_shape(spec.template))
            self._pin_value(run, task, items)
            state = {'items': items, 'reference': decision.bindings[0], 'decision_id': decision.decision_id,
                'sequence_identity': decision.selection['sequence_identity'], 'next': 0, 'active': {},
                'results': {}, 'bindings': {}, 'statuses': {}, 'outcomes': {}, 'origins': {}}

        if self._cancelled(run, task):
            self._cancel_map_members(run, state)
        for index, (keys, outputs) in tuple(state['active'].items()):
            children = self._terminal_children(run, keys)
            if children is None:
                continue
            status, uses, effects, unsuccessful_status = self._assess_member(
                run, outputs[spec.item_output], children)
            if is_usable_completion(status):
                try:
                    value = self.template_values(run, outputs, f'{spec.task_id}/item{index}/')[spec.item_output]
                    self._pin_value(run, task, value)
                    state['results'][index] = value
                    state['bindings'][index] = outputs[spec.item_output]
                    state['origins'][index] = self._origins(uses)
                except (ExecutionFailure, KeyError, ValueError, TypeError):
                    status = 'failed'
            if status == 'failed':
                status = unsuccessful_status
            state['statuses'][index] = status
            item = state['items'][index]
            outcome = member_outcome(item, index, status, children, state['results'].get(index),
                effect_state=effects, identity=self.values.identity(item))
            self._pin_value(run, task, outcome)
            state['outcomes'][index] = outcome
            del state['active'][index]

        while (not run.journal_failed and not self._cancelled(run, task) and 'admission_failure' not in state
                and len(state['active']) < spec.window and state['next'] < len(state['items'])):
            index = state['next']
            reference = append_control_path(state['reference'], str(index))
            def update(member):
                return {**state, 'active': {**state['active'], index: member}, 'next': index + 1}

            try:
                self.instantiate(run, spec.template, {spec.item_input: reference},
                    f'{spec.task_id}/item{index}/', task, ExpansionStep('map', index), update,
                    decision_id=state['decision_id'])
            except StateProtocolError:
                raise
            except Exception as error:
                if getattr(error, 'outcome', None) == 'cancelled':
                    run.request_task_cancel(spec.task_id)
                elif task.expansion is None:
                    raise
                else:
                    # Finish already registered members and preserve their known
                    # outcomes even though this expansion cannot proceed.
                    state['admission_failure'] = self.failure(run, error, task, stage='admission.instance')
                break
            state = task.expansion
        if run.journal_failed:
            return None
        cancelled = self._cancelled(run, task)
        if cancelled:
            self._cancel_map_members(run, state)
        failure = state.get('admission_failure')
        if state['active'] or (not cancelled and failure is None and state['next'] < len(state['items'])):
            return None
        if cancelled:
            for index in range(state['next'], len(state['items'])):
                item = state['items'][index]
                state['statuses'][index] = 'cancelled'
                state['outcomes'][index] = member_outcome(item, index, 'cancelled',
                    identity=self.values.identity(item))
        results = sorted(state['results'])
        statuses = state['statuses']
        subset = spec.completion == 'eligible_subset' and (bool(results) or not state['items'])
        accepted = subset or all(is_usable_completion(status) for status in statuses.values())
        if 'unknown' in statuses.values():
            status = 'unknown'
        elif cancelled:
            status = 'cancelled'
        elif failure is not None or not accepted:
            status = 'failed'
        else:
            status = 'partial' if 'partial' in statuses.values() else 'succeeded'
        outputs = {'items': tuple(state['results'][index] for index in results),
            'outcomes': tuple(state['outcomes'][index] for index in sorted(state['outcomes']))}
        return StructureResult(status, outputs, findings=(failure,) if failure is not None else (), output_bindings={
            'items': tuple(state['bindings'][index] for index in results)},
            origins=tuple(origin for group in state['origins'].values() for origin in group),
            fact=('map.completed', {'units': len(state['items']), 'statuses': dict(statuses),
                'decision_id': state['decision_id']}))

    @staticmethod
    def _cancel_map_members(run, state):
        keys = tuple(key for member_ids, _ in state['active'].values() for key in member_ids)
        if keys:
            run.request_tasks_cancel(keys)

    def _dispatch(self, run, task):
        spec = task.spec
        if task.expansion is None:
            if self._cancelled(run, task):
                return StructureResult('cancelled')
            from stratbox.core.materials.selection import select_dispatch

            def choose(selector, forwarded=None):
                selection = select_dispatch(spec.selector_kind, selector, forwarded)
                template = spec.alternatives.get(selection.key)
                if template is None:
                    raise ExecutionFailure(selection.missing_code, context={'subject': selection.key})
                return 'branch', {'key': selection.key, 'template_identity': template.fingerprint}, selection.key

            sources = (('selector', spec.selector),)
            if spec.selector_kind == 'material_format':
                sources += (('forwarded', spec.forwarded),)
            decision = self.control.decide(run, task, kind='dispatch', site_id=spec.task_id,
                sources=sources, evaluate=choose)
            key = decision.value
            template = spec.alternatives[key]
            run.declare_dispatch_branch(spec.task_id, key=key, template_shape=_template_shape(template))
            prefix = f'{spec.task_id}/{key}/'
            reference = decision.bindings[-1]
            self.instantiate(run, template, {spec.input_name: reference}, prefix, task, ExpansionStep('dispatch', key),
                lambda member: {'active': member, 'prefix': prefix}, decision_id=decision.decision_id)
        if run.journal_failed or is_terminal(task.state):
            return None
        state = task.expansion
        keys, outputs = state['active']
        children = self._terminal_children(run, keys)
        if children is None:
            return None
        status, uses, _, _ = self._assess_member(run, outputs[spec.output_port], children)
        if status == 'unknown':
            return StructureResult(status)
        if self._cancelled(run, task):
            return StructureResult('cancelled')
        if not is_usable_completion(status):
            return StructureResult(status)
        value = self.template_values(run, outputs, state['prefix'])[spec.output_port]
        if self._cancelled(run, task):
            return StructureResult('cancelled')
        return StructureResult(status, {spec.output_port: value},
            output_bindings={spec.output_port: outputs[spec.output_port]}, origins=self._origins(uses))

    def _repeat(self, run, task):
        spec = task.spec
        state = task.expansion
        if state is None:
            if self._cancelled(run, task):
                return StructureResult('cancelled')
            decision = self.control.decide(run, task, kind='repeat', site_id=f'{spec.task_id}/start',
                sources=(('initial', spec.initial),),
                evaluate=lambda value: ('start', {'pass_number': 1,
                    'template_identity': spec.template.fingerprint}, value))
            self._pin_value(run, task, decision.value)
            next_pass = 1
        else:
            keys, outputs = state['active']
            children = self._terminal_children(run, keys)
            if children is None:
                return None
            status, uses, _, _ = self._assess_member(run, outputs[spec.state_output], children)
            if status == 'unknown':
                return StructureResult(status)
            if self._cancelled(run, task):
                return StructureResult('cancelled')
            if not is_usable_completion(status):
                return StructureResult(status)
            current_pass = state['pass']
            prefix = f'{spec.task_id}/pass{current_pass}/'
            self._assess_template_scopes(run, prefix, publish=True)
            next_pass = current_pass + 1
            reference = outputs[spec.state_output]
            scope_use = next((OutputGuard(scope.scope_id, spec.state_output) for scope in run.extra_scopes
                if scope.scope_id.startswith(prefix) and scope.parent_id == spec.task_id
                and isinstance(reference, ValueRef) and isinstance(scope.outputs.get(spec.state_output), ValueRef)
                and scope.outputs[spec.state_output] == reference), None)
            source = ControlSource(reference, guards=(scope_use,) if scope_use else (),
                qualifications=spec.state_qualifications, origin=f'state:{spec.state_output}', scope_use=scope_use)

            def assess(value):
                if predicate_matches(value, spec.stop):
                    outcome = 'converged'
                elif current_pass == spec.max_passes:
                    outcome = 'limit'
                else:
                    outcome = 'continue'
                selection = {'pass_number': current_pass, 'predicate_identity': fingerprint(spec.stop)}
                if outcome == 'continue':
                    selection['next_pass'] = next_pass
                return outcome, selection, value

            decision = self.control.decide(run, task, kind='repeat', site_id=f'{spec.task_id}/assess/{current_pass}',
                sources=(('state', source),), evaluate=assess)
            converged = decision.outcome == 'converged'
            if converged:
                run.exhaust_repeat(spec.task_id)
            assessed = {'pass_number': current_pass, 'converged': converged,
                'decision_id': decision.decision_id, 'outcome': decision.outcome}
            if self.record(run, 'iteration.assessed', task=task, **assessed) is None:
                return None
            if run.journal_failed or is_terminal(task.state):
                return None
            if self._cancelled(run, task):
                return StructureResult('cancelled')
            self._pin_value(run, task, decision.value)
            if converged:
                return StructureResult('succeeded', {'state': decision.value},
                    output_bindings={'state': decision.bindings[0]}, origins=self._origins(uses))
            if decision.outcome == 'limit':
                finding = self.diagnostic(run, 'iteration.limit_without_convergence', task, stage='repeat')
                findings = self.findings(run, (finding,), task)
                return StructureResult('cancelled' if self._cancelled(run, task) else 'failed', findings=findings)

        reference = decision.bindings[0]
        shape = _template_shape(spec.template) if next_pass == 1 else None
        run.declare_repeat_pass(spec.task_id, pass_number=next_pass, template_shape=shape)
        self.instantiate(run, spec.template, {spec.state_input: reference},
            f'{spec.task_id}/pass{next_pass}/', task, ExpansionStep('repeat', next_pass),
            lambda member: {'pass': next_pass, 'active': member}, decision_id=decision.decision_id)
        return None

    def output_uses(self, run, task, result):
        """Structural forwarding retains origin, while reports have their own purpose."""
        if not result.outputs:
            return {}
        origins = result.origins
        if origins is None:
            origins = self._origins(referenced_uses(run, getattr(task.spec, 'items', ())))
        return {name: output_use(run, task, name, outcome=result.outcome,
            role='diagnostic' if name == 'outcomes' or getattr(task.spec, 'completion', None) == 'diagnostic' else 'data',
            accepted=True if name == 'outcomes' else None, origins=origins) for name in result.outputs}
