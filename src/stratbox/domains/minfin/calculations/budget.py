"""Budget calculation eligibility and explicit numerical treatment."""
from stratbox.actions.model.domains import CalculationSpec, CommandSpec
from stratbox.actions.model.methods import MethodRef

_CHANGE = {"mode": "absolute", "required_measure_kind": "flow", "same_accumulation_window": True}
_FLOW = {"reset": "calendar_year"}
_RATIO = {"zero_policy": "undefined", "multiplier": 1}

BUDGET_CHANGES = CalculationSpec("minfin.budget.changes", commands={
    'command.calculate.change': CommandSpec(MethodRef('stratbox.core.commands.calculations:calculate_change'), _CHANGE)},
    semantics={"same_accumulation_window": True, "same_budget_perimeter": True},
    settings=_CHANGE)
BUDGET_PERIOD_FLOWS = CalculationSpec("minfin.budget.period_flows", commands={
    'command.calculate.flow': CommandSpec(MethodRef('stratbox.core.commands.calculations:calculate_flow'), _FLOW)},
    semantics={"required_measure_kind": "flow", "required_value_basis": "ytd"},
    settings=_FLOW)
BUDGET_RATIOS = CalculationSpec("minfin.budget.ratios", commands={
    'command.calculate.ratio': CommandSpec(MethodRef('stratbox.core.commands.calculations:calculate_ratio'), _RATIO)},
    semantics={"same_period_and_perimeter": True},
    settings=_RATIO)
