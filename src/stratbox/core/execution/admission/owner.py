"""Bound plan admission, provider selection and finite reservations."""
from __future__ import annotations
from collections.abc import Mapping
from dataclasses import replace
from uuid import uuid4
from stratbox.shared.errors import DiagnosticLocation
from stratbox.shared.errors.failures import ExecutionFailure, error_code
from stratbox.core.observability.diagnostics import diagnostic_for
from stratbox.shared.data.codecs.identity import fingerprint
from stratbox.shared.data.codecs.isolation import measure_size as _size
from stratbox.core.execution.admission.binding import ExecutionBinding, AdmissionDecision, provider_reference, assess_constraints

from stratbox.core.execution.coordinator.synchronization import outside


class Admission:
    def __init__(self, *, settings, providers, journal, capacity, guard, error_catalog, condition,
                 scheduler, retain, record, effect_lookup):
        self.settings, self.providers = settings, providers
        self.journal, self.capacity = journal, capacity
        self.admission_guard, self.error_catalog = guard, error_catalog
        self.condition, self.scheduler, self.retain, self.record = condition, scheduler, retain, record
        self.effect_lookup = effect_lookup
        self.plan_bytes = self.plan_nodes = 0
        self.namespace = uuid4().hex
        self._owned_http = None
        self._closed = False

    def close(self):
        """Release only the local transport constructed by this service."""
        with self.condition:
            self._closed = True
            owned, self._owned_http = self._owned_http, None
        if owned is not None:
            owned.close()

    def reserve(self,nodes,size,run=None):
        if run is not None and run.admission_nodes+nodes > self.settings.max_plan_nodes:
            raise ExecutionFailure("admission.plan_nodes")
        if run is not None and run.admission_bytes+size > self.settings.max_plan_bytes:
            raise ExecutionFailure("admission.plan_bytes")
        if self.plan_nodes+nodes > self.settings.max_admitted_nodes: raise ExecutionFailure("admission.total_nodes")
        if self.plan_bytes+size > self.settings.max_admitted_plan_bytes: raise ExecutionFailure("admission.total_plan_bytes")
        self.plan_nodes += nodes; self.plan_bytes += size
        if run is not None:
            run.runtime.admission_nodes += nodes
            run.runtime.admission_bytes += size

    def unreserve(self, nodes, size, run=None):
        self.plan_nodes -= nodes
        self.plan_bytes -= size
        if run is not None:
            run.runtime.admission_nodes -= nodes
            run.runtime.admission_bytes -= size


    @staticmethod
    def _capacity_denial(error):
        return error_code(error) in {'evidence.capacity_exhausted',
            'evidence.projection_capacity_exhausted', 'evidence.physical_capacity_exhausted',
            'journal.capacity_exhausted', 'journal.byte_capacity_exhausted',
        }


    def settlement_selected(self, command, inputs):
        """Recognize a bounded existing obligation before granting fallback.

        This is only an admission hint. Every effect in a reduced-capacity
        command must revalidate its exact retained kind, resource and intent.
        No scientific value traversal or guessed effect identifier is used.
        """
        from stratbox.core.effects.contracts import EffectReceipt
        if command.settlement_only:
            return True
        if not command.effects or not isinstance(inputs, Mapping) or len(inputs) > 32:
            return False
        for value in inputs.values():
            if isinstance(value, EffectReceipt):
                previous = self.effect_lookup(value.effect_id)
                if (previous is not None and previous.status in {'unknown', 'confirmed'}
                        and previous.kind in command.effects and previous.kind == value.kind
                        and previous.resource == value.resource
                        and fingerprint(previous.intent) == fingerprint(value.intent)):
                    return True
            elif isinstance(value, Mapping):
                identity = value.get('id')
                if not isinstance(identity, str) or not 0 < len(identity) <= 1024:
                    continue
                previous = self.effect_lookup(identity)
                if (previous is not None and previous.status in {'unknown', 'confirmed'}
                        and previous.kind in command.effects
                        and fingerprint(previous.intent) == fingerprint(value)):
                    return True
        return False


    def reserve_completion(self, run, task, accepted_snapshot, *, inputs):
        """Reserve the known canonical minimum before this logical use runs.

        A shared producer still has separately committed logical consumers.
        Their output rows and direct dependency edges therefore need separate
        reservations. Unknown output sizes are checked by the exact commit.
        """
        if task.capacity_reserved:
            return
        output_slots = len(task.spec.command.outputs)
        dependencies = {record['accepted_use_ref'] for record in accepted_snapshot.records
            if record.get('accepted_use_ref') is not None}
        lease_id = run.run_id + ':' + task.spec.task_id
        # Retain the identifier even across an ambiguous reservation response;
        # idempotent release can then remove an already durable lease.
        task.runtime.capacity_reserved = True
        settlement = False
        try:
            with outside(self.condition):
                try:
                    self.capacity.reserve_work(lease_id, output_slots=output_slots,
                        dependency_slots=len(dependencies) * output_slots)
                except Exception as error:
                    if not self._capacity_denial(error) or not self.settlement_selected(task.spec.command, inputs):
                        raise
                    self.capacity.release_work(lease_id)
                    self.capacity.reserve_work(lease_id, output_slots=output_slots,
                        dependency_slots=len(dependencies) * output_slots, settlement=True)
                    settlement = True
        except BaseException:
            self.release_completion(run, task)
            raise
        task.runtime.settlement_only = settlement


    def release_completion(self, run, task):
        """Release unused service room after commit, abort or cancellation."""
        if task.capacity_reserved:
            with outside(self.condition):
                self.capacity.release_work(run.run_id + ':' + task.spec.task_id)
            task.runtime.capacity_reserved = False


    def reserve_plan(self, run):
        """Retain finite control-fact capacity until the terminal run fact."""
        run.runtime.capacity_reserved = True
        try:
            with outside(self.condition):
                lease_id = 'plan:' + run.run_id
                try:
                    self.capacity.reserve_work(lease_id, output_slots=0, service_only=True)
                except Exception as error:
                    tasks = tuple(run.tasks.values())
                    if (not self._capacity_denial(error) or not tasks or not all(
                            getattr(task.spec, 'kind', None) == 'command'
                            and self.settlement_selected(task.spec.command, task.spec.inputs)
                            for task in tasks)):
                        raise
                    self.capacity.release_work(lease_id)
                    self.capacity.reserve_work(lease_id, output_slots=0,
                        service_only=True, settlement=True)
        except BaseException:
            self.release_plan(run)
            raise


    def release_plan(self, run):
        if run.capacity_reserved:
            with outside(self.condition):
                self.capacity.release_work('plan:' + run.run_id)
            run.runtime.capacity_reserved = False


    def reserve_instance(self, run, identity):
        """Reserve publication of a dynamic graph slice before exposing it."""
        lease_id = 'instance:' + run.run_id + ':' + identity
        try:
            with outside(self.condition):
                self.capacity.reserve_work(lease_id, output_slots=0, service_only=True)
        except BaseException:
            self.release_instance(lease_id)
            raise
        return lease_id


    def release_instance(self, lease_id):
        with outside(self.condition):
            self.capacity.release_work(lease_id)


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
            for resource, amount in self.scheduler.claims(spec).items():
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
            references = dict(run.provider_references)
            references[role] = reference
            previous_run = run.binding
            run_binding = self.refine(previous_run, references)
            previous_task = task.binding if task is not None else None
            task_binding = previous_task
            if task is not None and task.binding is not None:
                selected = {item.role: item for item in task.binding.providers}
                selected[role] = reference
                task_binding = self.refine(previous_task, selected)
            events = []
            for owner, binding, parent in ((None, run_binding, previous_run), (task, task_binding, previous_task)):
                if binding is not parent:
                    events.append((owner, dict(binding_id=binding.binding_id,
                        parent_binding_id=parent.binding_id, provider_role=role,
                        provider_instance_identity=reference.instance_identity)))
            if previous is None or events:
                run.refine_binding(run_binding, references,
                    task_id=task.spec.task_id if task is not None else None, task_binding=task_binding)
            for owner, metadata in events:
                self.record(run, 'binding.resolved', owner, **metadata)
            return value


    def release(self,run):
        self.plan_nodes -= run.admission_nodes; self.plan_bytes -= run.admission_bytes
        run.runtime.admission_nodes = run.runtime.admission_bytes = 0


    def compact(self,run):
        nodes = min(run.admission_nodes,len(run.tasks)+len(run.scopes)+1)
        size = min(run.admission_bytes,_size((run.tasks,run.scopes,tuple(run.diagnostics))))
        self.plan_nodes -= run.admission_nodes-nodes; self.plan_bytes -= run.admission_bytes-size
        run.runtime.admission_nodes, run.runtime.admission_bytes = nodes, size


    def resolve_provider(self, role):
        with self.condition:
            if self._closed:
                raise ExecutionFailure('execution.service_closed')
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
                bundle = active_providers()
                if bundle is None:
                    bundle = local_providers(network_parallelism=self.settings.capacities.get('network', 1))
                    if 'http' not in self.providers:
                        self._owned_http = bundle.http
                    else:
                        bundle.http.close()
                for name in ("http", "filestore", "secrets"):
                    self.providers.setdefault(name, getattr(bundle, name))
                return self.providers[role]
            raise ExecutionFailure('provider.missing', context={"subject":role})


