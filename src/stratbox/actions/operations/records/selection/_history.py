"""Pure recipes owned by the adjacent action family."""
from dataclasses import replace
from stratbox.actions.commands._contracts import P
from stratbox.actions.model import Call, GraphBody, InputRef, OutputRef
from stratbox.actions.operations._publication import _named


def history(definition, values, parameters, record, catalog=None):
    if 'query' not in values:
        return definition
    select = Call('select', 'command.observations.select', {'dataset': OutputRef('revisions', 'dataset'), 'query': InputRef('query')})
    validate = replace(definition.body.steps[-1], inputs={'dataset': OutputRef('select', 'dataset')})
    return replace(definition, body=replace(definition.body, steps=(*definition.body.steps[:-1], select, validate)))
