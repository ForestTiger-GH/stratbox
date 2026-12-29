"""minfin / calculations / fund / changes."""
from stratbox.domains.lifecycle import author_calculation
from stratbox.actions.model.domains import CalculationSpec, CommandSpec
from stratbox.actions.model.methods import MethodRef


_CHANGE = {"semantic_profile": "scientific", "mode": "absolute", "required_measure_kind": "stock", "calendar_lag_months": 1}


FUND_CHANGES = author_calculation(CalculationSpec("minfin.nwf.changes", commands={
    'command.calculate.change': CommandSpec(MethodRef('stratbox.core.commands.calculations:calculate_change'), _CHANGE)},
    semantics={"required_measure_kind": "stock", "same_asset_perimeter": True},
    settings=_CHANGE), scientific_scope='Net changes of comparable fund asset stocks with one valuation basis and asset perimeter.', limitations=('Stock changes do not directly measure purchases, sales or cash flows.', 'Currency, valuation and methodological differences require separate evidence.'), mode='scientific')
