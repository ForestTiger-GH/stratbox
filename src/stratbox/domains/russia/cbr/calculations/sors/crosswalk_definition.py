"""cbr.sors.crosswalk canonical definition."""
from stratbox.domains.russia.cbr.errors.bindings.sors import CALCULATIONS_SORS_CROSSWALK_STAGES_BOUNDS_OPTIMIZE, CALCULATIONS_SORS_CROSSWALK_STAGES_BOUNDS_PROPAGATE, CALCULATIONS_SORS_CROSSWALK_STAGES_CONSTRAINTS_BUILD, CALCULATIONS_SORS_CROSSWALK_STAGES_FACTS_INHERIT, CALCULATIONS_SORS_CROSSWALK_STAGES_FACTS_RECONCILE, CALCULATIONS_SORS_CROSSWALK_STAGES_MODEL_COMPILE, CALCULATIONS_SORS_CROSSWALK_STAGES_MODEL_FEASIBILITY, CALCULATIONS_SORS_CROSSWALK_STAGES_MODEL_INPUTS, CALCULATIONS_SORS_CROSSWALK_STAGES_OBSERVATIONS_ASSEMBLE, CALCULATIONS_SORS_CROSSWALK_STAGES_VALUES_CERTIFY, CALCULATIONS_SORS_SERIALIZATION_VALUE_DECODE, CALCULATIONS_SORS_SERIALIZATION_VALUE_ENCODE
from stratbox.actions.model.parameter_profiles import parameter_contracts
from stratbox.actions.model.domains import CalculationSpec, CommandSpec
from stratbox.actions.model.methods import MethodRef
from stratbox.domains.lifecycle import author_calculation

SORS_CROSSWALK = author_calculation(CalculationSpec(
    id="cbr.sors.crosswalk", input_topology="coupled",
    inputs={"strict_result": {"calculation": "cbr.sors", "required": True}},
    semantics={"evidence_layer": "conditional_crosswalk", "input_scope": "full_coupled_model"},
    commands={
        "command.model.inputs": CommandSpec(MethodRef("stratbox.domains.russia.cbr.calculations.sors.crosswalk.stages:model_inputs"), parameters=parameter_contracts(('config',)), direct_errors=CALCULATIONS_SORS_CROSSWALK_STAGES_MODEL_INPUTS),
        "command.constraints.build": CommandSpec(MethodRef("stratbox.domains.russia.cbr.calculations.sors.crosswalk.stages:constraints_build"), direct_errors=CALCULATIONS_SORS_CROSSWALK_STAGES_CONSTRAINTS_BUILD),
        "command.bounds.propagate": CommandSpec(MethodRef("stratbox.domains.russia.cbr.calculations.sors.crosswalk.stages:bounds_propagate"), direct_errors=CALCULATIONS_SORS_CROSSWALK_STAGES_BOUNDS_PROPAGATE),
        "command.facts.inherit": CommandSpec(MethodRef("stratbox.domains.russia.cbr.calculations.sors.crosswalk.stages:facts_inherit"), direct_errors=CALCULATIONS_SORS_CROSSWALK_STAGES_FACTS_INHERIT),
        "command.facts.reconcile": CommandSpec(MethodRef("stratbox.domains.russia.cbr.calculations.sors.crosswalk.stages:facts_reconcile"), direct_errors=CALCULATIONS_SORS_CROSSWALK_STAGES_FACTS_RECONCILE),
        "command.model.compile": CommandSpec(MethodRef("stratbox.domains.russia.cbr.calculations.sors.crosswalk.stages:model_compile"), direct_errors=CALCULATIONS_SORS_CROSSWALK_STAGES_MODEL_COMPILE),
        "command.model.feasibility": CommandSpec(MethodRef("stratbox.domains.russia.cbr.calculations.sors.crosswalk.stages:model_feasibility"), direct_errors=CALCULATIONS_SORS_CROSSWALK_STAGES_MODEL_FEASIBILITY),
        "command.bounds.optimize": CommandSpec(MethodRef("stratbox.domains.russia.cbr.calculations.sors.crosswalk.stages:bounds_optimize"), direct_errors=CALCULATIONS_SORS_CROSSWALK_STAGES_BOUNDS_OPTIMIZE),
        "command.values.certify": CommandSpec(MethodRef("stratbox.domains.russia.cbr.calculations.sors.crosswalk.stages:values_certify"), direct_errors=CALCULATIONS_SORS_CROSSWALK_STAGES_VALUES_CERTIFY),
        "command.observations.assemble": CommandSpec(MethodRef("stratbox.domains.russia.cbr.calculations.sors.crosswalk.stages:observations_assemble"), direct_errors=CALCULATIONS_SORS_CROSSWALK_STAGES_OBSERVATIONS_ASSEMBLE),
        "command.value.encode": CommandSpec(MethodRef("stratbox.domains.russia.cbr.calculations.sors.serialization:value_encode"), parameters=parameter_contracts(('max_bytes', 'max_cells')), direct_errors=CALCULATIONS_SORS_SERIALIZATION_VALUE_ENCODE),
        "command.value.decode": CommandSpec(MethodRef("stratbox.domains.russia.cbr.calculations.sors.serialization:value_decode"), parameters=parameter_contracts(('max_bytes', 'max_cells', 'max_materialized_bytes')), direct_errors=CALCULATIONS_SORS_SERIALIZATION_VALUE_DECODE),
    },
), scientific_scope='Conditional classification crosswalk over the complete strict coupled result.', limitations=('Crosswalk assumptions do not establish unconditional exactness.', 'Selected output regions do not narrow the coupled scientific solve.'), mode='native_proof')
