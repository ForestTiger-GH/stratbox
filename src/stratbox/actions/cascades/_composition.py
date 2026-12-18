"""Finite source-refresh composition owned by the source cascade."""
from dataclasses import replace

from stratbox.actions.cascades._members import source_requests
from stratbox.actions.model import Call, CollectCall, GraphBody, OutputRef
from stratbox.shared.errors import StratboxValueError


def sources_refresh(definition, values, parameters, record, catalog=None):
    members = values.get('members')
    if not isinstance(members, (tuple, list)):
        return definition
    limit = min(parameters.get('max_items', 10000), definition.recipe_bounds['map_items'])
    if len(members) > limit:
        raise StratboxValueError('recipe.member_limit')
    allow_empty = parameters.get('allow_empty', False)
    if not members:
        if not allow_empty:
            raise StratboxValueError('cascade.members_required')
        return replace(definition, body=GraphBody((), {'results': (), 'outcomes': ()}))

    port = parameters.get('result_port')
    requests = source_requests(members, catalog, default_port='dataset' if port is None else port)
    if requests is None:
        return definition
    steps, outputs, required, optional = [], [], [], []
    for ordinal, member in enumerate(requests):
        name = 'member' + str(ordinal)
        steps.append(Call(name, member.action_id, member.inputs, member.parameters,
                          target=member.target, required=member.required))
        outputs.append(OutputRef(name, member.output_port))
        if member.required:
            required.append(name)
        else:
            optional.append(ordinal)
    steps.append(CollectCall('results', tuple(outputs), optional_items=frozenset(optional),
                             min_items=0 if allow_empty else 1))
    return replace(definition, body=GraphBody(tuple(steps), {
        'results': OutputRef('results', 'items'), 'outcomes': OutputRef('results', 'outcomes'),
    }, required_completions=tuple(required)))
