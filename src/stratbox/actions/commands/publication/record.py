"""Record an observed day or a page of pending releases."""
from collections.abc import Mapping
from stratbox.actions.model import AccessRequirement
from stratbox.actions.commands._contracts import C, P
from stratbox.shared.data.assessment import UpdateAssessment
from stratbox.shared.data.publications import PublicationListing, AssetSelection

DEFINITION = C(
    'command.publication.record',
    {'state': P('publication_state', Mapping), 'listing': P('listing', PublicationListing),
     'selection': P('selection', AssetSelection), 'assessment': P('update_assessment', UpdateAssessment)},
    {'decision': P('publication_decision', Mapping)},
    providers=('lifecycle',), effects=('publication.record',), observes_mutable_state=True,
    access_requirements=(AccessRequirement('lifecycle', 'storage_scope'),),
    handler='stratbox.core.commands.publication_monitor:record',
    summary='Commit an observed publisher frontier and its event together.',
    action_stage='maintain',
)
