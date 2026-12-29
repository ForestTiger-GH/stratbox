"""fns / calculations / stock share."""
from stratbox.domains.lifecycle import author_calculation
from stratbox.actions.model.domains import CalculationSpec, CommandSpec
from stratbox.actions.model.methods import MethodRef


_SHARE = {"semantic_profile": "scientific", "zero_policy": "undefined", "multiplier": 1, "required_measure_kind": "stock"}


STOCK_SHARE = author_calculation(CalculationSpec("fns.stock_share", commands={
    'command.calculate.ratio': CommandSpec(MethodRef('stratbox.core.commands.calculations:calculate_ratio'), _SHARE)},
    semantics={"required_measure_kind": "stock", "same_period_and_perimeter": True, "output_meaning": "compatible_stock_ratio", "population_inclusion": "requires_independent_evidence"},
    settings=_SHARE), scientific_scope='Dimensionless ratio of comparable stock amounts for the same date, classification and geographic perimeter.', limitations=('Interpreting the ratio as a population share requires independent inclusion evidence.', 'Zero denominators remain undefined; overlapping territorial totals require their own relation.'), mode='scientific')
