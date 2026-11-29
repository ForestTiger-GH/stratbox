"""Resolve the pure graph strategy declared by a action definition."""
from stratbox.shared.errors import StratboxTypeError, StratboxValueError
from dataclasses import replace
from stratbox.actions.model import GraphBody
from stratbox.actions.catalog.closure import graph_calls, graph_bounds, validate_graph_size


def resolve_recipe(definition, values, parameters, record, catalog=None):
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
    if {name for name, port in definition.outputs.items() if port.required} - resolved.body.outputs.keys():
        raise StratboxValueError('recipe.contract_conflict')
    if any(name not in definition.entrances or reference != definition.entrances[name]
           for name, reference in resolved.entrances.items()):
        raise StratboxValueError('recipe.undeclared_port')
    for name, value in graph_bounds(resolved.body).items():
        if name not in bounds or value > bounds[name]:
            raise StratboxValueError('recipe.bound_exceeded')
    from stratbox.actions.catalog.validation import _validate_body
    _validate_body(resolved.body, catalog, resolved, None)
    from .binding import preserve_port_contract
    return replace(resolved,
        inputs={name: preserve_port_contract(definition.inputs[name], port) for name, port in resolved.inputs.items()},
        outputs={name: preserve_port_contract(definition.outputs[name], resolved.outputs[name]) for name in resolved.body.outputs},
        parameters=definition.parameters, direct_errors=definition.direct_errors,
        possible_calls=definition.possible_calls, source_binding=definition.source_binding,
        carrier_output=definition.carrier_output, acceptance=definition.acceptance,
        action_stage=definition.action_stage,
        data_stages={name: stage for name, stage in definition.data_stages.items() if name in resolved.body.outputs},
        recipe_bounds=definition.recipe_bounds, summary=definition.summary, description=definition.description)
