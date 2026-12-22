"""Static catalog checks without importing implementation methods or providers."""
from stratbox.shared.errors import StratboxTypeError, StratboxValueError
from collections.abc import Mapping
from dataclasses import fields, is_dataclass, replace

from stratbox.shared.errors import ErrorRef
from stratbox.actions.model import Call, MapCall, DispatchCall, RepeatUntil, CollectCall, InputRef, OutputRef, ParameterRef, CommandDefinition, PortContract, GraphBody, ControlInput, Condition, TargetRef
from stratbox.actions.catalog.closure import graph_calls, graph_bounds
from stratbox.actions.model.graph import control_parts
from stratbox.actions.model.references import CanonicalValueRef
from stratbox.actions.plan.models import TemplateInput, ValueRef


def _expressions(value):
    if isinstance(value, (InputRef, OutputRef, ParameterRef)):
        yield value
    elif isinstance(value, Mapping):
        for item in value.values():
            yield from _expressions(item)
    elif isinstance(value, (tuple, list)):
        for item in value:
            yield from _expressions(item)
    elif is_dataclass(value) and type(value).__module__.endswith('.graph'):
        for item in fields(value):
            yield from _expressions(getattr(value, item.name))


def _ordinary(value):
    if isinstance(value, ControlInput):
        raise StratboxValueError('graph.control_invalid')
    if isinstance(value, Mapping):
        for item in value.values():
            _ordinary(item)
    elif isinstance(value, (tuple, list)):
        for item in value:
            _ordinary(item)


def _control_literal(value):
    operand, basis_projection, projection, _, _ = control_parts(value)
    _ordinary(operand)
    if basis_projection or projection or isinstance(operand,
            (InputRef, OutputRef, ParameterRef, TargetRef, ValueRef, TemplateInput, CanonicalValueRef)):
        return False, None
    return True, operand


def validate_catalog(actions, errors, domains=None):
    static_edges, deferred = {}, {}
    domain_parameters = {} if domains is not None else None
    if domains is not None:
        for calculation in domains.neutral_calculations.values():
            for identifier, specification in calculation.commands.items():
                domain_parameters.setdefault(identifier, set()).update(specification.parameters)
        for domain in domains.domains.values():
            records = (*domain.series.values(), *domain.calculations.values(), *domain.products.values(),
                *domain.common.get('publications', {}).values())
            for record in records:
                for owner in (record, getattr(record, 'publication', None)):
                    for identifier, specification in getattr(owner, 'commands', {}).items():
                        domain_parameters.setdefault(identifier, set()).update(specification.parameters)
    for definition in actions.list():
        if not definition.id.startswith(definition.kind + '.'):
            raise StratboxValueError('definition.kind_namespace')
        if any(not isinstance(ref, ErrorRef) for ref in definition.direct_errors):
            raise StratboxTypeError('definition.error_ref_required')
        errors.validate_refs(definition.direct_errors)
        errors.validate_refs(ErrorRef(predicate.code) for port in (*definition.inputs.values(), *definition.outputs.values())
            for predicate in port.predicates)
        errors.validate_refs(ErrorRef(predicate.code) for predicate in definition.acceptance.predicates)
        body = getattr(definition, 'body', None)
        static_edges[definition.id] = graph_calls(body)
        allowed = {'command': set(), 'operation': {'command', 'operation'},
                   'scenario': {'operation', 'scenario'}, 'cascade': {'scenario'}}[definition.kind]
        for called in static_edges[definition.id] | definition.possible_calls:
            child = actions.get(called)
            if child.kind not in allowed:
                raise StratboxValueError('graph.invalid_kind')
        if isinstance(definition, CommandDefinition):
            if definition.possible_calls or definition.recipe:
                raise StratboxValueError('definition.command_composition')
            continue
        if body is not None:
            deferred[definition.id] = validate_graph_body(body, actions, definition, errors,
                domain_parameters=domain_parameters)
    # A normal authoring graph cannot recursively invoke itself. Recipes may
    # unroll a finite representation recursion whose explicit depth bound is
    # checked again when the recipe is instantiated.
    seen, active = set(), set()
    def visit(identifier):
        if identifier in active:
            raise StratboxValueError('graph.definition_cycle')
        if identifier in seen:
            return
        active.add(identifier)
        for child in static_edges[identifier]:
            visit(child)
        active.remove(identifier)
        seen.add(identifier)
    for identifier in static_edges:
        visit(identifier)
    potential = {item.id: static_edges[item.id] | item.possible_calls for item in actions.list()}
    def envelope(identifier, path):
        if identifier in path:
            cycle = path[path.index(identifier):]
            if not all(actions.get(member).recipe_bounds.get('recursion_depth') for member in cycle):
                raise StratboxValueError('recipe.unbounded_recursion')
            return
        if len(path) > len(potential):
            raise StratboxValueError('recipe.unbounded_recursion')
        for child in potential[identifier]:
            if child not in verified:
                envelope(child, (*path, identifier))
        verified.add(identifier)
    verified = set()
    for identifier in potential:
        if identifier not in verified:
            envelope(identifier, ())
    return deferred


def _parameter_names(actions, definition, domain_parameters=None):
    result, seen, pending = set(), set(), [definition.id]
    while pending:
        identifier = pending.pop()
        if identifier in seen:
            continue
        seen.add(identifier)
        selected = actions.get(identifier)
        result.update(selected.parameters)
        result.update((domain_parameters or {}).get(identifier, ()))
        bounds = graph_bounds(getattr(selected, 'body', None))
        if 'map_items' in bounds:
            result.update(('window', 'max_items', 'completion'))
        if 'repeat_passes' in bounds:
            result.add('max_passes')
        pending.extend(graph_calls(getattr(selected, 'body', None)) | selected.possible_calls)
    return result


def _step_ports(step, actions):
    if isinstance(step, Call):
        return actions.get(step.action_id).outputs
    if isinstance(step, (MapCall, CollectCall)):
        return {'items', 'outcomes'}
    if isinstance(step, DispatchCall):
        return {step.output_port}
    if isinstance(step, RepeatUntil):
        return {step.state_output}
    raise StratboxTypeError('graph.unsupported_node')


def _types(port):
    return port.value_type if isinstance(port.value_type, tuple) else (port.value_type,)


def _possible_types(consumer, producer):
    return any((issubclass(a, b) or issubclass(b, a)) and
        not (a in (bool, int, float) and b in (bool, int, float) and a is not b)
        for a in _types(consumer) for b in _types(producer))


def validate_graph_body(body, actions, definition, errors, *, input_names=None, parameter_names=None,
                        input_contracts=None, resolved=False, domain_parameters=None, parameter_contracts_for=None):
    """Check declared or resolved wiring before lowering it to a physical plan."""
    if not isinstance(body, GraphBody):
        raise StratboxTypeError('recipe.graph_required')
    input_names = set(definition.inputs) | set(definition.entrances) if input_names is None else set(input_names)
    input_contracts = definition.inputs if input_contracts is None else input_contracts
    parameter_names = _parameter_names(actions, definition, domain_parameters) if parameter_names is None else parameter_names
    if any(not isinstance(step, (Call, MapCall, DispatchCall, RepeatUntil, CollectCall)) for step in body.steps):
        raise StratboxTypeError('graph.unsupported_node')
    steps = {step.step_id: step for step in body.steps}
    deferred = []
    if set(body.outputs) - definition.outputs.keys():
        raise StratboxValueError('graph.unknown_output')
    if (resolved or definition.recipe is None) and {
            name for name, port in definition.outputs.items() if port.required} - body.outputs.keys():
        raise StratboxValueError('definition.output_contract_required')
    if (set(definition.acceptance.required_checks) | set(definition.acceptance.required_effects)) - steps.keys():
        raise StratboxValueError('graph.unknown_obligation')
    dependencies = {name: set(getattr(step, 'depends_on', ())) for name, step in steps.items()}
    def validate_reference(reference):
        if isinstance(reference, InputRef) and reference.name not in input_names:
            raise StratboxValueError('graph.unknown_input', context={'subject': reference.name})
        if isinstance(reference, ParameterRef) and reference.name not in parameter_names:
            raise StratboxValueError('graph.unknown_parameter', context={'subject': reference.name})
        if isinstance(reference, OutputRef):
            if reference.step not in steps:
                raise StratboxValueError('graph.unknown_step', context={'subject': reference.step})
            if reference.port not in _step_ports(steps[reference.step], actions):
                raise StratboxValueError('graph.unknown_output', context={'subject': reference.port})

    def producers(value):
        if isinstance(value, InputRef) and not value.path:
            return (input_contracts[value.name],) if value.name in input_contracts else ()
        if not isinstance(value, OutputRef) or value.path or value.step not in steps:
            return ()
        step = steps[value.step]
        if isinstance(step, Call):
            return (actions.get(step.action_id).outputs[value.port],)
        if isinstance(step, DispatchCall):
            return tuple(actions.get(identifier).outputs[value.port] for identifier in step.alternatives.values())
        if isinstance(step, (MapCall, CollectCall)):
            return (PortContract('result_collection' if value.port == 'items' else 'unit_outcomes', tuple,
                role='diagnostic' if value.port == 'outcomes'
                    or isinstance(step, CollectCall) and step.completion == 'diagnostic' else None),)
        return ()

    def connection(value, consumer, owner, *, semantic_edge=True):
        if isinstance(value, (InputRef, OutputRef, ParameterRef)):
            validate_reference(value)
        upstream = producers(value)
        if not upstream:
            # Paths, dynamic items and target-specialized ports are checked
            # against their concrete port contract before their task executes.
            from stratbox.actions.model.contracts import canonical_input_refs
            if canonical_input_refs(value, consumer):
                deferred.append((owner, 'canonical_value'))
            elif tuple(_expressions(value)) or type(value).__name__ in {'TemplateInput', 'ValueRef'}:
                deferred.append((owner, 'runtime_value'))
            elif value is not None:
                try:
                    replace(consumer, source=None, predicates=(), expected_coverage=frozenset(),
                        qualifications=frozenset(), expected_coordinates=(), qualification_requirements=()).validate(value)
                except (TypeError, ValueError) as error:
                    raise StratboxTypeError('graph.port_mismatch', context={'subject': owner}) from error
            return
        for producer in upstream:
            if not _possible_types(consumer, producer):
                raise StratboxTypeError('graph.port_mismatch', context={'subject': owner})
            if semantic_edge and isinstance(value, OutputRef) and not ({consumer.type_id, *consumer.alternatives} &
                    {producer.type_id, *producer.alternatives}):
                raise StratboxTypeError('graph.port_mismatch', context={'subject': owner})
            if consumer.role and producer.role and consumer.role != producer.role:
                raise StratboxTypeError('graph.port_mismatch', context={'subject': owner})
            selected = replace(consumer, source=None) if consumer.source and producer.source is None else consumer
            if not selected.compatible_with(producer):
                deferred.append((owner, 'selected_port'))

    def parameters(child, supplied, owner, target):
        selected = parameter_contracts_for(child.id, target) if parameter_contracts_for is not None else None
        names = set(selected) if selected is not None else _parameter_names(actions, child, domain_parameters)
        unknown = set(supplied) - names
        if unknown and (selected is not None or domain_parameters is not None
                        or not getattr(child, 'specification_required', False)):
            raise StratboxValueError('parameter.unknown', context={'subject': sorted(unknown)[0]})
        if unknown:
            deferred.extend((owner + '.' + name, 'target_parameter') for name in sorted(unknown))
        contracts = child.parameters if selected is None else selected
        for name, value in supplied.items():
            if name in contracts and not tuple(_expressions(value)):
                if type(value).__name__ not in {'ValueRef', 'TemplateInput', 'TargetRef'}:
                    contracts[name].validate(value)

    def call(child, supplied, owner, *, item_input=None):
        names = set(supplied) | ({item_input} if item_input else set())
        if names - (child.inputs.keys() | child.entrances.keys()):
            raise StratboxValueError('graph.unknown_input')
        missing = {name for name, port in child.inputs.items() if port.required} - names
        if missing and isinstance(child, CommandDefinition):
            raise StratboxValueError('invocation.input_required', context={'subject': sorted(missing)[0]})
        for name, value in supplied.items():
            if name in child.inputs:
                connection(value, child.inputs[name], owner + '.' + name)

    for name, step in steps.items():
        for key in ('inputs', 'parameters', 'alternative_parameters', 'target'):
            _ordinary(getattr(step, key, None))
        if step.condition is not None:
            if not isinstance(step.condition, Condition):
                raise StratboxValueError('graph.control_invalid')
            control_parts(step.condition.value, step.condition.path)
            _control_literal(step.condition.value)
        if isinstance(step, CollectCall):
            _ordinary(step.items)
        if isinstance(step, RepeatUntil):
            _control_literal(step.initial)
            if step.state_input in step.inputs or step.state_output not in step.body.outputs:
                raise StratboxValueError('graph.control_invalid')
            nested_definition = replace(definition, outputs={step.state_output: PortContract('inference_state')},
                acceptance=type(definition.acceptance)(), data_stages={},
                **({'function': None, 'transitions': ()} if definition.kind == 'operation' else {}))
            deferred.extend(validate_graph_body(step.body, actions, nested_definition, errors,
                input_names=input_names | set(step.inputs) | {step.state_input}, parameter_names=parameter_names,
                input_contracts=input_contracts, resolved=True, domain_parameters=domain_parameters,
                parameter_contracts_for=parameter_contracts_for))
        if isinstance(step, (Call, MapCall)):
            child = actions.get(step.action_id)
            call(child, step.inputs, name, item_input=step.item_input if isinstance(step, MapCall) else None)
            parameters(child, step.parameters, name, step.target)
            if isinstance(step, MapCall):
                if step.output_port not in child.outputs:
                    raise StratboxValueError('graph.unknown_output')
                if step.item_input in step.inputs:
                    raise StratboxValueError('graph.control_invalid')
                literal, value = _control_literal(step.items)
                if literal and (not isinstance(value, (tuple, list)) or len(value) > step.max_items):
                    raise StratboxValueError('graph.invalid_map')
        if isinstance(step, DispatchCall):
            if (step.selector_kind not in {'material_format', 'acquisition_kind'} or not step.alternatives
                    or any(not isinstance(key, str) or not key for key in step.alternatives)
                    or step.input_name in step.inputs):
                raise StratboxValueError('graph.control_invalid')
            literal, value = _control_literal(step.selector)
            if step.selector_kind == 'material_format':
                from stratbox.shared.data.materials.inspection import MaterialInspection
                if literal and not isinstance(value, MaterialInspection) or step.forwarded is None:
                    raise StratboxValueError('graph.control_invalid')
                _control_literal(step.forwarded)
            elif step.forwarded is not None or step.alternatives.keys() - {'file', 'http'}:
                raise StratboxValueError('graph.control_invalid')
            ports = []
            for key, identifier in step.alternatives.items():
                child = actions.get(identifier)
                supplied = (set(step.inputs) | {step.input_name}) - set(step.omitted_inputs.get(key, ()))
                if supplied - (child.inputs.keys() | child.entrances.keys()):
                    raise StratboxValueError('graph.unknown_input')
                if step.output_port not in child.outputs:
                    raise StratboxValueError('graph.unknown_output')
                ports.append(child.outputs[step.output_port])
                actual = {name: value for name, value in step.inputs.items() if name in supplied}
                call(child, actual, name + '.' + key,
                    item_input=step.input_name if step.input_name in supplied else None)
                parameters(child, {**step.parameters, **step.alternative_parameters.get(key, {})}, name + '.' + key, step.target)
            first = ports[0]
            if any(not _possible_types(first, port) or first.role != port.role
                   or not ({first.type_id, *first.alternatives} & {port.type_id, *port.alternatives})
                   for port in ports[1:]):
                raise StratboxTypeError('graph.port_mismatch', context={'subject': name})
        values = tuple(getattr(step, key, None) for key in ('inputs', 'parameters', 'alternative_parameters', 'condition', 'items', 'initial', 'selector', 'forwarded', 'target'))
        for reference in _expressions(values):
            validate_reference(reference)
            if isinstance(reference, OutputRef):
                dependencies[name].add(reference.step)
        if dependencies[name] - steps.keys():
            raise StratboxValueError('graph.unknown_step')
    ordered = set()
    while len(ordered) < len(steps):
        ready = {name for name, needs in dependencies.items() if name not in ordered and needs <= ordered}
        if not ready:
            raise StratboxValueError('graph.cycle')
        ordered.update(ready)
    _ordinary(body.outputs)
    for reference in _expressions(body.outputs):
        validate_reference(reference)
    for name, value in body.outputs.items():
        connection(value, definition.outputs[name], 'output.' + name, semantic_edge=False)
    for name, reference in definition.entrances.items():
        if not isinstance(reference, OutputRef):
            raise StratboxValueError('recipe.undeclared_port')
        if definition.recipe is not None and not body.steps and not resolved:
            deferred.append(('entrance.' + name, 'resolved_entrance'))
            continue
        validate_reference(reference)
        if name in definition.inputs:
            for producer in producers(reference):
                if not _possible_types(producer, definition.inputs[name]):
                    raise StratboxTypeError('graph.port_mismatch', context={'subject': name})
    return tuple(sorted(set(deferred)))


def validate_domains(actions, domains, errors):
    admitted_methods = set()
    for action in actions.list(kind='command'):
        admitted_methods.add(action.id)
        if action.method is not None:
            admitted_methods.add(action.method.locator)
    for product in domains.neutral_products.values():
        # A neutral definition uses catalogued commands without publisher qualification rules.
        if (product.commands or product.lifecycle is not None
                or any(profile.renderer_id not in admitted_methods for profile in product.product_contract.profiles)
                or any(set(rule.producer_ids) - admitted_methods for rule in product.product_contract.member_rules)):
            raise StratboxValueError('product.definition_unavailable')
    from stratbox.actions.catalog.neutral import calculation_scope
    neutral = (calculation_scope(domains.neutral_calculations),) if domains.neutral_calculations else ()
    for domain in (*domains.domains.values(), *neutral):
        for rule in domain.property_rules:
            errors.validate_refs(ErrorRef(code) for code in rule.diagnostics)
        for series in domain.series.values():
            parsers = {'command.table.interpret', 'command.table.extract'}
            methods = (admitted_methods & parsers) | {spec.method.locator
                for name, spec in series.commands.items() if name in parsers}
            if any(part.parser_method not in methods for part in series.extractions):
                raise StratboxValueError('statistics.unknown_method')
        records = (*domain.series.values(), *domain.calculations.values(), *domain.products.values(),
                   *domain.common.get('publications', {}).values())
        for record in records:
            lifecycle = getattr(record, 'lifecycle', None)
            declared_rules = set(getattr(lifecycle, 'qualification_rules', ()))
            command_rules = {ref for specification in record.commands.values()
                             for ref in specification.semantic_rules}
            if lifecycle is not None and declared_rules != command_rules:
                raise StratboxValueError('qualification.rule_unresolved')
            for ref in getattr(lifecycle, 'qualification_rules', ()):
                selected = domain.rules.get(ref.rule_id)
                if (selected is None or selected.ref != ref
                        or selected.scope.key != record.id):
                    raise StratboxValueError('qualification.rule_unresolved')
            publication = getattr(record, 'publication', None)
            canonical = domain.common.get('publications', {}).get(getattr(publication, 'id', None))
            if canonical is not None and publication != canonical:
                raise StratboxValueError('catalog.feed_identity')
            owners = (record, getattr(record, 'publication', None))
            for owner in owners:
                for identifier, specification in getattr(owner, 'commands', {}).items():
                    definition = actions.get(identifier)
                    if definition.kind != 'command':
                        raise StratboxValueError('domain.command_required')
                    if any(not isinstance(ref, ErrorRef) for ref in specification.direct_errors):
                        raise StratboxTypeError('definition.error_ref_required')
                    errors.validate_refs(specification.direct_errors)
                    for ref in specification.semantic_rules:
                        selected = domain.rules.get(ref.rule_id)
                        if selected is None or selected.ref != ref or specification.method.locator not in selected.producer_ids:
                            raise StratboxValueError('qualification.rule_unresolved')
                    from stratbox.actions.model.parameters import merge_parameter_contracts
                    for name, contract in specification.parameters.items():
                        if name in definition.parameters:
                            merge_parameter_contracts(definition.parameters[name], contract)
