"""Finite direct declarations; catalog assembly performs no discovery."""
from stratbox.domains.russia.minfin.series.fund_shares import FUND_SHARES
from stratbox.domains.russia.minfin.series.fund_movement import FUND_MOVEMENT
from stratbox.domains.russia.minfin.series.fund_deposits import FUND_DEPOSITS
from stratbox.domains.russia.minfin.series.fund_volume import FUND_VOLUME
from stratbox.domains.russia.minfin.series.regional_budgets.annual import SUB_ANNUAL
from stratbox.domains.russia.minfin.series.regional_budgets.quarterly import SUB_QUARTERLY
from stratbox.domains.russia.minfin.series.regional_budgets.monthly import SUB_MONTHLY
from stratbox.domains.russia.minfin.series.consolidated_budget.annual import CON_ANNUAL
from stratbox.domains.russia.minfin.series.consolidated_budget.quarterly import CON_QUARTERLY
from stratbox.domains.russia.minfin.series.consolidated_budget.monthly import CON_MONTHLY
from stratbox.domains.russia.minfin.series.federal_budget.annual import FED_ANNUAL
from stratbox.domains.russia.minfin.series.federal_budget.quarterly import FED_QUARTERLY
from stratbox.domains.russia.minfin.series.federal_budget.monthly import FED_MONTHLY

SERIES = (
    FUND_SHARES,
    FUND_MOVEMENT,
    FUND_DEPOSITS,
    FUND_VOLUME,
    SUB_ANNUAL,
    SUB_QUARTERLY,
    SUB_MONTHLY,
    CON_ANNUAL,
    CON_QUARTERLY,
    CON_MONTHLY,
    FED_ANNUAL,
    FED_QUARTERLY,
    FED_MONTHLY,
)
