"""Project a pinned model scope with contributor evidence and gaps."""
from collections.abc import Mapping
from stratbox.actions.commands._contracts import C, P
from stratbox.shared.errors import ErrorRef
from stratbox.actions.model import AccessRequirement


DEFINITION = C(
    'command.universe.slice',
    {
        'request': P('space_request', str),
    },
    {
        'slice': P('universe_slice', Mapping),
    },
    resource='cpu',
    handler='stratbox.core.commands.space:slice_universe',
    summary='Project a pinned model scope with contributor evidence and gaps.',
    description='Project a pinned model scope with contributor evidence and gaps.',
    action_stage='extract',
    providers=('universe',),
    access_requirements=(
        AccessRequirement('universe', 'slice', input_name='request'),
    ),
    direct_errors=(
        ErrorRef('provider.undeclared'),
        ErrorRef('effect.identity_conflict'),
    ),
)
