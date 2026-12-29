"""cbr.sors.workbook canonical definition."""
from stratbox.domains.russia.cbr.errors.bindings.sors import CALCULATIONS_SORS_PRODUCTS_PRODUCT_RENDER, CALCULATIONS_SORS_PRODUCTS_VIEW_PREPARE, CALCULATIONS_SORS_SERIALIZATION_VALUE_DECODE, CALCULATIONS_SORS_SERIALIZATION_VALUE_ENCODE
from stratbox.actions.model.parameter_profiles import parameter_contracts
from stratbox.actions.model.domains import CommandSpec, ProductSpec
from stratbox.actions.model.methods import MethodRef
from stratbox.domains.product_contracts import dataset_product_contract
from stratbox.domains.lifecycle import author_product

SORS_WORKBOOK = author_product(ProductSpec(
    id="cbr.sors.workbook",
    placement='sors', product_contract=dataset_product_contract('cbr.sors.workbook', targets=('cbr.sors',),
        slot_policy='fixed_scope', format='xlsx',
        media_type='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet',
        renderer_id='stratbox.domains.russia.cbr.calculations.sors.products:product_render',
        intended_use='human', allowed_axes=('selection', 'portfolio', 'regions', 'classes'),
        required_axes=('selection',), qualification_kinds=('scientific_derivation',),
        allowed_types=('data.derived_dataset',),
        producer_ids=('stratbox.domains.russia.cbr.calculations.sors.stages:observations_assemble',),
        native_type_id='domain.cbr.calculations.sors.results.sors_restoration_result',
        required_semantics=(('input_topology', 'coupled'), ('measure_kind', 'stock'), ('unit', 'million_rubles')),
        completeness='complete', limitations=(
            'Managed publication requires the exact certified full coupled SORS result and native proof grids.',
            'Published, derived, latent and conditionally reconstructed quantities retain their evidence tiers.',
            'A view selection never creates scientific completeness outside the qualified full result.')),
    inputs={"dataset": {"calculation": "cbr.sors", "scope": "certified_full_result"}},
    commands={
        "command.view.prepare": CommandSpec(MethodRef(
            "stratbox.domains.russia.cbr.calculations.sors.products:view_prepare"), parameters=parameter_contracts(('request',)), direct_errors=CALCULATIONS_SORS_PRODUCTS_VIEW_PREPARE),
        "command.product.render": CommandSpec(MethodRef(
            "stratbox.domains.russia.cbr.calculations.sors.products:product_render"), direct_errors=CALCULATIONS_SORS_PRODUCTS_PRODUCT_RENDER),
        "command.value.encode": CommandSpec(MethodRef(
            "stratbox.domains.russia.cbr.calculations.sors.serialization:value_encode"), parameters=parameter_contracts(('max_bytes', 'max_cells')), direct_errors=CALCULATIONS_SORS_SERIALIZATION_VALUE_ENCODE),
        "command.value.decode": CommandSpec(MethodRef(
            "stratbox.domains.russia.cbr.calculations.sors.serialization:value_decode"), parameters=parameter_contracts(('max_bytes', 'max_cells', 'max_materialized_bytes')), direct_errors=CALCULATIONS_SORS_SERIALIZATION_VALUE_DECODE),
    },
), scientific_scope='Representations of explicitly qualified selected input; display does not establish source truth.', limitations=('Exact selected members and qualification are required before publication.', 'Presentation does not establish source completeness or scientific validity.'))
