"""Physical work sharing, descriptor lifetimes and independent logical demand."""
from __future__ import annotations
from time import monotonic
from collections.abc import Mapping
from stratbox.actions.model import Applicability, MethodRef, SemanticPredicate
from stratbox.shared.errors import StratboxError

from stratbox.core.execution.state.transitions import is_terminal
from stratbox.core.execution.values.identity import code_identity
from stratbox.core.execution.values.work_basis import WorkBasis, dependency_basis, invocation_shape, python_activation
from stratbox.core.runtime.capabilities import ProviderSelectionPort


_OBSERVED_READS = frozenset({'network.read', 'network.receive'})


class WorkValues:
    def __init__(self, *, values, staging, condition, runtime: ProviderSelectionPort):
        self.values, self.staging, self.condition, self.runtime = values, staging, condition, runtime
        self.inflight, self.completed, self.generations = {}, {}, {}
        self.retained_bytes = self.cache_bytes = 0
        self._python_activation = python_activation()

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
            if run.phase == 'finished': continue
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
                if key not in needed and is_terminal(task.state) and task.spec is not task.descriptor:
                    self.staging.release("output:" + run.run_id + ":" + key)
                    self.values.release("output:" + run.run_id + ":" + key)
                    run.compact_task(key)


    @staticmethod
    def qualification_neutral(task, inputs):
        """Physical representations bind logical evidence after shared work."""
        command = task.spec.command
        if command.qualified_method:
            return False
        policy = command.logical_output
        return policy.kind == 'material_binding' or (
            policy.kind == 'acquisition' and set(inputs) <= {policy.input_name})


    def physical_input_basis(self, item):
        """Equal bytes retain the authority needed to access their carrier."""
        from stratbox.shared.data.materials.attribution import IdentifiedMaterial, SourceClaim
        from stratbox.shared.data.materials.carriers import ImmutableMaterialRef, Material, StagedMaterialRef
        from stratbox.shared.data.products import EncodedProduct
        descriptor = self.values.descriptor(item)
        if descriptor is None or descriptor.physical_identity is None or descriptor.contains_enum:
            return None
        material = item.material if isinstance(item, IdentifiedMaterial) else item
        if isinstance(item, IdentifiedMaterial) and (not isinstance(item.claim, SourceClaim)
                or isinstance(material, Material) and material.source_id not in (None, item.claim.source_id)):
            # The normal decoder validates attributed buffers before reading.
            return None
        if type(material) is ImmutableMaterialRef:
            access = ('retained', material.provider_id, material.provider_scope,
                material.location, material.guarantee, material.effect_id, material.accepted_value_id)
        elif type(material) is StagedMaterialRef:
            access = ('staged', material.provider_scope, material.session_id, material.stage_id)
        elif type(material) is Material:
            access = ('buffered',)
        elif type(material) is EncodedProduct:
            access = ('encoded_product',)
        else:
            return None
        return descriptor.physical_identity, getattr(material, 'charset', None), access


    def activation_matches(self):
        if self._python_activation is not None and python_activation() != self._python_activation:
            self._python_activation = None
            self.inflight.clear()
            for key in self.completed:
                self.values.release('cache:' + key)
            self.completed.clear()
            self.cache_bytes = 0
        return self._python_activation is not None


    def allows_reuse(self, command):
        reuse = command.reuse
        applicability = command.applicability
        # A stable secret-provider selection does not version the resolved secret.
        provider_roles = command.required_providers | command.optional_providers
        return (reuse.inflight_eligible and not command.scientific_limitations
            and 'secrets' not in provider_roles
            and isinstance(command.method, MethodRef) and command.method.work_dependencies is not None
            and (not command.effects or reuse.observation_scoped and command.effects <= _OBSERVED_READS)
            and (not reuse.observation_scoped or command.logical_output.kind == 'acquisition')
            and (applicability is None or type(applicability) is Applicability
                and all(type(predicate) is SemanticPredicate for predicate in applicability.predicates))
            and self.activation_matches())


    @staticmethod
    def resolve_implementation(method):
        try:
            return method.resolve()
        except Exception:
            # The ordinary worker owns import and resolution diagnostics.
            return None


    def acquisition_basis(self, run, command, inputs, parameters, http_provider):
        from stratbox.core.materials.acquisition import acquisition_placement, transport_contract
        from stratbox.shared.data.materials.acquisition import RequestSpec

        name = command.logical_output.input_name
        request = inputs.get(name)
        if type(request) is not RequestSpec or request.freshness != 'observation':
            return None
        placement = acquisition_placement(command.settings, parameters)
        transport = 'declared'  # Pure custom commands may declare logical acquisition output.
        if command.effects or 'http' in command.required_providers or 'http' in command.optional_providers:
            if placement != 'buffered' or 'retained' in inputs:
                return None
            transport = transport_contract(http_provider)
            if transport is None:
                return None
        descriptor = self.values.descriptor(request)
        if descriptor is None or descriptor.transport_identities is None or descriptor.contains_enum:
            return None
        projected, legacy = descriptor.transport_identities
        request_basis = legacy if transport == 'legacy' else projected
        if request_basis is None:
            return None
        return (transport, request_basis, request.freshness, request.observation_id or run.run_id, placement,
            {port: self.values.work_identity(value) for port, value in inputs.items() if port != name})


    def input_basis(self, run, command, inputs, parameters, http_provider):
        policy = command.logical_output
        if policy.kind == 'acquisition':
            return self.acquisition_basis(run, command, inputs, parameters, http_provider)
        if policy.kind == 'material_binding':
            from stratbox.core.materials.access import stable_material_charset

            physical = self.physical_input_basis(inputs.get(policy.input_name))
            if physical is None or not stable_material_charset(physical[1]):
                return None
            return {name: physical if name == policy.input_name else self.values.work_identity(value)
                for name, value in inputs.items()}
        return {name: self.values.work_identity(value) for name, value in inputs.items()}


    def key(self, run, task, inputs, accepted_snapshot, *, parameters, implementation, http_provider=None):
        command = task.spec.command
        if implementation is None or not self.allows_reuse(command):
            return None
        policy = command.logical_output
        try:
            basis = self.input_basis(run, command, inputs, parameters, http_provider)
            dependencies = dependency_basis(command.method.work_dependencies, self.values,
                inputs=inputs, settings=command.settings, parameters=parameters)
            if basis is None or dependencies is None:
                return None
            settings = command.settings
            target = command.target if command.target is not None else run.plan.target
            if command.qualified_method:
                if policy.kind != 'preserve':
                    basis = (basis, {name: self.values.work_identity(value) for name, value in inputs.items()})
            else:
                if policy.neutral_parameters:
                    parameters = {name: value for name, value in parameters.items() if name not in policy.neutral_parameters}
                if policy.ignore_settings:
                    settings = None
                if policy.ignore_target:
                    target = None
            provider_roles = command.required_providers | command.optional_providers
            return WorkBasis(command=command.id,
                method=(command.method.locator, code_identity(implementation)),
                invocation_shape=invocation_shape(command, self.values), input_kind=policy.kind,
                inputs=(tuple(inputs), basis), settings=self.values.work_identity(settings),
                parameters=(tuple(parameters), self.values.work_identity(parameters)),
                target=self.values.work_identity(target),
                acceptance=None if self.qualification_neutral(task, inputs) else accepted_snapshot.work_basis(),
                dependencies=dependencies, build=run.plan.build_identity, catalog=run.binding.catalog_identity,
                activation_id=run.binding.runtime_activation_id,
                providers=self.runtime.work_references(provider_roles),
                python=self._python_activation).fingerprint()
        except (StratboxError, TypeError, ValueError, RecursionError):
            # Opaque or unsupported identity inputs can execute independently.
            return None


    def producer_needed(self,task):
        with self.condition:
            generation = self.generations.get(task.generation_id)
            return bool(generation and self.active_demands(generation))


    def active_demands(self, generation):
        """Detach ended demand once; cancellation makes a generation non-joinable."""
        now = monotonic()
        for key, (run, task) in tuple(generation.demands.items()):
            if (not run.requests_execution(task.descriptor.task_id)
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


