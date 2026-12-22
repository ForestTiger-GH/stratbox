"""Review a scoped local inventory independently from a publisher observation."""
from collections.abc import Mapping
from stratbox.actions.commands._contracts import C, P
from stratbox.shared.errors import ErrorRef


DEFINITION = C(
    'command.inventory.inspect',
    {'candidates': P('inventory_candidates', tuple), 'query': P('inventory_query', Mapping)},
    {'inventory': P('inventory_candidates', tuple), 'gaps': P('inventory_gaps', tuple),
     'verification_needed': P('verification_needed', tuple),
     'coverage': P('inventory_coverage', Mapping), 'cursor': P('inventory_cursor', str)},
    handler='stratbox.core.commands.inventory:inspect',
    summary='Page authorised local candidates, missing scopes and outstanding checks.',
    description='Report index, byte and qualification evidence independently of publisher freshness.',
    action_stage='inspect', direct_errors=(ErrorRef('qualification.authority_required'),),
)
