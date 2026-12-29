"""cbr.forms.f803.model canonical definition."""
from stratbox.domains.russia.cbr.errors.bindings.reporting_forms import CALCULATIONS_REPORTING_FORMS_METHODS_CALCULATE
from types import MappingProxyType
from stratbox.actions.model.domains import CalculationSpec, CommandSpec
from stratbox.actions.model.methods import MethodRef
from stratbox.domains.russia.cbr.common.reporting_forms import F803_TABLE
from stratbox.domains.lifecycle import author_calculation

FORM_803 = author_calculation(CalculationSpec("cbr.forms.f803.model", MappingProxyType({
    "command.calculate.formula": CommandSpec(MethodRef("stratbox.domains.russia.cbr.calculations.reporting_forms.methods:calculate"), F803_TABLE, direct_errors=CALCULATIONS_REPORTING_FORMS_METHODS_CALCULATE),
}), input_topology="single_series", inputs={"dataset": {"source_id": 'cbr.reporting_forms.f803', "required": True}}, semantics=MappingProxyType({"readiness": "requires_publisher_financial_model", "available": "published_field_observations"})), scientific_scope='Published fields are preserved; an independently reviewed financial model is required.', limitations=('No publisher financial model has been qualified for this form.', 'A published-field route does not constitute a financial-model calculation.'), mode='unsupported')
