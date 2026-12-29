"""cbr.forms.f805.model canonical definition."""
from stratbox.domains.russia.cbr.errors.bindings.reporting_forms import CALCULATIONS_REPORTING_FORMS_METHODS_CALCULATE
from types import MappingProxyType
from stratbox.actions.model.domains import CalculationSpec, CommandSpec
from stratbox.actions.model.methods import MethodRef
from stratbox.domains.russia.cbr.common.reporting_forms import F805_TABLE
from stratbox.domains.lifecycle import author_calculation

FORM_805 = author_calculation(CalculationSpec("cbr.forms.f805.model", MappingProxyType({
    "command.calculate.formula": CommandSpec(MethodRef("stratbox.domains.russia.cbr.calculations.reporting_forms.methods:calculate"), F805_TABLE, direct_errors=CALCULATIONS_REPORTING_FORMS_METHODS_CALCULATE),
}), input_topology="single_series", inputs={"dataset": {"source_id": 'cbr.reporting_forms.f805', "required": True}}, semantics={'measure_kind': 'ratio', 'period_rule': 'reporting_date', 'subject_namespaces': ('cbr.bank.registration', 'cbr.banking_group.registration')}), scientific_scope='Reviewed financial model for reporting form 805 with exact field, period and subject namespace.', limitations=('Source-qualified operands must match the selected form and reviewed model.', 'Historical account changes require independent comparability qualification.'), mode='scientific')
