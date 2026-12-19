"""Prepare a temporary ZIP for a host-owned transfer lease."""
from collections.abc import Mapping
from stratbox.actions.commands._contracts import C, P
from stratbox.shared.errors import ErrorRef
from stratbox.actions.model import AccessRequirement


DEFINITION = C(
    'command.delivery.zip',
    {
        'selection': P('transfer_selection', str),
    },
    {
        'offer': P('offer', Mapping),
    },
    resource='cpu',
    handler='stratbox.core.commands.space:archive',
    summary='Prepare a temporary ZIP for a host-owned transfer lease.',
    description='Prepare a temporary ZIP for a host-owned transfer lease.',
    action_stage='deliver',
    providers=('transfer',),
    access_requirements=(
        AccessRequirement('transfer', 'prepare', input_name='selection'),
    ),
    direct_errors=(
        ErrorRef('provider.undeclared'),
        ErrorRef('effect.identity_conflict'),
    ),
)
