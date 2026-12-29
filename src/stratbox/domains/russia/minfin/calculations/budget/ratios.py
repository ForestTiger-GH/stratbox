"""minfin / calculations / budget / ratios."""
from stratbox.domains.lifecycle import author_calculation
from stratbox.actions.model.domains import CalculationSpec, CommandSpec
from stratbox.actions.model.methods import MethodRef


_RATIO = {"semantic_profile": "scientific", "zero_policy": "undefined", "multiplier": 1, "require_matched_grain": True, "same_release": True, "required_measure_kind": "flow"}


BUDGET_RATIOS = author_calculation(CalculationSpec("minfin.budget.ratios", commands={
    'command.calculate.ratio': CommandSpec(MethodRef('stratbox.core.commands.calculations:calculate_ratio'), _RATIO)},
    semantics={"same_period_and_perimeter": True},
    settings=_RATIO), scientific_scope='Explicit ratios of fiscal operands with matching measured period and budget perimeter.', limitations=('This generic ratio requires compatible valued quantities; differing units or quantity kinds require a separate authored role signature.', 'A zero denominator remains undefined; units and valuation must be checked.'), mode='scientific')
