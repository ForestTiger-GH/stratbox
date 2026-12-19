"""Commit a derived revision with exact parent evidence."""
from collections.abc import Mapping
from stratbox.actions.commands._contracts import C, P
from stratbox.shared.errors import ErrorRef
from stratbox.actions.model import AccessRequirement


DEFINITION = C(
    'command.universe.derive',
    {
        'request': P('space_request', str),
    },
    {
        'snapshot': P('universe_snapshot', Mapping),
    },
    resource='storage_write',
    handler='stratbox.core.commands.space:derive',
    summary='Commit a derived revision with exact parent evidence.',
    description='Commit a derived revision with exact parent evidence.',
    action_stage='retain',
    providers=('universe',),
    access_requirements=(
        AccessRequirement('universe', 'describe', input_name='request'),
        AccessRequirement('universe', 'commit', input_name='request'),
        AccessRequirement('universe', 'reconcile', input_name='request'),
    ),
    effects=('universe.derive',),
    direct_errors=(
        ErrorRef('provider.undeclared'),
        ErrorRef('effect.identity_conflict'),
        ErrorRef('dataset.unknown'),
        ErrorRef('effect.rejected'),
    ),
)
