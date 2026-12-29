"""minfin / calculations / budget / changes."""
from stratbox.domains.lifecycle import author_calculation
from stratbox.actions.model.domains import CalculationSpec, CommandSpec
from stratbox.actions.model.methods import MethodRef


_CHANGE = {"semantic_profile": "scientific", "mode": "absolute", "required_measure_kind": "flow", "same_accumulation_window": True, "calendar_lag_months": 12}


BUDGET_CHANGES = author_calculation(CalculationSpec("minfin.budget.changes", commands={
    'command.calculate.change': CommandSpec(MethodRef('stratbox.core.commands.calculations:calculate_change'), _CHANGE)},
    semantics={"same_accumulation_window": True, "same_budget_perimeter": True},
    settings=_CHANGE), scientific_scope='Comparable fiscal flow changes with the same accumulation window and budget perimeter.', limitations=('YTD values from different accumulation windows cannot be compared as equal intervals.', 'Valuation, units, definition and historical boundaries require explicit operand evidence.'), mode='scientific')
