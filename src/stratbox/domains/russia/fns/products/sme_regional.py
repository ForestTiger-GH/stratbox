"""fns / products / sme regional."""
from stratbox.domains.lifecycle import author_product
from stratbox.domains.russia.fns.products._profiles import regional_settings
from stratbox.actions.model.domains import ProductSpec
from stratbox.domains.product_contracts import dataset_product_contract


SME_REGIONAL = author_product(ProductSpec("fns.sme.regional", commands={},
    settings=regional_settings('fns.sme', filters={'geographic_level': (0, 1, 2)}),
    placement='fns-sme-regional', product_contract=dataset_product_contract('fns.sme.regional', targets=('fns.sme',),
        slot_policy='fixed_scope', format='csv', media_type='text/csv',
        renderer_id='stratbox.core.commands.products:product_render', intended_use='machine',
        allowed_axes=('selection', 'geography', 'perimeter', 'metrics'), required_axes=('selection',),
        limitations=('Regional SME registry stocks retain the source observation date and geographic level.',
                    'Selected source coverage does not certify every registry entity or historical publication.'))), scientific_scope='Regional SME registry stock representation with source dates and geographic levels.', limitations=('The exact product contract controls required members and selected scope.', 'Rendering and publication do not establish independent source truth or historical coverage.'))
