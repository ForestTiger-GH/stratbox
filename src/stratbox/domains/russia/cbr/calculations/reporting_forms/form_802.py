"""cbr.forms.f802.model canonical definition."""
from stratbox.domains.russia.cbr.errors.bindings.reporting_forms import CALCULATIONS_REPORTING_FORMS_METHODS_CALCULATE
from types import MappingProxyType
from stratbox.actions.model.domains import CalculationSpec, CommandSpec
from stratbox.actions.model.methods import MethodRef
from stratbox.domains.russia.cbr.common.reporting_forms import F802_TABLE
from stratbox.domains.lifecycle import author_calculation

FORM_802 = author_calculation(CalculationSpec("cbr.forms.f802.model", MappingProxyType({
    "command.calculate.formula": CommandSpec(MethodRef("stratbox.domains.russia.cbr.calculations.reporting_forms.methods:calculate"), F802_TABLE, direct_errors=CALCULATIONS_REPORTING_FORMS_METHODS_CALCULATE),
}), input_topology="single_series", inputs={"dataset": {"source_id": 'cbr.reporting_forms.f802', "required": True}}, semantics={'measure_kind': 'stock', 'period_rule': 'reporting_date', 'subject_namespaces': ('cbr.banking_group.registration',)}), scientific_scope='Reviewed financial model for reporting form 802 with exact field, period and subject namespace.', limitations=('Source-qualified operands must match the selected form and reviewed model.', 'Historical account changes require independent comparability qualification.'), mode='scientific')
