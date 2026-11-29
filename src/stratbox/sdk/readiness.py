"""Readiness is derived from the selected plan, bindings and actual inputs."""
from __future__ import annotations
from stratbox.shared.errors import StratboxValueError

from dataclasses import dataclass
from stratbox.shared.errors import Diagnostic, DiagnosticLocation, standard_error_catalog


@dataclass(frozen=True, slots=True)
class ReadinessCheck:
    code: str
    phase: str
    status: str
    task_id: str | None = None
    detail: str = ''
    conditional: bool = False
    diagnostic_id: str | None = None

    def __post_init__(self):
        if self.status not in {'ready', 'deferred', 'blocked'}:
            raise StratboxValueError('readiness.status_invalid')


@dataclass(frozen=True, slots=True)
class PreflightReport:
    action_id: str
    plan_identity: str | None
    build_identity: str | None
    checks: tuple[ReadinessCheck, ...]
    required_providers: tuple[str, ...] = ()
    target_id: str | None = None
    diagnostics: tuple[Diagnostic, ...] = ()

    def diagnostic(self, identifier):
        for occurrence in self.diagnostics:
            if occurrence.diagnostic_id == identifier:
                return occurrence
        raise KeyError(identifier)

    @property
    def admissible(self):
        return not any(check.status == 'blocked' and not check.conditional for check in self.checks)

    @property
    def status(self):
        if not self.admissible:
            return 'blocked'
        return 'conditional' if any(check.status != 'ready' for check in self.checks) else 'ready'


def _commands(plan, *, conditional=False, prefix=''):
    from stratbox.actions.plan.models import CommandTask, MapTask, RepeatTask, DispatchTask
    for task in plan.tasks:
        condition = conditional or task.condition is not None
        path = prefix + task.task_id
        if isinstance(task, CommandTask):
            yield path, task, condition
        elif isinstance(task, (MapTask, RepeatTask)):
            yield from _commands(task.template, conditional=condition, prefix=path + '/')
        elif isinstance(task, DispatchTask):
            for name, alternative in sorted(task.alternatives.items()):
                yield from _commands(alternative, conditional=True, prefix=path + '/' + name + '/')


def assess_plan(box, plan, *, resolve_methods=True):
    """A successful check permits an attempt; output qualification remains live.

    Scientific input checks run in their owning methods after material inspection
    and operand resolution. Preflight never labels an unseen layout as reviewed.
    """
    from stratbox.core.runtime.capabilities import ProviderBinding, CapabilityRequirement, select_provider
    from stratbox.actions.plan.seal import verify_plan
    snapshot = box._plan_snapshot(plan)
    verify_plan(plan, expected_build=box.build_identity, expected_catalog=snapshot.identity)
    checks, providers, diagnostics, declared_effects = [], set(), [], set()
    from stratbox.core.execution.errors import normalize_exception
    catalog = snapshot.errors
    def failure(error, task, stage):
        occurrences = normalize_exception(error, catalog=catalog,
            location=DiagnosticLocation(action_id=task.command.id, scope_id=task.scope_id,
                task_id=task.task_id, stage=stage, intent_id=plan.intent_id))
        diagnostics.extend(occurrences)
        return occurrences[-1]
    for path, task, conditional in _commands(plan):
        command = task.command
        declared_effects.update(command.effects)
        declared = command.scientific_limitations
        if declared:
            for limitation in declared:
                checks.append(ReadinessCheck(limitation, 'scientific_binding', 'blocked', path,
                    'Declared by the selected immutable domain binding and enforced before method invocation.', conditional))
        else:
            checks.append(ReadinessCheck('readiness.binding_selected', 'binding', 'ready', path,
                                          'Selected immutable method binding.', conditional))
        if resolve_methods:
            try:
                command.method.resolve()
            except (ImportError, AttributeError, TypeError, ValueError) as error:
                occurrence = failure(error, task, 'preflight')
                checks.append(ReadinessCheck('readiness.method_unavailable', 'binding', 'blocked', path,
                                              type(error).__name__, conditional, occurrence.diagnostic_id))
        for role in sorted(command.required_providers):
            providers.add(role)
            if role in box.providers:
                provider = box.providers[role]
                try:
                    if isinstance(provider, ProviderBinding):
                        select_provider(CapabilityRequirement(role), (provider,))
                    elif provider is None:
                        raise StratboxValueError('provider.unavailable')
                except ValueError as error:
                    occurrence = failure(error, task, 'preflight')
                    checks.append(ReadinessCheck(occurrence.code, 'provider', 'blocked', path, role,
                                                  conditional, occurrence.diagnostic_id))
                else:
                    status = 'deferred' if isinstance(provider, ProviderBinding) and provider.readiness == 'degraded' else 'ready'
                    checks.append(ReadinessCheck('readiness.provider_bound', 'provider', status, path, role, conditional))
            elif role == 'notification_state':
                checks.append(ReadinessCheck('readiness.default_notification_state', 'provider', 'ready', path,
                                              'The execution session supplies its ordinary in-memory notification state.', conditional))
            elif role in {'http', 'filestore', 'secrets'}:
                checks.append(ReadinessCheck('readiness.default_provider_resolution', 'provider', 'deferred', path, role, conditional))
            else:
                occurrence = failure(StratboxValueError('provider.missing', context={'subject': role}), task, 'preflight')
                checks.append(ReadinessCheck(occurrence.code, 'provider', 'blocked', path, role,
                                              conditional, occurrence.diagnostic_id))
        if command.source_requirements:
            checks.append(ReadinessCheck('readiness.source_layout_and_semantics', 'semantic_use', 'deferred', path,
                                          'Actual source attribution, layout and period/subject semantics are checked by this method.', conditional))
        if command.id.startswith(('command.calculate.', 'command.calculation.')):
            checks.append(ReadinessCheck('readiness.operand_closure', 'calculation', 'deferred', path,
                                          'Method-specific operands, comparability and coverage are checked on resolved input.', conditional))
        if command.effects:
            checks.append(ReadinessCheck('readiness.effect_preconditions', 'effect', 'deferred', path,
                                          ', '.join(sorted(command.effects)), conditional))
    if (plan.effect_constraints.allowed_effects is not None
            and declared_effects - plan.effect_constraints.allowed_effects):
        occurrences = normalize_exception(StratboxValueError('admission.effect_constraint'), catalog=catalog,
            location=DiagnosticLocation(action_id=plan.action_id, stage='preflight', intent_id=plan.intent_id))
        diagnostics.extend(occurrences)
        checks.append(ReadinessCheck('admission.effect_constraint', 'intent_constraint', 'blocked',
            diagnostic_id=occurrences[-1].diagnostic_id))
    checks.append(ReadinessCheck('readiness.output_acceptance', 'acceptance', 'deferred',
                                 detail='Actual outcomes, output contracts and selected member obligations are assessed after execution.'))
    return PreflightReport(plan.action_id, plan.fingerprint, plan.build_identity, tuple(checks),
                           tuple(sorted(providers)), getattr(plan.target, 'id', plan.target) if isinstance(plan.target, str) or hasattr(plan.target, 'id') else None,
                           tuple(diagnostics))


def preflight(box, action, *, inputs=None, parameters=None, target=None, outputs=None,
              constraints=None, anchor=None, resolve_methods=True):
    from stratbox.actions.plan import PreparedPlan
    try:
        if isinstance(action, PreparedPlan):
            if any(value is not None for value in (inputs, parameters, target, outputs, constraints, anchor)):
                raise StratboxValueError('sdk.prepared_plan_arguments')
            plan = action
        else:
            plan = box.prepare(action, inputs=inputs, parameters=parameters, target=target, outputs=outputs,
                               constraints=constraints, anchor=anchor)
        return assess_plan(box, plan, resolve_methods=resolve_methods)
    except (ValueError, TypeError, KeyError) as error:
        identifier = action if isinstance(action, str) else getattr(action, 'id', getattr(action, 'action_id', None))
        if (not isinstance(identifier, str) or len(identifier) > 256
                or any(ord(character) < 32 or ord(character) == 127 for character in identifier)):
            identifier = None
        from stratbox.core.execution.errors import normalize_exception
        snapshot = getattr(box, '_base_snapshot', None)
        catalog = snapshot.errors if snapshot is not None else getattr(box, '_errors', None) or standard_error_catalog()
        occurrences = normalize_exception(error, catalog=catalog,
            location=DiagnosticLocation(action_id=identifier, stage='preparation'))
        return PreflightReport(identifier or '<unknown>', None, None,
            (ReadinessCheck(occurrences[-1].code, 'preparation', 'blocked', detail=type(error).__name__,
                           diagnostic_id=occurrences[-1].diagnostic_id),),
            target_id=target if isinstance(target, str) else getattr(target, 'id', None), diagnostics=occurrences)
