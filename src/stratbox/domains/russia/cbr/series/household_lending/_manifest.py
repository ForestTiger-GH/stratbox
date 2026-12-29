"""Finite household lending definitions."""
from .mortgage_debt import MORTGAGE_DEBT
from .mortgage_debt_ind import MORTGAGE_DEBT_IND
from .mortgage_full import MORTGAGE_FULL
from .mortgage_ihc import MORTGAGE_IHC
from .mortgage_new_loans import MORTGAGE_NEW_LOANS
from .mortgage_quantity import MORTGAGE_QUANTITY
from .mortgage_scpa_debt import MORTGAGE_SCPA_DEBT
from .mortgage_scpa_full import MORTGAGE_SCPA_FULL
from .mortgage_scpa_new_loans import MORTGAGE_SCPA_NEW_LOANS
from .mortgage_scpa_quantity import MORTGAGE_SCPA_QUANTITY
from .new_loans_ind import NEW_LOANS_IND

SERIES = (
    MORTGAGE_DEBT,
    MORTGAGE_DEBT_IND,
    MORTGAGE_FULL,
    MORTGAGE_IHC,
    MORTGAGE_NEW_LOANS,
    MORTGAGE_QUANTITY,
    MORTGAGE_SCPA_DEBT,
    MORTGAGE_SCPA_FULL,
    MORTGAGE_SCPA_NEW_LOANS,
    MORTGAGE_SCPA_QUANTITY,
    NEW_LOANS_IND,
)
