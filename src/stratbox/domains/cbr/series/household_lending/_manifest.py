"""Finite household lending definitions."""
from .mortgage_debt import MORTGAGE_DEBT
from .mortgage_debt_ind import MORTGAGE_DEBT_IND
from .mortgage_full import MORTGAGE_FULL
from .mortgage_ihc import MORTGAGE_IHC
from .mortgage_scpa_debt import MORTGAGE_SCPA_DEBT
from .mortgage_scpa_full import MORTGAGE_SCPA_FULL

SERIES = (MORTGAGE_DEBT, MORTGAGE_DEBT_IND, MORTGAGE_FULL, MORTGAGE_IHC, MORTGAGE_SCPA_DEBT, MORTGAGE_SCPA_FULL,)
