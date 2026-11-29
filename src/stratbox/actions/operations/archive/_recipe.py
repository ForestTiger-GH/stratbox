"""Pure recipes owned by the adjacent action family."""
from dataclasses import replace
from stratbox.actions.commands._contracts import P
from stratbox.actions.model import Call, GraphBody, InputRef, OutputRef
from stratbox.actions.operations._publication import _named


def archive(definition, values, parameters, record, catalog=None):
    return _named(definition, values, reference=OutputRef('save', 'reference'))
