"""Bind an accepted edition and explicit publication preconditions into an intent."""
from datetime import datetime
from stratbox.actions.commands._contracts import C, P, product_access
from stratbox.actions.commands.release._contracts import PUBLICATION_ERRORS
from stratbox.shared.data.product_lifecycle import ProductEdition, ProductPublicationIntent, PublicationToken
from stratbox.shared.data.state_evidence import AcceptedUseRef

from stratbox.actions.model import SourceBindingPolicy

DEFINITION = C(
    'command.release.prepare',
    {'edition': P('product_edition', ProductEdition),
     'expected_token': P('publication_token', PublicationToken),
     'transition_id': P('transition_id', str), 'reason': P('reason', str),
     'evaluated_at': P('evaluated_at', datetime),
     'operation': P('publication_operation', str, required=False),
     'predecessor': P('accepted_use', AcceptedUseRef, required=False)},
    {'intent': P('product_publication_intent', ProductPublicationIntent)},
    providers=('products',), observes_mutable_state=True,
    access_requirements=product_access(('edition',), 'product_edition') + product_access((), 'storage_scope'),
    source_binding=SourceBindingPolicy(bind_target=False),
    handler='stratbox.core.commands.releases:release_prepare',
    summary='Prepare an explicit publication intent for the exact accepted edition.',
    action_stage='prepare', direct_errors=PUBLICATION_ERRORS,
)
