"""Read and qualify a complete record member for a specific use."""
from collections.abc import Mapping
from stratbox.actions.commands._contracts import C, P
from stratbox.shared.data.materials.carriers import Material


DEFINITION = C(
    'command.records.open',
    {
        'material': P('material', Material),
        'claim': P('claim', Mapping),
    },
    {
        'rows': P('rows', tuple),
        'evidence': P('evidence', Mapping),
    },
    resource='parse',
    handler='stratbox.core.commands.space_readers:open_records',
    summary='Read and qualify a complete record member for a specific use.',
    description='Read and qualify a complete record member for a specific use.',
    action_stage='extract',
)
