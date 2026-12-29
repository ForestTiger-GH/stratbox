"""Reviewed rolling regional workbooks, reusing each series' exact statistical declaration."""
from types import MappingProxyType

from .corporate_lending.corp_debt_subj import CORP_DEBT_SUBJ_TABLE
from .corporate_lending.corp_new_loans_subj import CORP_NEW_LOANS_SUBJ_TABLE
from .corporate_lending.sme_debt_subj_f import SME_DEBT_SUBJ_F_TABLE
from .corporate_lending.sme_debt_subj_i import SME_DEBT_SUBJ_I_TABLE
from .corporate_lending.sme_new_loans_subj_f import SME_NEW_LOANS_SUBJ_F_TABLE
from .corporate_lending.sme_new_loans_subj_i import SME_NEW_LOANS_SUBJ_I_TABLE
from .funding.dep_corp import DEP_CORP_TABLE
from .funding.dep_entrepreneur import DEP_ENTREPRENEUR_TABLE
from .funding.dep_ind import DEP_IND_TABLE
from .funding.dep_ind_no_escrow import DEP_IND_NO_ESCROW_TABLE
from .funding.escrow_accounts import ESCROW_ACCOUNTS_TABLE
from .funding.funds_clients import FUNDS_CLIENTS_TABLE
from .funding.funds_org import FUNDS_ORG_TABLE
from .household_lending.mortgage_debt_ind import MORTGAGE_DEBT_IND_TABLE
from .household_lending.new_loans_ind import NEW_LOANS_IND_TABLE


FINANCIAL_TABLES = MappingProxyType({table.series_id: table for table in (
    CORP_DEBT_SUBJ_TABLE,
    CORP_NEW_LOANS_SUBJ_TABLE,
    SME_DEBT_SUBJ_F_TABLE,
    SME_DEBT_SUBJ_I_TABLE,
    SME_NEW_LOANS_SUBJ_F_TABLE,
    SME_NEW_LOANS_SUBJ_I_TABLE,
    DEP_CORP_TABLE,
    DEP_ENTREPRENEUR_TABLE,
    DEP_IND_TABLE,
    DEP_IND_NO_ESCROW_TABLE,
    ESCROW_ACCOUNTS_TABLE,
    FUNDS_CLIENTS_TABLE,
    FUNDS_ORG_TABLE,
    MORTGAGE_DEBT_IND_TABLE,
    NEW_LOANS_IND_TABLE,
)})
