"""Source-local products reference generic view and render actions."""
from stratbox.actions.model.domains import ProductSpec
from stratbox.domains.product_contracts import dataset_product_contract
from dataclasses import replace
from stratbox.shared.data.product_lifecycle import ProductLimits

SME_REGIONAL = ProductSpec("fns.sme.regional", commands={},
    settings={"format": "csv", "filters": {"geographic_level": (0, 1, 2)}},
    product_contract=dataset_product_contract('fns.sme.regional', targets=('fns.sme',),
        slot_policy='fixed_scope', format='csv', media_type='text/csv',
        renderer_id='stratbox.core.commands.products:product_render', intended_use='machine',
        allowed_axes=('selection', 'geography', 'perimeter', 'metrics'), required_axes=('selection',),
        limitations=('Regional SME registry stocks retain the source observation date and geographic level.',
                    'Selected source coverage does not certify every registry entity or historical publication.')))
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
LEGAL_ENTITIES_REGIONAL = ProductSpec("fns.1yur.regional", commands={},
    settings={"format": "csv"}, semantics={"scope": "reviewed_part_i"},
    product_contract=replace(_PART_I, policy=replace(_PART_I.policy, allow_known_partial=True)))
