"""Materialize an exact immutable edition manifest without changing publication."""
from stratbox.actions.commands._contracts import C, P, product_access
from stratbox.actions.commands.artifact.materialize import DEFINITION as MATERIALIZE
from stratbox.actions.commands.release._contracts import PUBLICATION_ERRORS
from stratbox.actions.model.parameter_profiles import parameter_contracts
from stratbox.shared.data.state_evidence import AcceptedUseRef
from stratbox.shared.identity import ByteIdentity

from stratbox.actions.model import AccessRequirement, SourceBindingPolicy

DEFINITION = C(
    'command.release.materialize_manifest',
    {'edition': P('accepted_use', AcceptedUseRef), 'destination': P('destination', str),
     'expected_destination': P('byte_identity', ByteIdentity, required=False)},
    {'receipt': P('effect_receipt'), 'identity': P('byte_identity', ByteIdentity)},
    providers=('products', 'filestore'), resource='storage_write', effects=('storage.write',),
    access_requirements=product_access(('edition',), 'product_edition') + (
        AccessRequirement('filestore', 'read'),
        AccessRequirement('filestore', 'scope'),
        AccessRequirement('filestore', 'validate_destination', required=False),
        AccessRequirement('filestore', 'inspect', required=False),
        AccessRequirement('filestore', 'observe_transition', required=False),
    ),
    source_binding=SourceBindingPolicy(bind_target=False),
    handler='stratbox.core.commands.releases:release_materialize_manifest',
    parameters=parameter_contracts(('policy', 'delivery_id', 'max_bytes')),
    summary='Write a conditional external mirror of an exact edition manifest.',
    action_stage='deliver', data_stages={'receipt': 'materialization'},
    direct_errors=tuple(dict.fromkeys((*PUBLICATION_ERRORS, *MATERIALIZE.direct_errors))),
)
