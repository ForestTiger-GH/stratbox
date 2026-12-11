"""Readiness is derived from the selected plan, bindings and actual inputs."""
from __future__ import annotations
from stratbox.shared.errors import StratboxValueError

from dataclasses import dataclass, field, fields
import json
from stratbox.shared.errors import Diagnostic, DiagnosticLocation, standard_error_catalog
from stratbox.shared.errors.context import safe_reference, reference_context
from stratbox.core.runtime.capabilities import missing_operation_code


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
    catalog_identity: str | None = field(default=None, kw_only=True)
    truncated: bool = field(default=False, kw_only=True)
    assessed_commands: int = field(default=0, kw_only=True)
    truncation_reason: str | None = field(default=None, kw_only=True)
    diagnostics_omitted_count: int = field(default=0, kw_only=True)
    _catalog_snapshot: object = field(default=None, repr=False, compare=False, kw_only=True)

    @property
    def error_catalog(self):
        return self._catalog_snapshot.errors if self._catalog_snapshot is not None else standard_error_catalog()

    def diagnostic(self, identifier):
        for occurrence in self.diagnostics:
            if occurrence.diagnostic_id == identifier:
                return occurrence
        raise KeyError(identifier)

    @property
    def admissible(self):
        return not self.truncated and not any(check.status == 'blocked' and not check.conditional for check in self.checks)

    @property
    def status(self):
        if not self.admissible:
            return 'blocked'
        return 'conditional' if any(check.status != 'ready' for check in self.checks) else 'ready'


def _commands(plan, *, conditional=False, prefix=''):
    from stratbox.actions.plan.models import CommandTask, MapTask, RepeatTask, DispatchTask
    for task in plan.tasks:
        condition = conditional or bool(task.condition)
        path = prefix + task.task_id
        if isinstance(task, CommandTask):
            yield path, task, condition
        elif isinstance(task, (MapTask, RepeatTask)):
            yield from _commands(task.template, conditional=True, prefix=path + '/')
        elif isinstance(task, DispatchTask):
            for name, alternative in sorted(task.alternatives.items()):
                yield from _commands(alternative, conditional=True, prefix=path + '/' + name + '/')


class _ReadinessLimit(Exception):
    def __init__(self, dimension, current, limit):
        self.dimension, self.current, self.limit = dimension, current, limit


class _ReadinessBudget:
    def __init__(self, max_bytes, max_text):
        self.max_bytes, self.max_text, self.used = max_bytes, max_text, 3072

    def admit(self, value):
        from stratbox.shared.errors.projection import diagnostic_view
        data = diagnostic_view(value) if isinstance(value, Diagnostic) else {
            field.name: getattr(value, field.name) for field in fields(value)}
        for member in data.values():
            if isinstance(member, str) and len(member) > self.max_text:
                raise _ReadinessLimit('text', len(member), self.max_text)
        size = len(json.dumps(data, ensure_ascii=True, separators=(',', ':')).encode()) + 1
        if self.used + size > self.max_bytes:
            raise _ReadinessLimit('bytes', self.used, self.max_bytes)
        self.used += size


class _LimitedList(list):
    """Reserve one terminal capacity finding instead of silently dropping work."""
    def __init__(self, limit, dimension, budget):
        super().__init__()
        self.limit, self.dimension, self.budget = limit, dimension, budget

    def append(self, value):
        if len(self) >= self.limit - 1:
            raise _ReadinessLimit(self.dimension, len(self), self.limit)
        self.budget.admit(value)
        super().append(value)

    def extend(self, values):
        for value in values:
            self.append(value)


def assess_plan(box, plan, *, resolve_methods=True, max_checks=2000,
                max_diagnostics=256, max_commands=1000, max_bytes=262144, max_text=2048):
    """Check a bounded selected plan without promising execution success.

    Scientific input checks run in their owning methods after material inspection
    and operand resolution. An incomplete readiness assessment is blocked and
    records the exhausted capacity explicitly.
    """
    if any(type(value) is not int or value < 1 for value in
            (max_checks, max_diagnostics, max_commands, max_text)) or type(max_bytes) is not int or max_bytes < 4096:
        raise StratboxValueError('readiness.limit_invalid')
    from stratbox.actions.plan.seal import verify_plan
    from stratbox.core.observability.diagnostics import normalize_exception
    snapshot = box._plan_snapshot(plan)
    verify_plan(plan, expected_build=box.build_identity, expected_catalog=snapshot.identity)
    from stratbox.actions.preparation.verification import validate_catalog_binding
    validate_catalog_binding(plan, snapshot)
    budget = _ReadinessBudget(max_bytes, max_text)
    checks, diagnostics = _LimitedList(max_checks, 'checks', budget), _LimitedList(max_diagnostics, 'diagnostics', budget)
    providers, declared_effects = set(), set()
    provider_offers = {}
    catalog, assessed, exhausted = snapshot.errors, 0, None
    def failure(error, task, stage):
        occurrences = normalize_exception(error, catalog=catalog,
            location=DiagnosticLocation(action_id=task.command.id, scope_id=task.scope_id,
                task_id=task.task_id, stage=stage, intent_id=plan.intent_id))
        diagnostics.extend(occurrences)
        return occurrences[-1]
    try:
        for path, task, conditional in _commands(plan):
            if assessed >= max_commands:
                raise _ReadinessLimit('commands', assessed, max_commands)
            assessed += 1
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
                status = box._describe_role(role)
                if status in {'ready', 'degraded'}:
                    check_status = 'ready' if status == 'ready' else 'deferred'
                    checks.append(ReadinessCheck('readiness.provider_bound', 'provider', check_status,
                                                 path, role, conditional))
                elif status == 'deferred':
                    checks.append(ReadinessCheck('readiness.default_provider_resolution', 'provider', 'deferred', path, role, conditional))
                else:
                    code = status if '.' in status else 'provider.' + status
                    occurrence = failure(StratboxValueError(code, context=reference_context(subject=role)), task, 'preflight')
                    checks.append(ReadinessCheck(occurrence.code, 'provider', 'blocked', path, role,
                                                  conditional, occurrence.diagnostic_id))
            for requirement in command.access_requirements:
                role = requirement.role
                subject = role + '.' + requirement.operation
                deferred_role = conditional or role in command.optional_providers
                selected_operation = requirement.selected(command.settings, command.parameters)
                operation_conditional = deferred_role or selected_operation is not True
                if not deferred_role and role not in provider_offers:
                    provider_offers[role] = box._provider_read_operations(role)
                offer = None if deferred_role else provider_offers[role]
                if offer is not None and requirement.operation not in offer and not operation_conditional:
                    code = missing_operation_code(requirement)
                    context = reference_context(subject=subject, phase='selection') if code == 'provider.capability_missing' else None
                    occurrence = failure(StratboxValueError(code, context=context), task, 'preflight')
                    checks.append(ReadinessCheck(occurrence.code, 'provider_operation', 'blocked',
                                                 path, subject, diagnostic_id=occurrence.diagnostic_id))
                else:
                    status = ('ready' if offer is not None and requirement.operation in offer
                        and selected_operation is not None else 'deferred')
                    checks.append(ReadinessCheck('readiness.provider_operation', 'provider_operation', status,
                                                 path, subject, operation_conditional))
            if command.source_requirements:
                checks.append(ReadinessCheck('readiness.source_layout_and_semantics', 'semantic_use', 'deferred', path,
                                              'Actual source attribution, layout and period/subject semantics are checked by this method.', conditional))
            if command.id.startswith(('command.calculate.', 'command.calculation.')):
                checks.append(ReadinessCheck('readiness.operand_closure', 'calculation', 'deferred', path,
                                              'Method-specific operands, comparability and coverage are checked on resolved input.', conditional))
            if command.effects:
                checks.append(ReadinessCheck('readiness.effect_preconditions', 'effect', 'deferred', path,
                                              'Conditional destinations are checked immediately before each effect.', conditional))
        if (plan.effect_constraints.allowed_effects is not None
                and declared_effects - plan.effect_constraints.allowed_effects):
            occurrences = normalize_exception(StratboxValueError('admission.effect_constraint'), catalog=catalog,
                location=DiagnosticLocation(action_id=plan.action_id, stage='preflight', intent_id=plan.intent_id))
            diagnostics.extend(occurrences)
            checks.append(ReadinessCheck('admission.effect_constraint', 'intent_constraint', 'blocked',
                diagnostic_id=occurrences[-1].diagnostic_id))
        checks.append(ReadinessCheck('readiness.output_acceptance', 'acceptance', 'deferred',
                                     detail='Actual outcomes, output contracts and selected member obligations are assessed after execution.'))
    except _ReadinessLimit as limit:
        exhausted = limit.dimension
        occurrences = normalize_exception(StratboxValueError('readiness.capacity_exhausted', context={
            'dimension': limit.dimension, 'current': limit.current, 'limit': limit.limit}), catalog=catalog,
            location=DiagnosticLocation(action_id=plan.action_id, stage='preflight', intent_id=plan.intent_id))
        occurrence = occurrences[0]
        list.append(diagnostics, occurrence)
        list.append(checks, ReadinessCheck(occurrence.code, 'assessment_capacity', 'blocked',
            detail='Readiness assessment stopped at its explicit capacity; remaining work is unassessed.',
            diagnostic_id=occurrence.diagnostic_id))
    return PreflightReport(plan.action_id, plan.fingerprint, plan.build_identity, tuple(checks),
        tuple(sorted(providers)), getattr(plan.target, 'id', plan.target)
            if isinstance(plan.target, str) or hasattr(plan.target, 'id') else None,
        tuple(diagnostics), catalog_identity=snapshot.identity, truncated=exhausted is not None,
        assessed_commands=assessed, truncation_reason=exhausted,
        diagnostics_omitted_count=int(exhausted == 'diagnostics'), _catalog_snapshot=snapshot)


def preflight(box, action, *, inputs=None, parameters=None, target=None, outputs=None,
              constraints=None, anchor=None, resolve_methods=True, snapshot=None,
              max_checks=2000, max_diagnostics=256, max_commands=1000, max_bytes=262144, max_text=2048):
    from stratbox.actions.plan import PreparedPlan
    from stratbox.actions.preparation.intent import ActionIntent
    selected = None
    try:
        if isinstance(action, PreparedPlan):
            if any(value is not None for value in (inputs, parameters, target, outputs, constraints, anchor)):
                raise StratboxValueError('sdk.prepared_plan_arguments')
            selected = box._select_snapshot(snapshot) if snapshot is not None else box._plan_snapshot(action)
            if action.catalog_identity != selected.identity:
                raise StratboxValueError('plan.catalog_mismatch')
            plan = action
        else:
            selected = box._intent_snapshot(action) if isinstance(action, ActionIntent) and snapshot is None else box._select_snapshot(snapshot)
            plan = box.prepare(action, inputs=inputs, parameters=parameters, target=target, outputs=outputs,
                               constraints=constraints, anchor=anchor, snapshot=selected)
            selected = box._plan_snapshot(plan)
        return assess_plan(box, plan, resolve_methods=resolve_methods, max_checks=max_checks,
                           max_diagnostics=max_diagnostics, max_commands=max_commands, max_bytes=max_bytes, max_text=max_text)
    except (ValueError, TypeError, KeyError) as error:
        identifier = action if isinstance(action, str) else getattr(action, 'id', getattr(action, 'action_id', None))
        identifier = safe_reference(identifier)
        from stratbox.core.observability.diagnostics import normalize_exception
        selected = selected or getattr(box, '_base_snapshot', None)
        catalog = selected.errors if selected is not None else getattr(box, '_errors', None) or standard_error_catalog()
        occurrences = normalize_exception(error, catalog=catalog,
            location=DiagnosticLocation(action_id=identifier, stage='preparation'))
        return PreflightReport(identifier or '<unknown>', None, None,
            (ReadinessCheck(occurrences[-1].code, 'preparation', 'blocked', detail=type(error).__name__,
                           diagnostic_id=occurrences[-1].diagnostic_id),),
            target_id=safe_reference(target if isinstance(target, str) else getattr(target, 'id', None)), diagnostics=occurrences,
            catalog_identity=selected.identity if selected is not None else None, _catalog_snapshot=selected)
