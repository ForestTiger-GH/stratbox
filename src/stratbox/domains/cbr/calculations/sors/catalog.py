"""Static coupled SORS model; standard definitions own all executable graphs."""
from stratbox.domains.cbr._error_contracts import CALCULATIONS_SORS_CROSSWALK_STAGES_BOUNDS_OPTIMIZE, CALCULATIONS_SORS_CROSSWALK_STAGES_BOUNDS_PROPAGATE, CALCULATIONS_SORS_CROSSWALK_STAGES_CONSTRAINTS_BUILD, CALCULATIONS_SORS_CROSSWALK_STAGES_FACTS_INHERIT, CALCULATIONS_SORS_CROSSWALK_STAGES_FACTS_RECONCILE, CALCULATIONS_SORS_CROSSWALK_STAGES_MODEL_COMPILE, CALCULATIONS_SORS_CROSSWALK_STAGES_MODEL_FEASIBILITY, CALCULATIONS_SORS_CROSSWALK_STAGES_MODEL_INPUTS, CALCULATIONS_SORS_CROSSWALK_STAGES_OBSERVATIONS_ASSEMBLE, CALCULATIONS_SORS_CROSSWALK_STAGES_VALUES_CERTIFY, CALCULATIONS_SORS_PRODUCTS_PRODUCT_RENDER, CALCULATIONS_SORS_PRODUCTS_VIEW_PREPARE, CALCULATIONS_SORS_SERIALIZATION_VALUE_DECODE, CALCULATIONS_SORS_SERIALIZATION_VALUE_ENCODE, CALCULATIONS_SORS_STAGES_BOUNDS_OPTIMIZE, CALCULATIONS_SORS_STAGES_BOUNDS_PROPAGATE, CALCULATIONS_SORS_STAGES_CONSTRAINTS_BUILD, CALCULATIONS_SORS_STAGES_FACTS_INHERIT, CALCULATIONS_SORS_STAGES_FACTS_RECONCILE, CALCULATIONS_SORS_STAGES_MODEL_COMPILE, CALCULATIONS_SORS_STAGES_MODEL_FEASIBILITY, CALCULATIONS_SORS_STAGES_MODEL_INPUTS, CALCULATIONS_SORS_STAGES_OBSERVATIONS_ASSEMBLE, CALCULATIONS_SORS_STAGES_VALUES_CERTIFY
from stratbox.actions.model.parameter_profiles import parameter_contracts
from stratbox.actions.model.domains import CalculationSpec, CommandSpec, Applicability, ProductSpec
from stratbox.actions.model.methods import MethodRef
from stratbox.domains.cbr.calculations.sors.inputs.dependencies import DEPENDENCIES


SORS = CalculationSpec(
    id="cbr.sors",
    input_topology="coupled",
    settings={"primary_portfolio_scope": "CORPORATE_TOTAL", "publication_unit": "million_rubles"},
    semantics={"measure_kind": "stock", "input_scope": "full_coupled_model",
               "evidence": "publication_intervals_and_global_feasibility"},
    inputs={item.input_name: {"source_id": item.series_id, "required": item.required,
                              "purpose": item.source_role} for item in DEPENDENCIES},
    commands={
        "command.value.encode": CommandSpec(
            MethodRef("stratbox.domains.cbr.calculations.sors.serialization:value_encode"),
            applicability=Applicability(), parameters=parameter_contracts(('max_bytes', 'max_cells')), direct_errors=CALCULATIONS_SORS_SERIALIZATION_VALUE_ENCODE),
        "command.value.decode": CommandSpec(
            MethodRef("stratbox.domains.cbr.calculations.sors.serialization:value_decode"),
            applicability=Applicability(), parameters=parameter_contracts(('max_bytes', 'max_cells', 'max_materialized_bytes')), direct_errors=CALCULATIONS_SORS_SERIALIZATION_VALUE_DECODE),
        "command.model.inputs": CommandSpec(
            MethodRef("stratbox.domains.cbr.calculations.sors.stages:model_inputs"),
            applicability=Applicability(), parameters=parameter_contracts(('config',)), direct_errors=CALCULATIONS_SORS_STAGES_MODEL_INPUTS),
        "command.constraints.build": CommandSpec(
            MethodRef("stratbox.domains.cbr.calculations.sors.stages:constraints_build"),
            applicability=Applicability(), direct_errors=CALCULATIONS_SORS_STAGES_CONSTRAINTS_BUILD),
        "command.bounds.propagate": CommandSpec(
            MethodRef("stratbox.domains.cbr.calculations.sors.stages:bounds_propagate"),
            applicability=Applicability(), direct_errors=CALCULATIONS_SORS_STAGES_BOUNDS_PROPAGATE),
        "command.facts.inherit": CommandSpec(
            MethodRef("stratbox.domains.cbr.calculations.sors.stages:facts_inherit"),
            applicability=Applicability(), direct_errors=CALCULATIONS_SORS_STAGES_FACTS_INHERIT),
        "command.facts.reconcile": CommandSpec(
            MethodRef("stratbox.domains.cbr.calculations.sors.stages:facts_reconcile"),
            applicability=Applicability(), direct_errors=CALCULATIONS_SORS_STAGES_FACTS_RECONCILE),
        "command.model.compile": CommandSpec(
            MethodRef("stratbox.domains.cbr.calculations.sors.stages:model_compile"),
            applicability=Applicability(), direct_errors=CALCULATIONS_SORS_STAGES_MODEL_COMPILE),
        "command.model.feasibility": CommandSpec(
            MethodRef("stratbox.domains.cbr.calculations.sors.stages:model_feasibility"),
            applicability=Applicability(), direct_errors=CALCULATIONS_SORS_STAGES_MODEL_FEASIBILITY),
        "command.bounds.optimize": CommandSpec(
            MethodRef("stratbox.domains.cbr.calculations.sors.stages:bounds_optimize"),
            applicability=Applicability(), direct_errors=CALCULATIONS_SORS_STAGES_BOUNDS_OPTIMIZE),
        "command.values.certify": CommandSpec(
            MethodRef("stratbox.domains.cbr.calculations.sors.stages:values_certify"),
            applicability=Applicability(), direct_errors=CALCULATIONS_SORS_STAGES_VALUES_CERTIFY),
        "command.observations.assemble": CommandSpec(
            MethodRef("stratbox.domains.cbr.calculations.sors.stages:observations_assemble"),
            applicability=Applicability(), direct_errors=CALCULATIONS_SORS_STAGES_OBSERVATIONS_ASSEMBLE),
    },
)


from stratbox.domains.product_contracts import dataset_product_contract

SORS_WORKBOOK = ProductSpec(
    id="cbr.sors.workbook",
    product_contract=dataset_product_contract('cbr.sors.workbook', targets=('cbr.sors',),
        slot_policy='fixed_scope', format='xlsx',
        media_type='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet',
        renderer_id='stratbox.domains.cbr.calculations.sors.products:product_render',
        intended_use='human', allowed_axes=('selection', 'portfolio', 'regions', 'classes'),
        required_axes=('selection',), qualification_kinds=('scientific_derivation',),
        allowed_types=('data.derived_dataset',),
        producer_ids=('stratbox.domains.cbr.calculations.sors.stages:observations_assemble',),
        native_type_id='domain.cbr.calculations.sors.results.sors_restoration_result',
        required_semantics=(('input_topology', 'coupled'), ('measure_kind', 'stock'), ('unit', 'million_rubles')),
        completeness='complete', limitations=(
            'Managed publication requires the exact certified full coupled SORS result and native proof grids.',
            'Published, derived, latent and conditionally reconstructed quantities retain their evidence tiers.',
            'A view selection never creates scientific completeness outside the qualified full result.')),
    inputs={"dataset": {"calculation": "cbr.sors", "scope": "certified_full_result"}},
    commands={
        "command.view.prepare": CommandSpec(MethodRef(
            "stratbox.domains.cbr.calculations.sors.products:view_prepare"), parameters=parameter_contracts(('request',)), direct_errors=CALCULATIONS_SORS_PRODUCTS_VIEW_PREPARE),
        "command.product.render": CommandSpec(MethodRef(
            "stratbox.domains.cbr.calculations.sors.products:product_render"), direct_errors=CALCULATIONS_SORS_PRODUCTS_PRODUCT_RENDER),
        "command.value.encode": CommandSpec(MethodRef(
            "stratbox.domains.cbr.calculations.sors.serialization:value_encode"), parameters=parameter_contracts(('max_bytes', 'max_cells')), direct_errors=CALCULATIONS_SORS_SERIALIZATION_VALUE_ENCODE),
        "command.value.decode": CommandSpec(MethodRef(
            "stratbox.domains.cbr.calculations.sors.serialization:value_decode"), parameters=parameter_contracts(('max_bytes', 'max_cells', 'max_materialized_bytes')), direct_errors=CALCULATIONS_SORS_SERIALIZATION_VALUE_DECODE),
    },
)


SORS_CROSSWALK = CalculationSpec(
    id="cbr.sors.crosswalk", input_topology="coupled",
    inputs={"strict_result": {"calculation": "cbr.sors", "required": True}},
    semantics={"evidence_layer": "conditional_crosswalk", "input_scope": "full_coupled_model"},
    commands={
        "command.model.inputs": CommandSpec(MethodRef("stratbox.domains.cbr.calculations.sors.crosswalk.stages:model_inputs"), parameters=parameter_contracts(('config',)), direct_errors=CALCULATIONS_SORS_CROSSWALK_STAGES_MODEL_INPUTS),
        "command.constraints.build": CommandSpec(MethodRef("stratbox.domains.cbr.calculations.sors.crosswalk.stages:constraints_build"), direct_errors=CALCULATIONS_SORS_CROSSWALK_STAGES_CONSTRAINTS_BUILD),
        "command.bounds.propagate": CommandSpec(MethodRef("stratbox.domains.cbr.calculations.sors.crosswalk.stages:bounds_propagate"), direct_errors=CALCULATIONS_SORS_CROSSWALK_STAGES_BOUNDS_PROPAGATE),
        "command.facts.inherit": CommandSpec(MethodRef("stratbox.domains.cbr.calculations.sors.crosswalk.stages:facts_inherit"), direct_errors=CALCULATIONS_SORS_CROSSWALK_STAGES_FACTS_INHERIT),
        "command.facts.reconcile": CommandSpec(MethodRef("stratbox.domains.cbr.calculations.sors.crosswalk.stages:facts_reconcile"), direct_errors=CALCULATIONS_SORS_CROSSWALK_STAGES_FACTS_RECONCILE),
        "command.model.compile": CommandSpec(MethodRef("stratbox.domains.cbr.calculations.sors.crosswalk.stages:model_compile"), direct_errors=CALCULATIONS_SORS_CROSSWALK_STAGES_MODEL_COMPILE),
        "command.model.feasibility": CommandSpec(MethodRef("stratbox.domains.cbr.calculations.sors.crosswalk.stages:model_feasibility"), direct_errors=CALCULATIONS_SORS_CROSSWALK_STAGES_MODEL_FEASIBILITY),
        "command.bounds.optimize": CommandSpec(MethodRef("stratbox.domains.cbr.calculations.sors.crosswalk.stages:bounds_optimize"), direct_errors=CALCULATIONS_SORS_CROSSWALK_STAGES_BOUNDS_OPTIMIZE),
        "command.values.certify": CommandSpec(MethodRef("stratbox.domains.cbr.calculations.sors.crosswalk.stages:values_certify"), direct_errors=CALCULATIONS_SORS_CROSSWALK_STAGES_VALUES_CERTIFY),
        "command.observations.assemble": CommandSpec(MethodRef("stratbox.domains.cbr.calculations.sors.crosswalk.stages:observations_assemble"), direct_errors=CALCULATIONS_SORS_CROSSWALK_STAGES_OBSERVATIONS_ASSEMBLE),
        "command.value.encode": CommandSpec(MethodRef("stratbox.domains.cbr.calculations.sors.serialization:value_encode"), parameters=parameter_contracts(('max_bytes', 'max_cells')), direct_errors=CALCULATIONS_SORS_SERIALIZATION_VALUE_ENCODE),
        "command.value.decode": CommandSpec(MethodRef("stratbox.domains.cbr.calculations.sors.serialization:value_decode"), parameters=parameter_contracts(('max_bytes', 'max_cells', 'max_materialized_bytes')), direct_errors=CALCULATIONS_SORS_SERIALIZATION_VALUE_DECODE),
    },
)
