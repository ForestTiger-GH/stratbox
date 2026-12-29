"""minfin / calculations / budget / period flows."""
from stratbox.domains.lifecycle import author_calculation
from stratbox.actions.model.domains import CalculationSpec, CommandSpec
from stratbox.actions.model.methods import MethodRef


_FLOW = {"semantic_profile": "scientific", "reset": "calendar_year"}


BUDGET_PERIOD_FLOWS = author_calculation(CalculationSpec("minfin.budget.period_flows", commands={
    'command.calculate.flow': CommandSpec(MethodRef('stratbox.core.commands.calculations:calculate_flow'), _FLOW)},
    semantics={"required_measure_kind": "flow", "required_value_basis": "ytd"},
    settings=_FLOW), scientific_scope='Single-period fiscal flows from consecutive YTD observations within one fiscal calendar.', limitations=('A missing intermediate YTD observation leaves a multi-period gap.', 'Calendar-year resets require the first measured period and comparable definitions.'), mode='scientific')
