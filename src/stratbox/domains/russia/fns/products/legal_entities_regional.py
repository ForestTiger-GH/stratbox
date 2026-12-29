"""fns / products / legal entities regional."""
from stratbox.domains.lifecycle import author_product
from stratbox.domains.russia.fns.products._profiles import regional_settings
from stratbox.actions.model.domains import ProductSpec
from stratbox.domains.product_contracts import dataset_product_contract
from dataclasses import replace
from stratbox.shared.data.product_lifecycle import ProductLimits


_PART_I = dataset_product_contract('fns.1yur.regional', targets=('fns.1yur',),
        slot_policy='fixed_scope', format='csv', media_type='text/csv',
        renderer_id='stratbox.core.commands.products:product_render', intended_use='machine',
        # The reviewed Part I fixture needs 6,293,590 aggregate proof/read bytes:
        # exact content, prepared view, encoded CSV, canonical proofs and bytes.
        limits=ProductLimits(max_proof_bytes=8 * 1024**2),
        completeness='known_partial', required_semantics=(('scope', 'reviewed_part_i'),),
        allowed_axes=('selection', 'geography', 'perimeter', 'metrics'), required_axes=('selection',),
        limitations=('The product is restricted to reviewed Part I regional legal entity statistics.',
                    'No coverage or semantics of unreviewed report sections are inferred.'))


LEGAL_ENTITIES_REGIONAL = author_product(ProductSpec("fns.1yur.regional", commands={},
    settings=regional_settings('fns.1yur'), semantics={"scope": "reviewed_part_i"},
    placement='fns-1yur-regional', product_contract=replace(_PART_I, policy=replace(_PART_I.policy, allow_known_partial=True))), scientific_scope='Known-partial reviewed Form 1-YUR Part I regional representation.', limitations=('The exact product contract controls required members and selected scope.', 'Rendering and publication do not establish independent source truth or historical coverage.'))
