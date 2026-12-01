"""Numerical treatment is separate from publisher processing."""
from stratbox.actions.model.domains import CalculationSpec, CommandSpec
from stratbox.actions.model.methods import MethodRef

_CHANGE = {"mode": "absolute", "required_measure_kind": "stock"}
_SHARE = {"zero_policy": "undefined", "multiplier": 1, "required_measure_kind": "stock"}

STOCK_CHANGE = CalculationSpec("fns.stock_change", commands={
    'command.calculate.change': CommandSpec(MethodRef('stratbox.core.commands.calculations:calculate_change'), _CHANGE)},
    semantics={"required_measure_kind": "stock", "net_change_is_not_entries_or_exits": True},
    settings=_CHANGE)
STOCK_SHARE = CalculationSpec("fns.stock_share", commands={
    'command.calculate.ratio': CommandSpec(MethodRef('stratbox.core.commands.calculations:calculate_ratio'), _SHARE)},
    semantics={"required_measure_kind": "stock", "same_period_and_perimeter": True},
    settings=_SHARE)
