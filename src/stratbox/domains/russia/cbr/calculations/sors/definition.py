"""cbr.sors canonical definition."""
from stratbox.domains.russia.cbr.errors.bindings.sors import CALCULATIONS_SORS_SERIALIZATION_VALUE_DECODE, CALCULATIONS_SORS_SERIALIZATION_VALUE_ENCODE, CALCULATIONS_SORS_STAGES_BOUNDS_OPTIMIZE, CALCULATIONS_SORS_STAGES_BOUNDS_PROPAGATE, CALCULATIONS_SORS_STAGES_CONSTRAINTS_BUILD, CALCULATIONS_SORS_STAGES_FACTS_INHERIT, CALCULATIONS_SORS_STAGES_FACTS_RECONCILE, CALCULATIONS_SORS_STAGES_MODEL_COMPILE, CALCULATIONS_SORS_STAGES_MODEL_FEASIBILITY, CALCULATIONS_SORS_STAGES_MODEL_INPUTS, CALCULATIONS_SORS_STAGES_OBSERVATIONS_ASSEMBLE, CALCULATIONS_SORS_STAGES_VALUES_CERTIFY
from stratbox.actions.model.parameter_profiles import parameter_contracts
from stratbox.actions.model.domains import CalculationSpec, CommandSpec, Applicability
from stratbox.actions.model.activity import ProgressSpec
from stratbox.actions.model.methods import MethodRef
from stratbox.domains.russia.cbr.calculations.sors.inputs.dependencies import DEPENDENCIES
from stratbox.domains.lifecycle import author_calculation
from .inputs.bindings import standalone_bindings

SORS = author_calculation(CalculationSpec(
    id="cbr.sors",
    input_topology="coupled",
    settings={"primary_portfolio_scope": "CORPORATE_TOTAL", "publication_unit": "million_rubles"},
    semantics={"measure_kind": "stock", "input_scope": "full_coupled_model",
               "evidence": "publication_intervals_and_global_feasibility"},
    inputs={item.input_name: {"source_id": item.series_id, "required": item.required,
                              "purpose": item.source_role} for item in DEPENDENCIES},
    commands={
        "command.value.encode": CommandSpec(
            MethodRef("stratbox.domains.russia.cbr.calculations.sors.serialization:value_encode"),
            applicability=Applicability(), parameters=parameter_contracts(('max_bytes', 'max_cells')), direct_errors=CALCULATIONS_SORS_SERIALIZATION_VALUE_ENCODE),
        "command.value.decode": CommandSpec(
            MethodRef("stratbox.domains.russia.cbr.calculations.sors.serialization:value_decode"),
            applicability=Applicability(), parameters=parameter_contracts(('max_bytes', 'max_cells', 'max_materialized_bytes')), direct_errors=CALCULATIONS_SORS_SERIALIZATION_VALUE_DECODE),
        "command.model.inputs": CommandSpec(
            MethodRef("stratbox.domains.russia.cbr.calculations.sors.stages:model_inputs"),
            settings={"source_meanings": standalone_bindings()},
            applicability=Applicability(), parameters=parameter_contracts(('config',)), direct_errors=CALCULATIONS_SORS_STAGES_MODEL_INPUTS),
        "command.constraints.build": CommandSpec(
            MethodRef("stratbox.domains.russia.cbr.calculations.sors.stages:constraints_build",
                      progress=ProgressSpec((('quantity_graph', 'quantities'),
                                             ('publication_graph', 'partitions'),
                                             ('constraints', 'constraints')))),
            applicability=Applicability(), direct_errors=CALCULATIONS_SORS_STAGES_CONSTRAINTS_BUILD),
        "command.bounds.propagate": CommandSpec(
            MethodRef("stratbox.domains.russia.cbr.calculations.sors.stages:bounds_propagate",
                      progress=ProgressSpec((('propagation', 'passes'),))),
            applicability=Applicability(), direct_errors=CALCULATIONS_SORS_STAGES_BOUNDS_PROPAGATE),
        "command.facts.inherit": CommandSpec(
            MethodRef("stratbox.domains.russia.cbr.calculations.sors.stages:facts_inherit"),
            applicability=Applicability(), direct_errors=CALCULATIONS_SORS_STAGES_FACTS_INHERIT),
        "command.facts.reconcile": CommandSpec(
            MethodRef("stratbox.domains.russia.cbr.calculations.sors.stages:facts_reconcile"),
            applicability=Applicability(), direct_errors=CALCULATIONS_SORS_STAGES_FACTS_RECONCILE),
        "command.model.compile": CommandSpec(
            MethodRef("stratbox.domains.russia.cbr.calculations.sors.stages:model_compile",
                      progress=ProgressSpec((('strict_variables', 'quantities'),
                                             ('strict_publications', 'publication_rows'),
                                             ('strict_region_metrics', 'metric_rows'),
                                             ('strict_dominance', 'relations'),
                                             ('strict_matrix', 'matrices'),
                                             ('strict_targets', 'targets')))),
            applicability=Applicability(), direct_errors=CALCULATIONS_SORS_STAGES_MODEL_COMPILE),
        "command.model.feasibility": CommandSpec(
            MethodRef("stratbox.domains.russia.cbr.calculations.sors.stages:model_feasibility",
                      progress=ProgressSpec((('solver_feasibility', 'calls'),))),
            applicability=Applicability(), direct_errors=CALCULATIONS_SORS_STAGES_MODEL_FEASIBILITY),
        "command.bounds.optimize": CommandSpec(
            MethodRef("stratbox.domains.russia.cbr.calculations.sors.stages:bounds_optimize",
                      progress=ProgressSpec((('optimization', 'targets'),))),
            applicability=Applicability(), direct_errors=CALCULATIONS_SORS_STAGES_BOUNDS_OPTIMIZE),
        "command.values.certify": CommandSpec(
            MethodRef("stratbox.domains.russia.cbr.calculations.sors.stages:values_certify"),
            applicability=Applicability(), direct_errors=CALCULATIONS_SORS_STAGES_VALUES_CERTIFY),
        "command.observations.assemble": CommandSpec(
            MethodRef("stratbox.domains.russia.cbr.calculations.sors.stages:observations_assemble"),
            applicability=Applicability(), direct_errors=CALCULATIONS_SORS_STAGES_OBSERVATIONS_ASSEMBLE),
    },
), scientific_scope='Strict coupled reconstruction from publication intervals and independently certified global feasibility.', limitations=('Full coupled source input and certified feasibility are required.', 'Exact, conditional, interval and estimated values retain distinct proof tiers.'), mode='native_proof')
