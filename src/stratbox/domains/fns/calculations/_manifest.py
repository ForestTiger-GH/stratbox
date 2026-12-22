"""Finite direct declarations; catalog assembly performs no discovery."""
from stratbox.domains.fns.calculations.stock_change import STOCK_CHANGE
from stratbox.domains.fns.calculations.stock_share import STOCK_SHARE

from stratbox.domains.fns.calculations.register_subtotals import REGISTER_SUBTOTALS

CALCULATIONS = (
    REGISTER_SUBTOTALS,
    STOCK_CHANGE,
    STOCK_SHARE,
)
