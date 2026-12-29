"""cbr.corporate_lending.debt_apk canonical definition."""
from stratbox.domains.russia.cbr.errors.bindings.statistics import CALCULATIONS_INDUSTRY_ACTIONS_CALCULATE
from stratbox.actions.model.parameter_profiles import parameter_contracts
from types import MappingProxyType
from stratbox.actions.model.domains import CalculationSpec, CommandSpec
from stratbox.actions.model.methods import MethodRef
from stratbox.domains.russia.cbr.common.contracts import FamilySettings
from stratbox.domains.lifecycle import author_calculation

DEBT_APK = author_calculation(CalculationSpec("cbr.corporate_lending.debt_apk", MappingProxyType({
    "command.calculate.formula": CommandSpec(MethodRef("stratbox.domains.russia.cbr.calculations.industry.actions:calculate"),
        FamilySettings("cbr.corporate_lending.debt_0105a", "industry_debt"), parameters=parameter_contracts(('metrics', 'member', 'use')),
        direct_errors=CALCULATIONS_INDUSTRY_ACTIONS_CALCULATE),
}), input_topology="single_series", inputs={"dataset": {"source_id": 'cbr.corporate_lending.debt_0105a', "required": True}}, semantics={"measure_kind": 'stock', "classification": "publisher_activity_categories", "derived_aggregate": "apk"}), scientific_scope='Agricultural and forestry aggregate from the declared published industry operands.', limitations=('Published aggregate and calculated industry sum remain distinct.', 'Missing component rows and non-finite numbers are rejected; missing numeric values produce partial unqualified outputs.', 'Native scientific proof requires exact reviewed publisher categories, units, periods, currency coordinates and source validation.'), mode='native_proof')
