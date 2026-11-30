"""Bound plan admission, provider selection and finite reservations."""
from __future__ import annotations
from dataclasses import replace
from uuid import uuid4
from stratbox.shared.errors import DiagnosticLocation
from stratbox.shared.errors.failures import ExecutionFailure, error_code
from stratbox.core.observability.diagnostics import diagnostic_for
from stratbox.shared.data.codecs.identity import fingerprint
from stratbox.shared.data.codecs.isolation import measure_size as _size
from stratbox.core.execution.admission.binding import ExecutionBinding, AdmissionDecision, provider_reference, assess_constraints

from stratbox.core.execution.coordinator.state import _Task


class Admission:
    def __init__(self, *, settings, providers, journal, guard, error_catalog, condition, scheduler, retain, record):
        self.settings, self.providers, self.journal = settings, providers, journal
        self.admission_guard, self.error_catalog = guard, error_catalog
        self.condition, self.scheduler, self.retain, self.record = condition, scheduler, retain, record
        self.plan_bytes = self.plan_nodes = 0
        self.namespace = uuid4().hex

    def reserve(self,nodes,size,run=None):
        if run is not None and run.admission_nodes+nodes > self.settings.max_plan_nodes:
            raise ExecutionFailure("admission.plan_nodes")
        if run is not None and run.admission_bytes+size > self.settings.max_plan_bytes:
            raise ExecutionFailure("admission.plan_bytes")
        if self.plan_nodes+nodes > self.settings.max_admitted_nodes: raise ExecutionFailure("admission.total_nodes")
        if self.plan_bytes+size > self.settings.max_admitted_plan_bytes: raise ExecutionFailure("admission.total_plan_bytes")
        self.plan_nodes += nodes; self.plan_bytes += size
        if run is not None:
            run.admission_nodes += nodes; run.admission_bytes += size

    def unreserve(self, nodes, size, run=None):
        self.plan_nodes -= nodes
        self.plan_bytes -= size
        if run is not None:
            run.admission_nodes -= nodes
            run.admission_bytes -= size


    def bind(self, plan, *, parent=None):
        references, deferred = {}, set()
        def inspect(current, conditional=False):
            for spec in current.tasks:
                command = getattr(spec, 'command', None)
                if command is not None:
                    roles = command.required_providers | command.optional_providers
                    for role in roles:
                        if conditional or spec.condition is not None or role in command.optional_providers:
                            deferred.add(role)
                        else:
                            self.resolve_provider(role)
                            references[role] = provider_reference(role, self.providers[role],
                                service_identity=self.namespace)
                if getattr(spec, 'template', None) is not None:
                    inspect(spec.template, True)
                for alternative in getattr(spec, 'alternatives', {}).values():
                    inspect(alternative, True)
        inspect(plan)
        return ExecutionBinding.create(plan, references.values(),
            {**dict(self.settings.capacities), 'worker': self.settings.max_workers},
            reference_basis=plan.build_identity,
            journal_identity=fingerprint((self.namespace, id(self.journal))),
            deferred=deferred - references.keys(), parent_binding_id=parent.binding_id if parent else None,
            budgets={name: getattr(self.settings.run_limits, name)
                     for name in self.settings.run_limits.__dataclass_fields__})


    def admit(self, context, *, run=None, catalog=None):
        decision = assess_constraints(context)
        if decision.admitted and self.admission_guard is not None:
            decision = self.admission_guard(context)
            if not isinstance(decision, AdmissionDecision):
                raise ExecutionFailure('admission.decision_required')
            if decision.phase != context.phase or decision.binding_id != context.binding.binding_id:
                raise ExecutionFailure('admission.decision_mismatch')
            if decision.claims != context.claims or decision.obligations != context.obligations:
                raise ExecutionFailure('admission.decision_mismatch')
        if not decision.admitted:
            selected = run.error_catalog if run is not None else catalog if catalog is not None else self.error_catalog
            location = DiagnosticLocation(action_id=getattr(context.plan, 'action_id', None),
                run_id=context.run_id, task_id=context.task_id,
                stage='admission.' + context.phase, intent_id=context.binding.intent_id)
            reasons = tuple(diagnostic_for(reason, catalog=selected, location=location)
                for reason in decision.reasons)
            summary = diagnostic_for('admission.rejected', catalog=selected, location=location,
                context={'phase': context.phase, 'binding_ref': context.binding.binding_id,
                    'reason_codes': tuple(reason.code for reason in decision.reasons),
                    'reason_count': len(decision.reasons), 'claims_ref': fingerprint(context.claims),
                    'obligations_ref': fingerprint(context.obligations)},
                cause_refs=tuple(reason.diagnostic_id for reason in reasons))
            if run is not None:
                task = run.tasks.get(context.task_id)
                for occurrence in (*reasons, summary):
                    self.retain(run, occurrence, task)
            failure = ExecutionFailure(summary)
            failure.diagnostics = (*reasons, summary)
            failure.admission_decision = decision
            raise failure
        return decision


    def claims(self, plan):
        """Largest finite task claim; the scheduler owns simultaneous demand."""
        claims = {}
        for spec in plan.tasks:
            for resource, amount in self.scheduler.claims(_Task(spec)).items():
                claims[resource] = max(claims.get(resource, 0), amount)
            for nested in (getattr(spec, 'template', None), *getattr(spec, 'alternatives', {}).values()):
                if nested is not None:
                    for resource, amount in self.claims(nested).items():
                        claims[resource] = max(claims.get(resource, 0), amount)
        return claims


    @staticmethod
    def obligations(plan):
        return tuple(sorted({name for scope in plan.scopes for name in
            (*scope.required_tasks, *scope.required_scopes, *scope.required_checks, *scope.required_effects)}))


    def verify_providers(self, run, references=None):
        for role, previous in (run.provider_references if references is None else references).items():
            if role not in self.providers:
                raise ExecutionFailure('binding.provider_changed')
            current = provider_reference(role, self.providers[role], service_identity=self.namespace)
            if current != previous:
                raise ExecutionFailure('binding.provider_changed')


    @staticmethod
    def refine(binding, references):
        providers = tuple(sorted(references.values(), key=lambda item: item.role))
        if binding.providers == providers:
            return binding
        return replace(binding, binding_id=fingerprint((binding.binding_id, providers)),
            providers=providers,
            deferred_providers=tuple(name for name in binding.deferred_providers if name not in references),
            parent_binding_id=binding.binding_id)


    def resolve_bound(self, run, role, task=None):
        with self.condition:
            value = self.resolve_provider(role)
            reference = provider_reference(role, self.providers[role], service_identity=self.namespace)
            previous = run.provider_references.get(role)
            if previous is not None and previous != reference:
                raise ExecutionFailure('binding.provider_changed')
            run.provider_references[role] = reference
            if previous is None:
                original = run.binding
                run.binding = self.refine(original, run.provider_references)
                self.record(run, 'binding.resolved', binding_id=run.binding.binding_id,
                    parent_binding_id=original.binding_id, provider_role=role,
                    provider_instance_identity=reference.instance_identity)
            if task is not None and task.binding is not None:
                selected = {item.role: item for item in task.binding.providers}
                selected[role] = reference
                original = task.binding
                task.binding = self.refine(original, selected)
                if task.binding is not original:
                    self.record(run, 'binding.resolved', task, binding_id=task.binding.binding_id,
                        parent_binding_id=original.binding_id, provider_role=role,
                        provider_instance_identity=reference.instance_identity)
            return value


    def release(self,run):
        self.plan_nodes -= run.admission_nodes; self.plan_bytes -= run.admission_bytes
        run.admission_nodes = run.admission_bytes = 0


    def compact(self,run):
        nodes = min(run.admission_nodes,len(run.tasks)+len(run.scopes)+1)
        size = min(run.admission_bytes,_size((run.tasks,run.scopes,tuple(run.diagnostics))))
        self.plan_nodes -= run.admission_nodes-nodes; self.plan_bytes -= run.admission_bytes-size
        run.admission_nodes,run.admission_bytes = nodes,size


    def resolve_provider(self, role):
        with self.condition:
            if role in self.providers:
                from stratbox.core.runtime.capabilities import ProviderBinding, CapabilityRequirement, select_provider
                value = self.providers[role]
                if isinstance(value, ProviderBinding):
                    try: return select_provider(CapabilityRequirement(role), (value,)).provider
                    except ValueError as error: raise ExecutionFailure(error_code(error)) from error
                if value is None: raise ExecutionFailure('provider.unavailable', context={"subject":role})
                return value
            if role in {"http", "filestore", "secrets"}:
                from stratbox.core.runtime.discovery import active_providers
                from stratbox.core.runtime.providers import local_providers
                bundle = active_providers() or local_providers()
                for name in ("http", "filestore", "secrets"):
                    self.providers.setdefault(name, getattr(bundle, name))
                return self.providers[role]
            raise ExecutionFailure('provider.missing', context={"subject":role})


