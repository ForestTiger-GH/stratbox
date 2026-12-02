"""Conditional physical mirrors of an already accepted exact edition."""
from __future__ import annotations

from stratbox.core.publication.artifacts import artifact_materialize
from stratbox.shared.data.codecs.canonical import canonical_tree
from stratbox.shared.data.configuration import parameter
from stratbox.shared.data.materials.carriers import Material
from stratbox.shared.data.state_evidence import AcceptedUseRef
from stratbox.shared.errors.failures import ExecutionFailure
from stratbox.shared.identity import canonical_manifest_bytes


def release_materialize_manifest(inputs, settings, parameters, context):
    reference = inputs['edition']
    if not isinstance(reference, AcceptedUseRef):
        raise ExecutionFailure('product.edition_invalid')
    maximum = parameter(parameters, settings, 'max_bytes', 64 * 1024**2)
    edition = context.provider('products').product_edition(reference, max_bytes=maximum)
    body = canonical_manifest_bytes(canonical_tree({
        'schema': 'stratbox.product-manifest/1', 'edition': reference,
        'manifest': edition.manifest,
        'meaning': 'physical_mirror_of_exact_edition',
    }))
    if len(body) > maximum:
        raise ExecutionFailure('storage.output_limit')
    material = Material(body, media_type='application/json')
    result = artifact_materialize({
        'material': material, 'destination': inputs['destination'],
        **({'expected_destination': inputs['expected_destination']}
           if 'expected_destination' in inputs else {}),
    }, settings, parameters, context)
    return {**result, 'identity': material.identity}
