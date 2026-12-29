"""cbr.forms.f135.model canonical definition."""
from stratbox.domains.russia.cbr.errors.bindings.reporting_forms import CALCULATIONS_REPORTING_FORMS_METHODS_CALCULATE
from types import MappingProxyType
from stratbox.actions.model.domains import CalculationSpec, CommandSpec
from stratbox.actions.model.methods import MethodRef
from stratbox.domains.russia.cbr.common.reporting_forms import F135_TABLE
from stratbox.domains.lifecycle import author_calculation

FORM_135 = author_calculation(CalculationSpec("cbr.forms.f135.model", MappingProxyType({
    "command.calculate.formula": CommandSpec(MethodRef("stratbox.domains.russia.cbr.calculations.reporting_forms.methods:calculate"), F135_TABLE, direct_errors=CALCULATIONS_REPORTING_FORMS_METHODS_CALCULATE),
}), input_topology="single_series", inputs={"dataset": {"source_id": 'cbr.reporting_forms.f135', "required": True}}, semantics={'measure_kind': 'ratio', 'period_rule': 'reporting_date', 'subject_namespaces': ('cbr.bank.registration',)}), scientific_scope='Reviewed financial model for reporting form 135 with exact field, period and subject namespace.', limitations=('Source-qualified operands must match the selected form and reviewed model.', 'Historical account changes require independent comparability qualification.'), mode='scientific')
