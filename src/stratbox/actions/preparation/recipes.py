"""Resolve the pure graph strategy declared by a action definition."""
from stratbox.shared.errors import StratboxTypeError, StratboxValueError
from dataclasses import replace
from stratbox.actions.model import GraphBody, Call, MapCall, OutputRef, DispatchCall, RepeatUntil
from stratbox.actions.model.graph import control_parts
from stratbox.actions.catalog.closure import graph_calls, graph_bounds, validate_graph_size


def _preserve_obligations(definition, resolved, values, catalog):
    """Keep an obligation's action or a declared, typed entrance at its output."""
    original = {step.step_id: step for step in definition.body.steps}
    selected = {step.step_id: step for step in resolved.body.steps}
    for field in ('required_checks', 'required_effects', 'required_completions'):
        for name in getattr(definition.body, field):
            prior = original[name]
            retained = [selected[item] for item in getattr(resolved.body, field)]
            matches = [step for step in retained if type(step) is type(prior) and
                getattr(step, 'action_id', None) == getattr(prior, 'action_id', None)]
            if any(step.condition == prior.condition and step.required == prior.required
                   for step in matches):
                continue
            entrances = [(key, reference) for key, reference in definition.entrances.items()
                if key in values and isinstance(reference, OutputRef) and reference.step == name]
            if not entrances or not isinstance(prior, Call):
                raise StratboxValueError('recipe.contract_conflict')
            child = catalog.get(prior.action_id)
            for key, reference in entrances:
                value = values[key]
                if reference.path or reference.port not in child.outputs:
                    raise StratboxValueError('recipe.contract_conflict')
                if type(value).__name__ not in {'ValueRef', 'TemplateInput', 'GuardedValue'}:
                    child.outputs[reference.port].validate(value)


def verify_control_requirements(requirements, site, actual, *, code):
    """Check every active role against the immutable recipe declaration."""
    prefix = site + ':'
    declared = {name.removeprefix(prefix): minimum for name, minimum in requirements.items()
                if name.startswith(prefix)}
    for role in declared.keys() | actual.keys():
        minimum = declared.get(role, ())
        selected = actual.get(role, ())
        if selected and not minimum or not set(minimum).issubset(selected):
            raise StratboxValueError(code)


def _verify_recipe_controls(body, requirements, prefix=''):
    for step in body.steps:
        site = prefix + step.step_id
        sources = {}
        if step.condition is not None:
            sources['condition'] = control_parts(step.condition.value, step.condition.path)[3]
        if isinstance(step, MapCall):
            sources['items'] = control_parts(step.items)[3]
        elif isinstance(step, DispatchCall):
            sources['selector'] = control_parts(step.selector)[3]
            if step.selector_kind == 'material_format':
                sources['forwarded'] = control_parts(step.forwarded)[3]
        elif isinstance(step, RepeatUntil):
            sources['initial'] = control_parts(step.initial)[3]
            sources['state'] = step.state_qualifications
            _verify_recipe_controls(step.body, requirements, site + '/')
        verify_control_requirements(requirements, site, sources, code='recipe.contract_conflict')


def resolve_recipe(definition, values, parameters, record, catalog=None, *,
                   parameter_names=None, parameter_contracts_for=None):
    reference = definition.recipe
    if reference is None:
        return definition
    resolved = reference.resolve()(definition, values, parameters, record, catalog)
    if type(resolved) is not type(definition) or resolved.id != definition.id:
        raise StratboxValueError("recipe.definition_identity_changed")
    if not isinstance(getattr(resolved, "body", None), GraphBody):
        raise StratboxTypeError("recipe.graph_required")
    bounds = {**graph_bounds(getattr(definition, 'body', None)), **definition.recipe_bounds}
    validate_graph_size(resolved.body, max_nodes=bounds.get('graph_nodes', 10000),
                        max_depth=bounds.get('graph_depth', 32))
    allowed = graph_calls(getattr(definition, 'body', None)) | definition.possible_calls
    if graph_calls(resolved.body) - allowed:
        raise StratboxValueError('recipe.undeclared_call')
    if set(resolved.inputs) - definition.inputs.keys() or set(resolved.body.outputs) - definition.outputs.keys():
        raise StratboxValueError('recipe.undeclared_port')
    if {name for name, port in definition.inputs.items() if port.required} - resolved.inputs.keys():
        raise StratboxValueError('recipe.contract_conflict')
    if set(resolved.body.outputs) - resolved.outputs.keys():
        raise StratboxValueError('recipe.undeclared_port')
    if {name for name, port in definition.outputs.items() if port.required} - resolved.body.outputs.keys():
        raise StratboxValueError('recipe.contract_conflict')
    if any(name not in definition.entrances or reference != definition.entrances[name]
           for name, reference in resolved.entrances.items()):
        raise StratboxValueError('recipe.undeclared_port')
    for name, value in graph_bounds(resolved.body).items():
        if name not in bounds or value > bounds[name]:
            raise StratboxValueError('recipe.bound_exceeded')
    _preserve_obligations(definition, resolved, values, catalog)
    from stratbox.actions.catalog.validation import validate_graph_body
    from stratbox.actions.preparation.binding import preserve_port_contract
    authored = ({'function': definition.function, 'transitions': definition.transitions}
                if definition.kind == 'operation' else {})
    checked = replace(resolved, **authored,
        inputs={name: preserve_port_contract(definition.inputs[name], port) for name, port in resolved.inputs.items()},
        outputs={name: preserve_port_contract(definition.outputs[name], resolved.outputs[name]) for name in resolved.body.outputs},
        parameters=definition.parameters, direct_errors=definition.direct_errors,
        possible_calls=definition.possible_calls, source_binding=definition.source_binding,
        carrier_output=definition.carrier_output, logical_output=definition.logical_output, acceptance=definition.acceptance,
        action_stage=definition.action_stage,
        data_stages={name: stage for name, stage in definition.data_stages.items() if name in resolved.body.outputs},
        recipe_bounds=definition.recipe_bounds, recipe_control_requirements=definition.recipe_control_requirements,
        summary=definition.summary, description=definition.description)
    validate_graph_body(checked.body, catalog, checked, None, resolved=True,
        parameter_names=parameter_names, parameter_contracts_for=parameter_contracts_for)
    _verify_recipe_controls(checked.body, definition.recipe_control_requirements)
    return checked
