"""Finite direct declarations; catalog assembly performs no discovery."""
from stratbox.domains.minfin.products.budget_overview import BUDGET_OVERVIEW
from stratbox.domains.minfin.products.fund_overview import FUND_OVERVIEW

PRODUCTS = (
    BUDGET_OVERVIEW,
    FUND_OVERVIEW,
)
