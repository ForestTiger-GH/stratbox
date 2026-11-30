"""Immutable runtime selections without provider handles or credentials."""
from __future__ import annotations

from collections.abc import Mapping
from dataclasses import dataclass, field
from types import MappingProxyType
from uuid import uuid4

from stratbox.actions.model.immutable import fingerprint
from stratbox.core.effects.contracts import EffectAdmission
from stratbox.actions.model.invocation import ExecutionConstraints
from stratbox.shared.errors import ErrorRef, error_refs, StratboxValueError


@dataclass(frozen=True, slots=True)
class ProviderReference:
    role: str
    instance_identity: str
    provider_id: str | None = None
    scope_identity: str | None = None
    guarantees: frozenset[str] = frozenset()


def provider_reference(role, provider, *, service_identity):
    from stratbox.core.runtime.capabilities import ProviderBinding
    selected = provider.provider if isinstance(provider, ProviderBinding) else provider
    # The process-local token deliberately prevents reuse across unqualified
    # plain adapters. Public bindings may additionally supply logical metadata.
    identity = fingerprint((service_identity, role, id(selected)))
    if isinstance(provider, ProviderBinding):
        return ProviderReference(role, identity, provider.provider_id,
            fingerprint(provider.scope_id) if provider.scope_id is not None else None,
            provider.capability.guarantees)
    return ProviderReference(role, identity)


@dataclass(frozen=True, slots=True)
class ExecutionBinding:
    binding_id: str
    plan_identity: str
    build_identity: str
    catalog_identity: str | None
    intent_id: str | None
    providers: tuple[ProviderReference, ...]
    resource_profile: Mapping[str, int]
    reference_basis: str
    journal_identity: str
    constraints: ExecutionConstraints
    deferred_providers: tuple[str, ...] = ()
    parent_binding_id: str | None = None
    input_persistence: str = 'ephemeral'
    budget_profile: Mapping[str, int | float | None] = field(default_factory=dict)

    def __post_init__(self):
        object.__setattr__(self, 'providers', tuple(self.providers))
        object.__setattr__(self, 'resource_profile', MappingProxyType(dict(self.resource_profile)))
        object.__setattr__(self, 'budget_profile', MappingProxyType(dict(self.budget_profile)))
        object.__setattr__(self, 'deferred_providers', tuple(sorted(set(self.deferred_providers))))

    @classmethod
    def create(cls, plan, providers, capacities, *, reference_basis, journal_identity,
               deferred=(), parent_binding_id=None, budgets=None):
        values = dict(plan_identity=plan.fingerprint, build_identity=plan.build_identity,
            catalog_identity=plan.catalog_identity, intent_id=plan.intent_id,
            providers=tuple(sorted(providers, key=lambda item: item.role)),
            resource_profile=MappingProxyType(dict(capacities)), reference_basis=reference_basis,
            journal_identity=journal_identity, constraints=plan.effect_constraints,
            deferred_providers=tuple(sorted(set(deferred))), parent_binding_id=parent_binding_id,
            input_persistence=plan.input_persistence, budget_profile=MappingProxyType(dict(budgets or {})))
        # A binding is an actual selected occurrence; equivalent goals and plans
        # can run independently and retain their separate resource lifetimes.
        return cls(fingerprint((uuid4().hex, values)), **values)


@dataclass(frozen=True, slots=True)
class AdmissionContext:
    phase: str
    plan: object
    binding: ExecutionBinding
    run_id: str | None = None
    task_id: str | None = None
    effect: EffectAdmission | None = None
    claims: Mapping[str, int] = field(default_factory=dict)
    obligations: tuple[str, ...] = ()

    def __post_init__(self):
        if self.phase not in {'plan', 'instance', 'effect'}:
            raise StratboxValueError('admission.phase_invalid')
        object.__setattr__(self, 'claims', MappingProxyType(dict(self.claims)))
        object.__setattr__(self, 'obligations', tuple(self.obligations))


@dataclass(frozen=True, slots=True)
class AdmissionDecision:
    admitted: bool
    phase: str
    binding_id: str
    reasons: tuple[ErrorRef, ...] = ()
    claims: Mapping[str, int] = field(default_factory=dict)
    obligations: tuple[str, ...] = ()

    def __post_init__(self):
        if type(self.admitted) is not bool or self.phase not in {'plan', 'instance', 'effect'}:
            raise StratboxValueError('admission.decision_invalid')
        object.__setattr__(self, 'reasons', error_refs(self.reasons))
        if len(self.reasons) > 32:
            raise StratboxValueError('admission.decision_invalid')
        object.__setattr__(self, 'claims', MappingProxyType(dict(self.claims)))
        object.__setattr__(self, 'obligations', tuple(self.obligations))
        if not self.admitted and not self.reasons:
            raise StratboxValueError('admission.rejection_reason_required')

    @classmethod
    def accept(cls, context):
        return cls(True, context.phase, context.binding.binding_id,
                   claims=context.claims, obligations=context.obligations)

    @classmethod
    def reject(cls, context, *reasons):
        return cls(False, context.phase, context.binding.binding_id, reasons,
                   context.claims, context.obligations)


def assess_constraints(context):
    """Pure policy over immutable facts; physical providers still enforce CAS."""
    constraints = context.binding.constraints
    failures = []
    if context.effect is None:
        from stratbox.actions.plan.models import CommandTask
        def commands(plan):
            for task in plan.tasks:
                if isinstance(task, CommandTask):
                    yield task.command
                if getattr(task, 'template', None) is not None:
                    yield from commands(task.template)
                for branch in getattr(task, 'alternatives', {}).values():
                    yield from commands(branch)
        effects = frozenset(effect for command in commands(context.plan) for effect in command.effects)
        if constraints.allowed_effects is not None and effects - constraints.allowed_effects:
            failures.append('admission.effect_constraint')
    else:
        effect = context.effect
        if constraints.allowed_effects is not None and effect.kind not in constraints.allowed_effects:
            failures.append('admission.effect_constraint')
        if not constraints.permits_destination(effect.resource):
            failures.append('admission.destination_constraint')
        if not constraints.allow_deletion and effect.deletion:
            failures.append('admission.deletion_constraint')
        if not constraints.allow_replacement and effect.replacement:
            failures.append('admission.replacement_constraint')
    return AdmissionDecision.reject(context, *failures) if failures else AdmissionDecision.accept(context)
