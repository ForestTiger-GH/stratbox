"""Fund stock treatment and the reviewed same-date liquid-assets formula."""
from stratbox.actions.model.domains import CalculationSpec, CommandSpec
from stratbox.actions.model.methods import MethodRef
from stratbox.shared.data.calculations import FormulaSpec
from stratbox.shared.errors import ErrorRef

_LIQUID = FormulaSpec("total - other", {"total": "nwf.total", "other": "nwf.other_assets"},
        "nwf.liquid", "RUB")
_CHANGE = {"mode": "absolute", "required_measure_kind": "stock"}

FUND_LIQUID_ASSETS = CalculationSpec("minfin.nwf.liquid_assets", commands={
    'command.calculate.formula': CommandSpec(MethodRef('stratbox.domains.minfin.methods.calculations:liquid_assets'), _LIQUID,
        direct_errors=tuple(ErrorRef(code) for code in ('minfin.calculation.liquid_contract_required',
            'minfin.dataset.source_mismatch', 'minfin.dataset.period_basis_mismatch',
            'minfin.dataset.reviewed_unit_mismatch', 'minfin.dataset.duplicate_semantic_grain',
            'minfin.dataset.fund_balance_invalid')))},
    settings=_LIQUID,
    semantics={"required_measure_kind": "stock", "same_period_and_perimeter": True})
FUND_CHANGES = CalculationSpec("minfin.nwf.changes", commands={
    'command.calculate.change': CommandSpec(MethodRef('stratbox.core.commands.calculations:calculate_change'), _CHANGE)},
    semantics={"required_measure_kind": "stock", "same_asset_perimeter": True},
    settings=_CHANGE)
