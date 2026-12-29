"""Read the current feed checkpoint and resolve one known document."""
from collections.abc import Mapping
from stratbox.actions.model import AccessRequirement
from stratbox.actions.commands._contracts import C, P
from stratbox.shared.data.publications import AssetSelection

DEFINITION = C(
    'command.publication.state.read',
    {'options': P('publication_options', Mapping, required=False),
     'issue': P('issue', str, required=False)},
    {'state': P('publication_state', Mapping), 'baseline': P('baseline', str),
     'query': P('query', Mapping), 'selection': P('selection', AssetSelection)},
    resource='storage_read', providers=('lifecycle',), observes_mutable_state=True,
    access_requirements=(AccessRequirement('lifecycle', 'publication_state'),),
    handler='stratbox.core.commands.publication_monitor:read',
    summary='Read the checkpoint and resolve a monitored feed or admitted release.',
    action_stage='locate',
)
