"""Verify prepared bindings against their selected immutable catalog snapshot.

A seal establishes content integrity. This additional boundary re-resolves
declarative ownership before execution accepts methods, settings or error refs.
It does not import a handler or treat a hash as an execution permission.
"""
from dataclasses import replace
from collections.abc import Mapping

from stratbox.shared.errors import StratboxValueError
from stratbox.actions.model import CommandDefinition, OperationDefinition, GraphBody, Call, MapCall, OutputRef, InputRef, ParameterRef, TargetRef, RepeatUntil, DispatchCall, CollectCall
from stratbox.actions.model.immutable import fingerprint
from stratbox.actions.model.graph import control_parts
from stratbox.actions.preparation.binding import bind_command, preserve_port_contract
from stratbox.actions.catalog.resolution import target_record, resolve_specialization
from stratbox.actions.catalog.diagnostics import control_diagnostics, diagnostic_contract
from stratbox.actions.catalog.closure import graph_calls, graph_bounds
from stratbox.actions.plan.contracts import scope_contract
from stratbox.actions.model.references import CanonicalValueRef
from stratbox.actions.plan.models import ControlSource, OutputGuard, ValueRef, TemplateInput
from stratbox.actions.preparation.recipes import verify_control_requirements


_UNKNOWN = object()


def _expression(value, scope, scopes, tasks, inputs=None, parameters=None):
    """Resolve declarative constants and retained edges without running code."""
    if isinstance(value, (InputRef, ParameterRef)):
        context = inputs if isinstance(value, InputRef) else parameters
        selected = (context or {}).get(value.name, _UNKNOWN)
        if value.path and selected is not _UNKNOWN:
            if isinstance(selected, ValueRef):
                return replace(selected, path='.'.join(filter(None, (selected.path, value.path))))
            from stratbox.actions.model.contracts import field
            return field(selected, value.path)
        return selected
    if isinstance(value, TargetRef):
        return scope.target
    if isinstance(value, OutputRef):
        name = scope.scope_id + '/' + value.step
        child = scopes.get(name)
        selected = child.outputs.get(value.port, _UNKNOWN) if child else (
            ValueRef(name, value.port) if name in tasks else _UNKNOWN)
        if value.path:
            if not isinstance(selected, ValueRef):
                return _UNKNOWN
            return replace(selected, path='.'.join(filter(None, (selected.path, value.path))))
        return selected
    if isinstance(value, Mapping):
        return {key: _expression(item, scope, scopes, tasks, inputs, parameters) for key, item in value.items()}
    if isinstance(value, tuple):
        return tuple(_expression(item, scope, scopes, tasks, inputs, parameters) for item in value)
    return value


def _matches(expected, actual):
    if expected is _UNKNOWN:
        return True
    if isinstance(expected, Mapping):
        return isinstance(actual, Mapping) and all(key in actual and _matches(value, actual[key])
            for key, value in expected.items() if value is not _UNKNOWN)
    if isinstance(expected, tuple):
        return isinstance(actual, tuple) and len(expected) == len(actual) and all(
            _matches(left, right) for left, right in zip(expected, actual))
    return fingerprint(expected) == fingerprint(actual)


def _authored_guards(operand, scope, scopes, tasks, snapshot):
    """Resolve the guards a static authored binding necessarily carries."""
    if isinstance(operand, OutputRef):
        name = scope.scope_id + '/' + operand.step
        child = scopes.get(name)
        if child is None:
            return set(), None, name in tasks
        use = OutputGuard(child.scope_id, operand.port)
        if child.kind == 'command':
            return ({use}, use, True) if child.fulfillment else (set(), None, True)
        definition = snapshot.actions.get(child.action_id)
        if definition.recipe is not None or operand.port not in definition.body.outputs:
            return {use}, use, False
        guards, _, known = _authored_guards(definition.body.outputs[operand.port], child, scopes, tasks, snapshot)
        return {*guards, use}, use, known
    if isinstance(operand, (InputRef, ParameterRef)):
        parent = scopes.get(scope.parent_id)
        if parent is None:
            return set(), None, scope.scope_id == 'root'
        if parent.action_id == 'operation.internal.iteration':
            return set(), None, False
        definition = snapshot.actions.get(parent.action_id)
        if definition.recipe is not None:
            return set(), None, False
        name = scope.scope_id.removeprefix(parent.scope_id + '/')
        call = next((step for step in definition.body.steps if isinstance(step, Call) and step.step_id == name), None)
        if call is None:
            return set(), None, False
        if isinstance(operand, ParameterRef):
            binding = call.parameters.get(operand.name, operand)
        else:
            binding = call.inputs.get(operand.name)
        return _authored_guards(binding, parent, scopes, tasks, snapshot)
    if isinstance(operand, Mapping):
        operands = operand.values()
    elif isinstance(operand, tuple):
        operands = operand
    else:
        return set(), None, True
    guards, known = set(), True
    for item in operands:
        if type(item) in (str, bool, int, float, bytes, type(None)):
            continue
        required, _, complete = _authored_guards(item, scope, scopes, tasks, snapshot)
        guards.update(required)
        known = known and complete
    return guards, None, known


def _control_matches(authored, actual, scope, scopes, tasks, snapshot, *, path=''):
    if not isinstance(actual, ControlSource):
        return False
    operand, basis_path, projection, qualifications, origin = control_parts(authored, path)
    if actual.origin != origin or actual.projection != projection or actual.qualifications != qualifications:
        return False
    reference = _expression(operand, scope, scopes, tasks)
    exact_reference = isinstance(reference, (ValueRef, CanonicalValueRef))
    if basis_path and exact_reference:
        reference = replace(reference, path='.'.join(filter(None, (reference.path, basis_path))))
        basis_path = ''
    elif basis_path and reference is _UNKNOWN and isinstance(actual.reference, (ValueRef, CanonicalValueRef)):
        if actual.reference.path != basis_path and not actual.reference.path.endswith('.' + basis_path):
            return False
        basis_path = ''
    if actual.basis_projection != basis_path or not _matches(reference, actual.reference):
        return False
    guards, primary, complete = _authored_guards(operand, scope, scopes, tasks, snapshot)
    if (complete or primary is not None) and actual.scope_use != primary:
        return False
    actual_guards = set(actual.guards)
    return actual_guards == guards if complete else guards <= actual_guards


def _own_condition(conditions, inherited, site):
    if len(conditions) not in {len(inherited), len(inherited) + 1}:
        raise StratboxValueError('plan.catalog_mismatch')
    if any(left.site_id != right.site_id or fingerprint(left) != fingerprint(right)
           for left, right in zip(conditions, inherited)):
        raise StratboxValueError('plan.catalog_mismatch')
    own = conditions[-1] if len(conditions) > len(inherited) else None
    if own is not None and own.site_id != site:
        raise StratboxValueError('plan.catalog_mismatch')
    return own


def _condition_authorized(authored, actual, scope, scopes, tasks, snapshot):
    if authored is None or actual is None:
        return authored is actual
    return (_control_matches(authored.value, actual.source, scope, scopes, tasks, snapshot, path=authored.path)
            and _matches(authored.equals, actual.expected))


def _check_condition(authored, actual, scope, scopes, tasks, snapshot):
    if not _condition_authorized(authored, actual, scope, scopes, tasks, snapshot):
        raise StratboxValueError('plan.catalog_mismatch')


def _obligated_step(definition, source):
    return source is not None and source.step_id in (
        *definition.body.required_checks, *definition.body.required_effects, *definition.body.required_completions,
        *definition.acceptance.required_checks, *definition.acceptance.required_effects)


def _template_arguments(template, inputs, parameters, target, snapshot, *, root=None):
    root = root or next(scope for scope in template.scopes if scope.parent_id is None)
    if not _matches(target, root.target):
        raise StratboxValueError('plan.catalog_mismatch')
    if root.kind == 'command':
        command = next(task for task in template.tasks if task.task_id == root.scope_id)
        admitted = {key: value for key, value in parameters.items() if key in command.command.parameter_contracts}
        if not _matches(inputs, command.inputs) or not _matches(admitted, command.command.parameters):
            raise StratboxValueError('plan.catalog_mismatch')
    else:
        definition = snapshot.actions.get(root.action_id)
        if definition.recipe is not None:
            return
        scopes = {scope.scope_id: scope for scope in template.scopes}
        tasks = {task.task_id: task for task in template.tasks}
        resolve = lambda value: _expression(value, root, scopes, tasks, inputs, parameters)
        for source in definition.body.steps:
            child = scopes.get(root.scope_id + '/' + source.step_id)
            if isinstance(source, Call) and child is not None:
                _template_arguments(template, resolve(source.inputs),
                    {**parameters, **resolve(source.parameters)}, resolve(source.target), snapshot, root=child)


def _control_bindings(scope, definition, tasks, scopes, snapshot):
    """Sealing never authorizes widening a declared structural control."""
    body = definition.body
    authored = {step.step_id: step for step in body.steps}
    bounds = {**graph_bounds(body), **definition.recipe_bounds}
    allowed = graph_calls(body) | definition.possible_calls
    for task in tasks.values():
        if task.scope_id != scope.scope_id or hasattr(task, 'command'):
            continue
        name = task.task_id.removeprefix(scope.scope_id + '/')
        source = authored.get(name)
        kinds = {'map': MapCall, 'repeat': RepeatUntil, 'dispatch': DispatchCall, 'collect': CollectCall}
        if definition.recipe is None and not isinstance(source, kinds[task.kind]):
            raise StratboxValueError('plan.catalog_mismatch')
        # Recipes may replace their graph within an explicit finite envelope.
        # Static graphs retain each individual step's tighter declaration.
        exact = source if definition.recipe is None else None
        resolve = lambda value: _expression(value, scope, scopes, tasks)
        own_condition = _own_condition(task.condition, scope.condition, task.task_id)
        if exact is not None or _obligated_step(definition, source):
            _check_condition(source.condition, own_condition, scope, scopes, tasks, snapshot)
        if definition.recipe is not None:
            controls = {'condition': own_condition.source.qualifications} if own_condition is not None else {}
            roles = {'map': ('items',), 'repeat': ('initial',), 'collect': (),
                     'dispatch': ('selector', 'forwarded') if getattr(task, 'selector_kind', None) == 'material_format'
                     else ('selector',)}
            controls.update((role, getattr(task, role).qualifications) for role in roles[task.kind])
            if task.kind == 'repeat':
                controls['state'] = task.state_qualifications
            verify_control_requirements(definition.recipe_control_requirements, name, controls,
                                        code='plan.catalog_mismatch')
        if exact is not None and task.required != (scope.required and exact.required):
            raise StratboxValueError('plan.catalog_mismatch')
        if task.kind == 'map':
            ceiling = exact.max_items if exact else bounds.get('map_items', -1)
            window = exact.window if exact else bounds.get('map_window', 0)
            if task.max_items > ceiling or task.window > window or task.template.action_id not in allowed:
                raise StratboxValueError('plan.catalog_mismatch')
            child = snapshot.actions.get(task.template.action_id)
            if task.item_input not in {*child.inputs, *child.entrances} or task.item_output not in task.template.outputs:
                raise StratboxValueError('plan.catalog_mismatch')
            if exact is not None:
                if (task.template.action_id != exact.action_id or task.item_input != exact.item_input
                        or task.item_output != exact.output_port
                        or 'completion' not in definition.parameters and task.completion != exact.completion
                        or not _control_matches(exact.items, task.items, scope, scopes, tasks, snapshot)):
                    raise StratboxValueError('plan.catalog_mismatch')
                _template_arguments(task.template,
                    {**resolve(exact.inputs), task.item_input: TemplateInput(task.item_input)},
                    resolve(exact.parameters), resolve(exact.target), snapshot)
        elif task.kind == 'repeat':
            if task.max_passes > (exact.max_passes if exact else bounds.get('repeat_passes', 0)):
                raise StratboxValueError('plan.catalog_mismatch')
            if exact is not None and (task.state_input != exact.state_input or task.state_output != exact.state_output
                    or not _matches(exact.stop, task.stop) or task.state_qualifications != exact.state_qualifications
                    or not _control_matches(exact.initial, task.initial, scope, scopes, tasks, snapshot)):
                raise StratboxValueError('plan.catalog_mismatch')
        elif task.kind == 'dispatch':
            if len(task.alternatives) > (len(exact.alternatives) if exact else bounds.get('dispatch_alternatives', 0)):
                raise StratboxValueError('plan.catalog_mismatch')
            if exact is not None:
                forwarded_matches = (_control_matches(exact.forwarded, task.forwarded, scope, scopes, tasks, snapshot)
                    if exact.selector_kind == 'material_format' else _matches(resolve(exact.forwarded), task.forwarded))
                if (task.input_name != exact.input_name or task.output_port != exact.output_port
                        or task.selector_kind != exact.selector_kind
                        or not _control_matches(exact.selector, task.selector, scope, scopes, tasks, snapshot)
                        or not forwarded_matches):
                    raise StratboxValueError('plan.catalog_mismatch')
            for key, template in task.alternatives.items():
                if template.action_id not in allowed or task.output_port not in template.outputs:
                    raise StratboxValueError('plan.catalog_mismatch')
                if exact is not None:
                    if exact.alternatives.get(key) != template.action_id:
                        raise StratboxValueError('plan.catalog_mismatch')
                    inputs = {**resolve(exact.inputs), task.input_name: TemplateInput(task.input_name)}
                    for omitted in exact.omitted_inputs.get(key, ()):
                        inputs.pop(omitted, None)
                    _template_arguments(template, inputs,
                        {**resolve(exact.parameters), **resolve(exact.alternative_parameters.get(key, {}))},
                        resolve(exact.target), snapshot)
        elif exact is not None and (task.min_items != exact.min_items or task.optional_items != exact.optional_items
                or task.completion != exact.completion or not _matches(resolve(exact.items), task.items)):
            raise StratboxValueError('plan.catalog_mismatch')


def _required_members(scope, definition, tasks, scopes, snapshot):
    """A re-sealed plan cannot erase retained membership or authored duties."""
    children = [child for child in scopes.values() if child.parent_id == scope.scope_id]
    if scope.parent_id is None and not scope.required:
        raise StratboxValueError('plan.catalog_mismatch')
    if scope.required:
        for child in children:
            if child.required:
                members = scope.required_tasks if child.kind == 'command' and not child.fulfillment else scope.required_scopes
                if child.scope_id not in members:
                    raise StratboxValueError('plan.catalog_mismatch')
        if any(task.required and task.task_id not in scope.required_tasks for task in tasks.values()
               if task.scope_id == scope.scope_id and not hasattr(task, 'command')):
            raise StratboxValueError('plan.catalog_mismatch')
    body = getattr(definition, 'body', None)
    if body is None:
        return
    authored = {step.step_id: step for step in body.steps}
    allowed_calls = graph_calls(body) | definition.possible_calls
    for child in children:
        if child.action_id not in allowed_calls:
            raise StratboxValueError('plan.catalog_mismatch')
        if definition.recipe is None and definition.id != 'operation.internal.iteration':
            name = child.scope_id.removeprefix(scope.scope_id + '/')
            source = authored.get(name)
            if not isinstance(source, Call) or source.action_id != child.action_id:
                raise StratboxValueError('plan.catalog_mismatch')
            if source.required:
                members = scope.required_tasks if child.kind == 'command' and not child.fulfillment else scope.required_scopes
                if child.scope_id not in members:
                    raise StratboxValueError('plan.catalog_mismatch')
    for field in ('required_checks', 'required_effects', 'required_completions'):
        for name in getattr(body, field):
            step = authored[name]
            if isinstance(step, Call):
                candidates = [child for child in children if child.action_id == step.action_id]
                exact = [child for child in candidates if child.scope_id == scope.scope_id + '/' + name]
                candidates = exact or (candidates if definition.recipe is not None else [])
                candidates = [child for child in candidates if _condition_authorized(step.condition,
                    _own_condition(child.condition, scope.condition, child.scope_id), scope, scopes, tasks, snapshot)]
                if field == 'required_completions':
                    allowed = {*scope.required_tasks, *scope.required_scopes}
                    if any(child.scope_id in allowed for child in candidates):
                        continue
                else:
                    allowed = set(getattr(scope, field))
                    if any(child.scope_id in allowed or child.scope_id in scope.required_scopes
                           for child in candidates):
                        continue
                # A qualified retained output can be the original declared
                # entrance of a recipe that resumes beyond this obligation.
                proven = False
                for entrance in definition.entrances.values():
                    if not isinstance(entrance, OutputRef) or entrance.step != name or entrance.path:
                        continue
                    output_names = [key for key, ref in body.outputs.items() if ref == entrance]
                    expected = snapshot.actions.get(step.action_id).outputs[entrance.port]
                    for key in output_names:
                        value = scope.outputs.get(key)
                        if value is not None and not isinstance(value, (ValueRef, TemplateInput)):
                            from stratbox.actions.model.contracts import canonical_input_refs
                            if not canonical_input_refs(value, expected):
                                expected.validate(value)
                            proven = True
                if proven:
                    continue
            elif isinstance(step, MapCall):
                if any(task.task_id in scope.required_tasks and task.scope_id == scope.scope_id
                        and task.kind == 'map' and task.template.action_id == step.action_id
                        and _condition_authorized(step.condition, _own_condition(task.condition, scope.condition,
                            task.task_id), scope, scopes, tasks, snapshot) for task in tasks.values()):
                    continue
            elif scope.scope_id + '/' + name in scope.required_tasks:
                continue
            raise StratboxValueError('plan.catalog_mismatch')


def validate_catalog_binding(plan, snapshot, *, _iteration=None):
    if (plan.catalog_identity != snapshot.identity
            or plan.action_id == 'operation.internal.iteration' and _iteration is None):
        raise StratboxValueError('plan.catalog_mismatch')
    tasks = {task.task_id: task for task in plan.tasks}
    scopes = {scope.scope_id: scope for scope in plan.scopes}
    for task in plan.tasks:
        owner = scopes.get(task.scope_id)
        if owner is None or hasattr(task, 'command') and owner.scope_id != task.task_id:
            raise StratboxValueError('plan.catalog_mismatch')
        if hasattr(task, 'command'):
            actual = task.command
            from stratbox.shared.data.product_lifecycle import ProductRequirements
            from stratbox.actions.catalog.product_contracts import resolve_product_requirements
            for value in task.inputs.values():
                if isinstance(value, ProductRequirements):
                    resolve_product_requirements(snapshot, value)
            definition = snapshot.actions.get(actual.id)
            if not isinstance(definition, CommandDefinition):
                raise StratboxValueError('plan.catalog_mismatch')
            record = target_record(snapshot.domains, actual.target)
            from stratbox.actions.catalog.publication_policy import require_action
            parent_scope = scopes.get(owner.parent_id)
            require_action(record, actual.id, parent=parent_scope.action_id if parent_scope else None,
                           inputs=task.inputs, parameters=actual.parameters)
            specification, _ = resolve_specialization(definition, record)
            direct = (*definition.direct_errors, *(specification.direct_errors if specification else ()))
            expected = bind_command(definition, record, actual.target, actual.parameters, task.inputs, rule_definitions=snapshot.rules)
            expected = replace(expected, diagnostic_contract=diagnostic_contract(expected,
                snapshot.errors, direct_errors=direct))
            if task.condition:
                expected = replace(expected, diagnostic_contract=control_diagnostics(expected.diagnostic_contract, snapshot.errors))
            if fingerprint(expected) != fingerprint(actual):
                raise StratboxValueError('plan.catalog_mismatch')
        for template in ((task.template,) if hasattr(task, 'template') else ()):
            iteration = None
            if task.kind == 'repeat':
                parent = scopes[task.scope_id]
                parent_definition = _iteration if parent.action_id == 'operation.internal.iteration' else snapshot.actions.get(parent.action_id)
                name = task.task_id.removeprefix(task.scope_id + '/')
                source = next((step for step in parent_definition.body.steps if step.step_id == name
                    and isinstance(step, RepeatUntil)), None)
                dynamic = parent_definition.recipe is not None
                prefix = name + '/'
                iteration = OperationDefinition('operation.internal.iteration',
                    outputs=next(scope.output_contracts for scope in template.scopes if scope.parent_id is None),
                    body=source.body if source else GraphBody(()),
                    possible_calls=graph_calls(parent_definition.body) | parent_definition.possible_calls if dynamic else frozenset(),
                    recipe=parent_definition.recipe,
                    recipe_bounds={**graph_bounds(parent_definition.body), **parent_definition.recipe_bounds} if dynamic else {},
                    recipe_control_requirements={site.removeprefix(prefix): rule
                        for site, rule in parent_definition.recipe_control_requirements.items() if site.startswith(prefix)})
            validate_catalog_binding(template, snapshot, _iteration=iteration)
        for template in getattr(task, 'alternatives', {}).values():
            validate_catalog_binding(template, snapshot)
    for scope in plan.scopes:
        if scope.parent_id is None and not scope.required:
            raise StratboxValueError('plan.catalog_mismatch')
        if scope.action_id == 'operation.internal.iteration':
            if plan.action_id != scope.action_id or scope.parent_id is not None or _iteration is None:
                raise StratboxValueError('plan.catalog_mismatch')
            definition = _iteration
        else:
            definition = snapshot.actions.get(scope.action_id)
        from stratbox.actions.preparation.transitions import verify_claim
        from stratbox.actions.model.transitions import case_acceptance
        case = verify_claim(scope, definition, snapshot, tasks, scopes)
        parent = scopes.get(scope.parent_id)
        if parent is None:
            _own_condition(scope.condition, (), scope.scope_id)
            if scope.condition:
                raise StratboxValueError('plan.catalog_mismatch')
        else:
            owner = _iteration if parent.action_id == 'operation.internal.iteration' else snapshot.actions.get(parent.action_id)
            name = scope.scope_id.removeprefix(parent.scope_id + '/')
            source = next((step for step in owner.body.steps if step.step_id == name), None)
            own_condition = _own_condition(scope.condition, parent.condition, scope.scope_id)
            if owner.recipe is None or _obligated_step(owner, source):
                _check_condition(source.condition if source is not None else None, own_condition, parent, scopes, tasks, snapshot)
            if owner.recipe is not None:
                requirements = {'condition': own_condition.source.qualifications} if own_condition is not None else {}
                verify_control_requirements(owner.recipe_control_requirements, name, requirements,
                                            code='plan.catalog_mismatch')
        if (scope.kind != definition.kind or scope.acceptance != case_acceptance(definition, case)
                or tuple(item.rule for item in scope.fulfillment) != definition.fulfillment):
            raise StratboxValueError('plan.catalog_mismatch')
        if scope.action_stage != definition.action_stage or scope.data_stages != {
                name: stage for name, stage in definition.data_stages.items() if name in scope.outputs}:
            raise StratboxValueError('plan.catalog_mismatch')
        if scope.kind == 'command':
            command = tasks.get(scope.scope_id)
            if command is None or not hasattr(command, 'command') or command.command.id != scope.action_id:
                raise StratboxValueError('plan.catalog_mismatch')
            expected_contract = command.command.diagnostic_contract
            expected_ports = command.command.outputs
            for item in scope.fulfillment:
                name = item.rule.witness_port
                if scope.outputs[name] != ValueRef(command.task_id, name) or (
                        isinstance(item.rule.expectation, str)
                        and not _matches(command.inputs.get(item.rule.expectation), item.expectation)):
                    raise StratboxValueError('plan.catalog_mismatch')
            if scope.target != command.command.target:
                raise StratboxValueError('plan.catalog_mismatch')
            if (scope.required_tasks != (command.task_id,) or scope.required_scopes
                    or fingerprint(scope.condition) != fingerprint(command.condition)):
                raise StratboxValueError('plan.catalog_mismatch')
        else:
            expected_ports = definition.outputs
            _control_bindings(scope, definition, tasks, scopes, snapshot)
            descendants = {scope.scope_id}
            while True:
                added = {child.scope_id for child in scopes.values() if child.parent_id in descendants}
                if added <= descendants:
                    break
                descendants.update(added)
            children = [child for child in plan.scopes if child.scope_id in descendants and child is not scope]
            owned = [task for task in plan.tasks if task.scope_id in descendants]
            expected_contract = scope_contract(definition, scope.scope_id, owned,
                children, scope.output_contracts, snapshot.errors, condition=scope.condition)
            _required_members(scope, definition, tasks, scopes, snapshot)
            def restricted(guard):
                child = scopes.get(guard.scope_id)
                return (child is not None and child.scope_id.startswith(scope.scope_id + '/')
                    and any(guard.port in child.fulfillment_ports(item.rule) for item in child.fulfillment))

            for name in scope.outputs:
                actual_guards = set(scope.fulfillment_guards.get(name, ()))
                if not all(map(restricted, actual_guards)):
                    raise StratboxValueError('plan.catalog_mismatch')
                if definition.recipe is None and name in definition.body.outputs:
                    required_guards, _, known = _authored_guards(
                        definition.body.outputs[name], scope, scopes, tasks, snapshot)
                    expected_guards = {guard for guard in required_guards if restricted(guard)}
                    if not expected_guards <= actual_guards or known and expected_guards != actual_guards:
                        raise StratboxValueError('plan.catalog_mismatch')
            if definition.recipe is None:
                for item in scope.fulfillment:
                    name = item.rule.witness_port
                    authored = _expression(definition.body.outputs[name], scope, scopes, tasks)
                    if authored is _UNKNOWN or not _matches(authored, scope.outputs[name]):
                        raise StratboxValueError('plan.catalog_mismatch')
        if set(scope.output_contracts) - expected_ports.keys():
            raise StratboxValueError('plan.catalog_mismatch')
        for name, port in scope.output_contracts.items():
            if preserve_port_contract(expected_ports[name], port) != port:
                raise StratboxValueError('plan.catalog_mismatch')
        if scope.diagnostic_contract != expected_contract:
            raise StratboxValueError('plan.catalog_mismatch')
    return plan
