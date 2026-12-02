"""Finite direct declarations; catalog assembly performs no discovery."""
from stratbox.domains.fns.calculations.stock_change import STOCK_CHANGE
from stratbox.domains.fns.calculations.stock_share import STOCK_SHARE

CALCULATIONS = (
    STOCK_CHANGE,
    STOCK_SHARE,
)
