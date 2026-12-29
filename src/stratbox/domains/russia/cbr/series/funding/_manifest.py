"""Finite funding definitions."""
from .budget_all import BUDGET_ALL
from .dep_corp import DEP_CORP
from .dep_entrepreneur import DEP_ENTREPRENEUR
from .dep_ind import DEP_IND
from .dep_ind_no_escrow import DEP_IND_NO_ESCROW
from .escrow_accounts import ESCROW_ACCOUNTS
from .funds_all import FUNDS_ALL
from .funds_clients import FUNDS_CLIENTS
from .funds_org import FUNDS_ORG

SERIES = (BUDGET_ALL, DEP_CORP, DEP_ENTREPRENEUR, DEP_IND, DEP_IND_NO_ESCROW, ESCROW_ACCOUNTS, FUNDS_ALL, FUNDS_CLIENTS, FUNDS_ORG,)
