"""Pure recursive validation and dependency completion for public plans.

References and acceptance guards are scheduling edges, including inside a
template. Branch-local namespaces remain separate. This owner performs no
provider access and never publishes a partially validated graph.
"""
from stratbox.shared.errors import DiagnosticContract, StratboxValueError
from collections.abc import Mapping
from dataclasses import fields
from graphlib import CycleError, TopologicalSorter

from stratbox.actions.model.access import normalize_access_requirements, normalize_evidence_requirements
from stratbox.actions.model.graph import ControlInput, control_path, control_qualifications, control_scalar, repeat_predicate
from stratbox.actions.model.immutable import fingerprint
from stratbox.actions.model.references import CanonicalValueRef
from stratbox.actions.plan.models import (
    PLAN_SCHEMA_EPOCH, ControlSource, OutputGuard, PreparedCondition,
    PreparedPlan, TemplateInput, ValueRef,
)


def _record(value, **changes):
    result = object.__new__(type(value))
    for field in fields(value):
        object.__setattr__(result, field.name, changes.get(field.name, getattr(value, field.name)))
    return result


def references(value, *, controls=False):
    if type(value) in (type(None), str, bool, int, float, bytes):
        return
    if isinstance(value, (ValueRef, TemplateInput)):
        yield value
    elif isinstance(value, Mapping):
        for item in value.values():
            yield from references(item, controls=controls)
    elif isinstance(value, (tuple, list)):
        for item in value:
            yield from references(item, controls=controls)
    elif controls and isinstance(value, ControlSource):
        yield from references(value.reference)
    elif controls and isinstance(value, PreparedCondition):
        yield from references(value.source, controls=True)
    elif isinstance(value, (ControlInput, ControlSource, PreparedCondition)):
        raise StratboxValueError('graph.control_invalid')


def _controls(value):
    return (value,) if isinstance(value, ControlSource) else tuple(item.source for item in value)


def _check_control(source):
    if not isinstance(source, ControlSource):
        raise StratboxValueError('graph.control_invalid')
    control_path(source.projection)
    control_path(source.basis_projection)
    if isinstance(source.reference, (ValueRef, CanonicalValueRef)):
        control_path(source.reference.path)
    if (not isinstance(source.origin, str) or type(source.guards) is not tuple
            or any(type(guard) is not OutputGuard for guard in source.guards)
            or type(source.qualifications) is not tuple
            or source.qualifications != control_qualifications(source.qualifications)
            or source.scope_use is not None and source.scope_use not in source.guards):
        raise StratboxValueError('graph.control_invalid')


def output_names(task):
    if hasattr(task, 'command'):
        return frozenset(task.command.outputs)
    kind = getattr(task, 'kind', None)
    if kind in {'map', 'collect'}:
        return frozenset({'items', 'outcomes'})
    if kind == 'repeat':
        return frozenset({'state'})
    if kind == 'dispatch':
        return frozenset({task.output_port})
    raise StratboxValueError('plan.unknown_task_kind')


def _acyclic(edges, code):
    try:
        tuple(TopologicalSorter(edges).static_order())
    except CycleError:
        raise StratboxValueError(code) from None


def validate_plan(plan, *, external_ports=None, external_scopes=None,
                  template_inputs=(), capacities=None, max_depth=64, _depth=0):
    """Return a checked plan whose dependencies include every used reference.

    External ports are explicit captured parent dependencies, or existing tasks
    supplied by the atomic expansion owner. A public root has no such captures.
    """
    if not isinstance(plan, PreparedPlan):
        raise StratboxValueError('plan.prepared_plan_required')
    if plan.schema_epoch != PLAN_SCHEMA_EPOCH:
        raise StratboxValueError('plan.schema_mismatch')
    if _depth > max_depth:
        raise StratboxValueError('plan.template_depth')
    tasks = {task.task_id: task for task in plan.tasks}
    scopes = {scope.scope_id: scope for scope in plan.scopes}
    if len(tasks) != len(plan.tasks):
        raise StratboxValueError('plan.duplicate_task')
    if len(scopes) != len(plan.scopes):
        raise StratboxValueError('plan.duplicate_scope')
    if any(not isinstance(name, str) or not name for name in (*tasks, *scopes)):
        raise StratboxValueError('plan.invalid_identity')
    outer_ports = dict(external_ports or {})
    ports = {**outer_ports, **{name: output_names(task) for name, task in tasks.items()}}
    all_scopes = {**dict(external_scopes or {}), **scopes}
    allowed_inputs = frozenset(template_inputs)

    def dependencies(value, *, controls=False):
        result = set()
        for reference in references(value, controls=controls):
            if isinstance(reference, TemplateInput):
                if reference.name not in allowed_inputs:
                    raise StratboxValueError('plan.unknown_template_input', context={"subject": reference.name})
            else:
                if reference.task_id not in ports:
                    raise StratboxValueError('plan.unknown_dependency', context={"subject": reference.task_id})
                if reference.port not in ports[reference.task_id]:
                    raise StratboxValueError('plan.unknown_output', context={"subject": reference.port})
                result.add(reference.task_id)
        return result

    def obligation(scope, name):
        if name in ports:
            return name
        qualified = scope.scope_id + '/' + name
        if qualified in ports:
            return qualified
        reference = scope.outputs.get(name)
        if isinstance(reference, ValueRef):
            return reference.task_id
        raise StratboxValueError('plan.unknown_obligation', context={"subject": name})

    guard_dependencies = {}
    active_guards = set()

    def guarded(guard):
        if guard in active_guards:
            raise StratboxValueError('plan.scope_cycle')
        if guard in guard_dependencies:
            return guard_dependencies[guard]
        if guard.scope_id not in all_scopes:
            raise StratboxValueError('plan.unknown_guard_scope')
        scope = all_scopes[guard.scope_id]
        if guard.port not in scope.outputs:
            raise StratboxValueError('plan.unknown_guard_output')
        names = {guard.port}
        coherent = set(scope.acceptance.coherent_outputs)
        if names & coherent:
            names.update(coherent)
        for predicate in scope.acceptance.predicates:
            first = predicate.path.split('.', 1)[0] if predicate.path else None
            if first not in scope.outputs:
                names.update(scope.outputs)
        active_guards.add(guard)
        result = set().union(*(dependencies(scope.outputs[name]) for name in names))
        for item in scope.fulfillment:
            if guard.port in scope.fulfillment_ports(item.rule):
                result.update(dependencies(scope.outputs[item.rule.witness_port]))
                result.update(dependencies(item.expectation))
        for name in names:
            for prerequisite in scope.fulfillment_guards.get(name, ()):
                result.update(guarded(prerequisite))
        result.update(dependencies(scope.condition, controls=True))
        for source in _controls(scope.condition):
            for prerequisite in source.guards:
                result.update(guarded(prerequisite))
        result.update(obligation(scope, name) for name in (*scope.required_checks,
            *scope.acceptance.required_checks, *scope.acceptance.required_effects))
        active_guards.remove(guard)
        guard_dependencies[guard] = result
        return result

    def member_obligations(scope_id, visited=None):
        visited = set() if visited is None else visited
        if scope_id in visited:
            return set()
        visited.add(scope_id)
        scope = all_scopes[scope_id]
        result = set(scope.required_tasks)
        result.update(obligation(scope, name) for name in (*scope.required_checks,
            *scope.required_effects, *scope.acceptance.required_checks, *scope.acceptance.required_effects))
        for child in scope.required_scopes:
            result.update(member_obligations(child, visited))
        return result

    sites = {}

    def conditions(sequence):
        if not isinstance(sequence, tuple) or any(not isinstance(item, PreparedCondition) for item in sequence):
            raise StratboxValueError('graph.control_invalid')
        seen = set()
        for item in sequence:
            if (not isinstance(item.site_id, str) or not item.site_id or item.site_id in seen
                    or not control_scalar(item.expected)):
                raise StratboxValueError('graph.control_invalid')
            seen.add(item.site_id)
            prior = sites.setdefault(item.site_id, item)
            if prior is not item and fingerprint(prior) != fingerprint(item):
                raise StratboxValueError('graph.control_invalid')
            _check_control(item.source)

    scope_edges = {}
    for scope in scopes.values():
        if scope.transition is not None:
            from stratbox.actions.plan.models import PreparedTransition
            claim = scope.transition
            if (not isinstance(claim, PreparedTransition) or scope.kind != 'operation'
                    or {port.port for port in claim.outputs} != set(scope.outputs)
                    or set(claim.requested) - scope.outputs.keys()
                    or len(set(claim.requested)) != len(claim.requested)):
                raise StratboxValueError('plan.catalog_mismatch')
        if not isinstance(scope.diagnostic_contract, DiagnosticContract):
            raise StratboxValueError('diagnostic.invalid_contract', context={'contract_role': 'scope'})
        if set(scope.data_stages) - scope.outputs.keys():
            raise StratboxValueError('definition.unknown_stage_output')
        if set(scope.outputs) != set(scope.output_contracts):
            raise StratboxValueError('plan.scope_output_contracts')
        dependencies(scope.outputs)
        for item in scope.fulfillment:
            dependencies(item.expectation)
        conditions(scope.condition)
        dependencies(scope.condition, controls=True)
        scope_guards = tuple(guard for source in _controls(scope.condition) for guard in source.guards)
        for guard in (*scope_guards, *(guard for guards in scope.fulfillment_guards.values() for guard in guards)):
            if guard.scope_id == scope.scope_id:
                raise StratboxValueError('plan.scope_cycle')
            guarded(guard)
        if scope.parent_id is not None and scope.parent_id not in all_scopes and scope.parent_id not in ports:
            raise StratboxValueError('plan.unknown_parent_scope')
        if set(scope.required_tasks) - ports.keys():
            raise StratboxValueError('plan.unknown_required_task')
        if set(scope.required_scopes) - all_scopes.keys():
            raise StratboxValueError('plan.unknown_required_scope')
        for name in (*scope.required_checks, *scope.required_effects,
                     *scope.acceptance.required_checks, *scope.acceptance.required_effects):
            obligation(scope, name)
        fulfillment_dependencies = {guard.scope_id for guards in scope.fulfillment_guards.values()
                                    for guard in guards}
        scope_edges[scope.scope_id] = (set(scope.required_scopes) | fulfillment_dependencies
            | {guard.scope_id for guard in scope_guards}) & scopes.keys()
    _acyclic(scope_edges, 'plan.scope_cycle')
    _acyclic({name: {scope.parent_id} & scopes.keys() for name, scope in scopes.items()}, 'plan.scope_parent_cycle')
    dependencies(plan.outputs)

    checked, edges = [], {}
    for task in plan.tasks:
        # A task may name a cancellation namespace without declaring an
        # acceptance scope. Guards always require an explicit PreparedScope.
        if not isinstance(task.scope_id, str):
            raise StratboxValueError('plan.invalid_task_scope')
        deps = set(task.deps)
        if deps - ports.keys():
            raise StratboxValueError('plan.unknown_dependency')
        conditions(task.condition)
        controls = [*task.condition]
        if task.kind == 'map':
            _check_control(task.items)
            controls.append(task.items)
            if not isinstance(task.template, PreparedPlan):
                raise StratboxValueError('plan.prepared_plan_required')
            if task.item_output not in task.template.outputs:
                raise StratboxValueError('plan.unknown_output', context={'subject': task.item_output})
            if (task.items.origin in {'', 'literal'} and not task.items.projection and not task.items.basis_projection
                    and isinstance(task.items.reference, (tuple, list)) and len(task.items.reference) > task.max_items):
                raise StratboxValueError('plan.invalid_map_limits')
        elif task.kind == 'repeat':
            _check_control(task.initial)
            controls.append(task.initial)
            if not isinstance(task.template, PreparedPlan):
                raise StratboxValueError('plan.prepared_plan_required')
            repeat_predicate(task.stop)
            control_qualifications(task.state_qualifications)
            if task.state_output not in task.template.outputs:
                raise StratboxValueError('plan.unknown_output', context={'subject': task.state_output})
        elif task.kind == 'dispatch':
            _check_control(task.selector)
            controls.append(task.selector)
            if task.selector_kind == 'material_format':
                _check_control(task.forwarded)
                controls.append(task.forwarded)
            elif task.forwarded is not None or task.alternatives.keys() - {'file', 'http'}:
                raise StratboxValueError('graph.control_invalid')
            if (task.selector_kind not in {'material_format', 'acquisition_kind'} or not task.alternatives
                    or any(not isinstance(key, str) or not key or not isinstance(branch, PreparedPlan)
                           or task.output_port not in branch.outputs
                           for key, branch in task.alternatives.items())):
                raise StratboxValueError('graph.control_invalid')
        deps.update(dependencies(controls, controls=True))
        for item in controls:
            source = item.source if isinstance(item, PreparedCondition) else item
            for guard in source.guards:
                deps.update(guarded(guard))
        if task.kind == 'collect':
            deps.update(dependencies(task.items))
        if hasattr(task, 'command'):
            deps.update(dependencies(task.inputs))
            from stratbox.actions.model.binding import LogicalOutputPolicy
            requirements = getattr(task.command, 'access_requirements', None)
            if type(requirements) is not tuple or requirements != normalize_access_requirements(
                    requirements, task.command.required_providers | task.command.optional_providers,
                    task.command.inputs, task.command.parameter_contracts):
                raise StratboxValueError('definition.invalid_access_requirements',
                    context={'subject': 'access_requirements'})
            evidence = task.command.evidence_requirements
            if type(evidence) is not tuple or evidence != normalize_evidence_requirements(evidence, task.command.inputs):
                raise StratboxValueError('definition.invalid_access_requirements',
                    context={'subject': 'evidence_requirements'})
            if not isinstance(task.command.logical_output, LogicalOutputPolicy) or type(task.command.qualified_method) is not bool:
                raise StratboxValueError('binding.policy_required')
            task.command.logical_output.validate_ports(task.command.inputs, task.command.outputs)
            if not isinstance(task.command.diagnostic_contract, DiagnosticContract):
                raise StratboxValueError('diagnostic.invalid_contract', context={'contract_role': 'command'})
            deps.update(dependencies(task.command.parameters))
            claims = {**dict(task.command.resources), 'worker': 1}
            if any(type(amount) is not int or amount < 0 for amount in claims.values()):
                raise StratboxValueError('resource.invalid_claim')
            if capacities is not None:
                for resource, amount in claims.items():
                    if amount > capacities.get(resource, 1):
                        raise StratboxValueError('resource.impossible_claim', context={"subject": resource})
            if set(task.inputs) - task.command.inputs.keys():
                raise StratboxValueError('plan.unknown_input')
        for guard in task.guards:
            deps.update(guarded(guard))
        for guard in task.input_guards:
            deps.update(dependencies(guard.value))
        for guards in getattr(task, 'item_guards', {}).values():
            for guard in guards:
                deps.update(guarded(guard))
                deps.update(member_obligations(guard.scope_id))
        changes = {}
        nested = []
        if getattr(task, 'template', None) is not None:
            input_name = task.item_input if task.kind == 'map' else task.state_input
            nested.append(('template', task.template, input_name))
        nested.extend((key, branch, task.input_name) for key, branch in getattr(task, 'alternatives', {}).items())
        branches = {}
        for name, template, input_name in nested:
            # Captures become explicit dependencies of the enclosing control
            # task; nested execution cannot discover an unrepresented ancestor.
            validated = validate_plan(template, external_ports=ports, external_scopes=all_scopes,
                template_inputs=(*allowed_inputs, input_name), capacities=capacities,
                max_depth=max_depth, _depth=_depth + 1)
            local = {child.task_id for child in validated.tasks}
            for child in validated.tasks:
                deps.update(set(child.deps) - local)
            captured = [validated.outputs]
            local_scopes = {scope.scope_id for scope in validated.scopes}
            for child_scope in validated.scopes:
                captured.extend((child_scope.outputs, child_scope.condition,
                                 *(item.expectation for item in child_scope.fulfillment)))
                for source in _controls(child_scope.condition):
                    for guard in source.guards:
                        if guard.scope_id not in local_scopes:
                            deps.update(guarded(guard))
                for obligation_name in (*child_scope.required_tasks, *child_scope.required_checks,
                        *child_scope.required_effects, *child_scope.acceptance.required_checks,
                        *child_scope.acceptance.required_effects):
                    if obligation_name not in local and obligation_name in ports:
                        deps.add(obligation_name)
            deps.update(reference.task_id for reference in references(captured, controls=True)
                        if isinstance(reference, ValueRef) and reference.task_id not in local)
            if name == 'template':
                changes['template'] = validated
            else:
                branches[name] = validated
        if branches:
            from types import MappingProxyType
            changes['alternatives'] = MappingProxyType(branches)
        edges[task.task_id] = deps & tasks.keys()
        checked.append(_record(task, deps=tuple(sorted(deps)), **changes))
    _acyclic(edges, 'plan.cycle')
    return _record(plan, tasks=tuple(checked))
