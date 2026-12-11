"""Select members from an inspected archive using the target's source rules."""
from stratbox.actions.model import CommandDefinition
from stratbox.actions.commands._contracts import ArchiveInventory, ArchiveMemberSelection, P


DEFINITION = CommandDefinition(
    'command.archive.select',
    inputs={'inventory': P('archive_inventory', ArchiveInventory)},
    outputs={'selection': P('archive_selection', ArchiveMemberSelection)},
    specification_required=True,
    summary='Select archive members using the source declaration.',
    action_stage='extract',
)
