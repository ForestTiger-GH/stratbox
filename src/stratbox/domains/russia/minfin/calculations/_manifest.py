"""Finite direct declarations; catalog assembly performs no discovery."""
from stratbox.domains.russia.minfin.calculations.fund.definition_liquid_assets import FUND_LIQUID_ASSETS
from stratbox.domains.russia.minfin.calculations.fund.changes import FUND_CHANGES
from stratbox.domains.russia.minfin.calculations.budget.ratios import BUDGET_RATIOS
from stratbox.domains.russia.minfin.calculations.budget.period_flows import BUDGET_PERIOD_FLOWS
from stratbox.domains.russia.minfin.calculations.budget.changes import BUDGET_CHANGES

CALCULATIONS = (
    FUND_LIQUID_ASSETS,
    FUND_CHANGES,
    BUDGET_RATIOS,
    BUDGET_PERIOD_FLOWS,
    BUDGET_CHANGES,
)
