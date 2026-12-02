"""Deterministic requested delivery manifests without runtime dependencies."""
from stratbox.shared.data.codecs.canonical import canonical_tree
from stratbox.shared.data.materials.carriers import Material
from stratbox.shared.identity import canonical_manifest_bytes


def marker_material(intent, edition):
    """Bind exact edition, independent obligations and requested physical paths."""
    return Material(canonical_manifest_bytes(canonical_tree({
        'schema': 'stratbox.product-delivery-marker/1',
        'edition': intent.edition, 'manifest_identity': edition.manifest_identity,
        'delivery_id': intent.delivery_id, 'delivery_identity': intent.identity,
        'expectation': intent.expectation,
        'requested_members': tuple({'key': member.key, 'destination': member.destination,
            'identity': member.artifact.byte_identity,
            'representation': member.artifact.representation} for member in intent.members),
        'guarantee': 'required_member_postconditions_verified',
    })), media_type='application/json')
