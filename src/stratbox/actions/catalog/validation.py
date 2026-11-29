"""Static catalog checks without importing implementation methods or providers."""
from stratbox.shared.errors import StratboxTypeError, StratboxValueError
from collections.abc import Mapping
from dataclasses import fields, is_dataclass

from stratbox.shared.errors import ErrorRef
from ..model import Call, MapCall, DispatchCall, RepeatUntil, CollectCall, InputRef, OutputRef, ParameterRef, CommandDefinition
from .closure import graph_calls, graph_bounds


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


def validate_catalog(actions, errors):
    static_edges = {}
    for definition in actions.list():
        if not definition.id.startswith(definition.kind + '.'):
            raise StratboxValueError('definition.kind_namespace')
        if any(not isinstance(ref, ErrorRef) for ref in definition.direct_errors):
            raise StratboxTypeError('definition.error_ref_required')
        errors.validate_refs(definition.direct_errors)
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
            _validate_body(body, actions, definition, errors)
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


def _parameter_names(actions, definition):
    result, seen, pending = set(), set(), [definition.id]
    while pending:
        identifier = pending.pop()
        if identifier in seen:
            continue
        seen.add(identifier)
        selected = actions.get(identifier)
        result.update(selected.parameters)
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


def _validate_body(body, actions, definition, errors, *, input_names=None, parameter_names=None):
    input_names = set(definition.inputs) | set(definition.entrances) if input_names is None else set(input_names)
    parameter_names = _parameter_names(actions, definition) if parameter_names is None else parameter_names
    steps = {step.step_id: step for step in body.steps}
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
    for name, step in steps.items():
        if isinstance(step, RepeatUntil):
            _validate_body(step.body, actions, definition, errors,
                input_names=input_names | set(step.inputs) | {step.state_input}, parameter_names=parameter_names)
        if isinstance(step, (Call, MapCall)):
            child = actions.get(step.action_id)
            supplied = set(step.inputs) | ({step.item_input} if isinstance(step, MapCall) else set())
            if supplied - (child.inputs.keys() | child.entrances.keys()):
                raise StratboxValueError('graph.unknown_input')
            if isinstance(step, MapCall) and step.output_port not in child.outputs:
                raise StratboxValueError('graph.unknown_output')
        if isinstance(step, DispatchCall):
            for key, identifier in step.alternatives.items():
                child = actions.get(identifier)
                supplied = (set(step.inputs) | {step.input_name}) - set(step.omitted_inputs.get(key, ()))
                if supplied - (child.inputs.keys() | child.entrances.keys()):
                    raise StratboxValueError('graph.unknown_input')
                if step.output_port not in child.outputs:
                    raise StratboxValueError('graph.unknown_output')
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
    for reference in _expressions(body.outputs):
        validate_reference(reference)


def validate_domains(actions, domains, errors):
    for domain in domains.domains.values():
        records = (*domain.series.values(), *domain.calculations.values(), *domain.products.values(),
                   *domain.common.get('publications', {}).values())
        for record in records:
            owners = (record, getattr(record, 'publication', None))
            for owner in owners:
                for identifier, specification in getattr(owner, 'commands', {}).items():
                    if actions.get(identifier).kind != 'command':
                        raise StratboxValueError('domain.command_required')
                    errors.validate_refs(specification.direct_errors)
