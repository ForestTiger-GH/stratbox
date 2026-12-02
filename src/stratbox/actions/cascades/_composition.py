"""Finite source-refresh composition owned by the source cascade."""
from collections.abc import Mapping
from dataclasses import replace

from stratbox.actions.model import Call, CollectCall, GraphBody, OutputRef
from stratbox.actions.commands._contracts import P
from stratbox.shared.errors import StratboxValueError


def sources_refresh(definition, values, parameters, record, catalog=None):
    members = values.get('members')
    limit = min(parameters.get('max_items', 10000), definition.recipe_bounds['map_items'])
    if isinstance(members, (tuple, list)) and len(members) > limit:
        raise StratboxValueError('recipe.member_limit')
    if isinstance(members, (tuple, list)) and not members:
        if not parameters.get('allow_empty', False):
            raise StratboxValueError('cascade.members_required')
        return replace(definition, body=GraphBody((), {'results': (), 'outcomes': ()}))
    if isinstance(members, (tuple, list)) and members and all(
            hasattr(item, 'action_id') or isinstance(item, Mapping) for item in members):
        from stratbox.actions.preparation.requests import InvocationRequest
        steps, outputs, required, optional = [], [], [], []
        for ordinal, item in enumerate(members):
            if isinstance(item, InvocationRequest):
                action, args, params, chosen = item.action_id, item.inputs, item.parameters, item.target
                is_required = True
            else:
                action = item.get('action_id', 'scenario.series.refresh')
                args, params, chosen = item.get('inputs', {}), item.get('parameters', {}), item.get('target')
                is_required = item.get('required', True)
            if catalog.get(action).kind != 'scenario':
                raise StratboxValueError('cascade.scenario_required')
            name = 'member' + str(ordinal)
            steps.append(Call(name, action, args, params, target=chosen, required=is_required))
            outputs.append(OutputRef(name, params.get('result_port', 'dataset')))
            if is_required:
                required.append(name)
            else:
                optional.append(ordinal)
        steps.append(CollectCall('results', tuple(outputs), optional_items=frozenset(optional),
            min_items=0 if parameters.get('allow_empty', False) else 1))
        return replace(definition,
            outputs={'results': P('result_collection', tuple), 'outcomes': P('unit_outcomes', tuple)},
            body=GraphBody(tuple(steps), {'results': OutputRef('results', 'items'),
                'outcomes': OutputRef('results', 'outcomes')}, required_completions=tuple(required)))
    return definition
