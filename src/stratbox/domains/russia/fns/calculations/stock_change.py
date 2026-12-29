"""fns / calculations / stock change."""
from stratbox.domains.lifecycle import author_calculation
from stratbox.actions.model.domains import CalculationSpec, CommandSpec
from stratbox.actions.model.methods import MethodRef


_CHANGE = {"semantic_profile": "scientific", "mode": "absolute", "required_measure_kind": "stock"}


STOCK_CHANGE = author_calculation(CalculationSpec("fns.stock_change", commands={
    'command.calculate.change': CommandSpec(MethodRef('stratbox.core.commands.calculations:calculate_change'), _CHANGE)},
    semantics={"required_measure_kind": "stock", "net_change_is_not_entries_or_exits": True},
    settings=_CHANGE), scientific_scope='Net change between exact stock snapshots with comparable definitions, units and perimeter.', limitations=('Net stock change does not measure registrations, entries, exits or gross flows.', 'Missing snapshots remain unknown; economic equivalence must be established for exact operands.'), mode='scientific')
