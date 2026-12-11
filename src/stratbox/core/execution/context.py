"""Occurrence-scoped command capabilities, independent of coordinator state."""
from __future__ import annotations
from dataclasses import dataclass
from collections.abc import Callable
from stratbox.core.execution.activity import ProgressReporter
from stratbox.shared.errors.failures import ExecutionFailure


_NO_PROGRESS = ProgressReporter()


def command_progress(context):
    """Use the optional command progress port when it is available."""
    return getattr(context, 'progress', _NO_PROGRESS)


def lookup_expected_effect(context, effect_id, *, resource, intent):
    if isinstance(context, CommandContext):
        return context.lookup_effect(effect_id, expected=('storage.write', resource, intent))
    return context.lookup_effect(effect_id)


class _LockedMeter:
    """A cumulative run meter synchronized through its supplied resource lock."""
    __slots__ = ('_meter', '_lock')
    def __init__(self, meter, lock): self._meter, self._lock = meter, lock
    def __getattr__(self, name):
        value = getattr(self._meter, name)
        if not callable(value): return value
        def locked(*args, **kwargs):
            with self._lock: return value(*args, **kwargs)
        return locked


class ProducerMeter(_LockedMeter):
    """Resources of one logical producer with the active generation's clock."""
    __slots__ = ('_remaining',)
    def __init__(self, meter, lock, remaining):
        super().__init__(meter, lock)
        self._remaining = remaining
    def seconds_left(self): return self._remaining()
    def checkpoint(self):
        if self.seconds_left() <= 0: raise ExecutionFailure('execution.deadline', outcome='cancelled')
    def __getattr__(self, name):
        value = super().__getattr__(name)
        if name not in {'check', 'charge', 'account_output'}: return value
        def active(*args, **kwargs):
            if not kwargs.get('completed', False): self.checkpoint()
            return value(*args, **kwargs)
        return active


@dataclass(frozen=True, slots=True)
class ProviderSelection:
    """Qualified provider identity metadata without a mutable provider handle."""
    role: str
    provider_id: str
    scope_id: str | None


@dataclass(frozen=True, slots=True)
class CommandPorts:
    binding: Callable
    checkpoint: Callable
    remaining: Callable
    provider: Callable
    provider_binding: Callable
    accepted_input: Callable
    verify_source_use: Callable
    verify_acquisition: Callable
    verify_inspection: Callable
    verify_certificate: Callable
    diagnostic: Callable
    stage: Callable
    open_staged: Callable
    execute_effect: Callable
    lookup_effect: Callable
    reconcile_effect: Callable
    update_intent: Callable
    journal_members: Callable
    verify_journal_source: Callable
    product_requirements: Callable | None = None
    scientific_inputs_qualified: Callable | None = None
    read_retention_basis: Callable | None = None
    close: Callable | None = None
    open_material: Callable | None = None
    budget_view: object | None = None
    progress: ProgressReporter = _NO_PROGRESS


class CommandContext:
    """Only declared provider/effect capabilities and bounded read-only evidence."""
    __slots__ = ('run_id', 'task_id', 'action_id', 'parameters', 'target', 'inputs',
                 'evidence', 'qualifications', 'effect_receipts', '_budget', '_ports', 'method_identity', 'build_identity')
    def __init__(self, *, run_id, task_id, action_id, parameters, target, inputs,
                 budget, ports, method_identity, build_identity):
        self.run_id, self.task_id, self.action_id = run_id, task_id, action_id
        self.parameters, self.target, self.inputs = parameters, target, inputs
        self._budget, self._ports = budget, ports
        self.method_identity, self.build_identity = method_identity, build_identity
        self.evidence, self.qualifications, self.effect_receipts = [], [], {}
    @property
    def binding(self): return self._ports.binding()
    @property
    def budget(self): return self._ports.budget_view or self._budget
    @property
    def progress(self): return self._ports.progress
    def spend(self, resource, amount): self.budget.charge(resource, amount)
    def checkpoint(self): self._ports.checkpoint()
    def _close(self, error=None):
        if self._ports.close is not None:
            self._ports.close(error)
    def check_cancelled(self): self.checkpoint()
    def remaining_seconds(self):
        self.checkpoint()
        return self._ports.remaining()
    def provider(self, role): return self._ports.provider(role)
    def provider_binding(self, role): return self._ports.provider_binding(role)
    def accepted_input(self, name): return self._ports.accepted_input(name)
    def scientific_inputs_qualified(self, *, permitted_assumptions=()):
        """Check exact scientific input witnesses before proposing a claim.

        This read-only check creates no authority. Acceptance still verifies
        the actual output, declared rule and live reliance obligations.
        """
        check = self._ports.scientific_inputs_qualified
        return bool(check(permitted_assumptions=permitted_assumptions)) if check is not None else False
    def product_requirements(self, requirements):
        """Resolve product obligations in this run's admitted catalog snapshot."""
        if self._ports.product_requirements is None:
            from stratbox.shared.errors import StratboxValueError
            raise StratboxValueError('product.definition_unavailable')
        return self._ports.product_requirements(requirements)
    def verify_source_use(self, use, *, accepted_use_ref=None, value_identity=None):
        return self._ports.verify_source_use(use, accepted_use_ref=accepted_use_ref, value_identity=value_identity)
    def verify_acquisition_evidence(self, evidence, *, accepted_use_ref=None, value_identity=None):
        return self._ports.verify_acquisition(evidence, accepted_use_ref=accepted_use_ref, value_identity=value_identity)
    def verify_material_inspection(self, inspection, material): return self._ports.verify_inspection(inspection, material)
    def verify_validation_certificate(self, certificate, *, accepted_use_ref=None, value_identity=None):
        return self._ports.verify_certificate(certificate, accepted_use_ref=accepted_use_ref, value_identity=value_identity)
    def journal_members(self, fact):
        """Resolve bounded notification members of an exact committed fact."""
        return self._ports.journal_members(fact)
    def verify_journal_source(self, source):
        return self._ports.verify_journal_source(source)
    def diagnostic(self, error, *, stage='command'): return self._ports.diagnostic(error, stage=stage)
    def use(self, evidence):
        self.checkpoint()
        self.evidence.append(evidence)
    def qualify(self, output_name, evaluation, *, kind='scientific_derivation', proof=None):
        """Submit a method evaluation for the selected rule and exact output.

        This records a candidate evaluation only. Acceptance verifies catalog
        competence, exact accepted operands and the actual output before it can
        create a canonical claim. Domain-native proof stays bounded and opaque
        to the generic executor.
        """
        self.checkpoint()
        from stratbox.core.execution.contracts import OutputQualification
        if len(self.qualifications) >= 128:
            from stratbox.shared.errors import StratboxValueError
            raise StratboxValueError('qualification.tokens_invalid')
        self.qualifications.append(OutputQualification(output_name, kind, evaluation, proof))
    def stage(self, **properties): return self._ports.stage(**properties)
    def open_staged(self, value): return self._ports.open_staged(value)
    def open_material(self, value):
        if self._ports.open_material is not None:
            return self._ports.open_material(value, self)
        from stratbox.core.materials.access import open_verified_material
        return open_verified_material(value, self)
    def lookup_effect(self, effect_id, *, expected=None):
        return self._ports.lookup_effect(effect_id, expected=expected)
    def reconcile_effect(self, effect_id, lookup): return self._ports.reconcile_effect(effect_id, lookup)
    def read_retention_basis(self, effect_id, *, max_bytes):
        if self._ports.read_retention_basis is None:
            from stratbox.shared.errors.failures import ExecutionFailure
            raise ExecutionFailure('effect.retention_basis_invalid')
        return self._ports.read_retention_basis(effect_id, max_bytes=max_bytes)
    def effect(self, kind, effect_id, action, *, reconcile=None, resource=None, intent=None, retention_basis=None):
        options = dict(reconcile=reconcile, resource=resource, intent=intent)
        if retention_basis is not None:
            options['retention_basis'] = retention_basis
        receipt = self._ports.execute_effect(kind, effect_id, action, **options)
        self.effect_receipts[effect_id] = receipt
        return receipt
    def update_effect_intent(self, effect_id, intent): return self._ports.update_intent(effect_id, intent)
