"""minfin / calculations / fund / definition liquid assets."""
from stratbox.domains.lifecycle import author_calculation
from stratbox.actions.model.domains import CalculationSpec, CommandSpec
from stratbox.actions.model.methods import MethodRef
from stratbox.shared.data.calculations import FormulaSpec
from stratbox.shared.errors import ErrorRef


_LIQUID = FormulaSpec("total - other", {"total": "nwf.total", "other": "nwf.other_assets"},
        "nwf.liquid", "RUB", semantic_profile="scientific")


FUND_LIQUID_ASSETS = author_calculation(CalculationSpec("minfin.nwf.liquid_assets", commands={
    'command.calculate.formula': CommandSpec(MethodRef('stratbox.domains.russia.minfin.calculations.fund.liquid_assets:liquid_assets'), _LIQUID,
        direct_errors=tuple(ErrorRef(code) for code in ('minfin.calculation.liquid_contract_required',
            'minfin.dataset.source_mismatch', 'minfin.dataset.period_basis_mismatch',
            'minfin.dataset.reviewed_unit_mismatch', 'minfin.dataset.duplicate_semantic_grain',
            'minfin.dataset.fund_balance_invalid')))},
    settings=_LIQUID,
    semantics={"required_measure_kind": "stock", "same_period_and_perimeter": True}), scientific_scope='Reviewed same-date National Wealth Fund total assets minus other assets with exact RUB valuation and perimeter.', limitations=('Only the reviewed fund closing-balance rows are supported.', 'Scientific acceptance requires qualified exact source operands and the reviewed formula contract.'), mode='scientific')
