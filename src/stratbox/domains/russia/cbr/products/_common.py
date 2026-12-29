"""Shared product presentation contracts and content axes."""
from stratbox.domains.russia.cbr.errors.bindings.reporting_forms import METHODS_VIEWS_PRODUCTS_FORMS_PREPARE
from stratbox.domains.russia.cbr.errors.bindings.products import METHODS_VIEWS_PRODUCTS_PREPARE, METHODS_RENDERING_PRODUCTS_RENDER
from stratbox.actions.model.parameter_profiles import parameter_contracts
from dataclasses import dataclass
from types import MappingProxyType
from stratbox.actions.model.domains import ProductSpec, CommandSpec
from stratbox.actions.model.methods import MethodRef
from stratbox.domains.product_contracts import dataset_product_contract
from stratbox.shared.data.product_lifecycle import ProductLimits

_XLSX = 'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet'

_RENDERER = 'stratbox.domains.russia.cbr.methods.rendering.products:render'

_SCOPE_AXES = ('selection', 'geography', 'perimeter', 'metrics', 'start', 'variant', 'source', 'form')

_INDUSTRY_TARGETS = tuple('cbr.corporate_lending.' + name for name in (
    'corp_debt_a', 'corp_debt_c', 'corp_debt_subj', 'corp_new_loans_a', 'corp_new_loans_c',
    'corp_new_loans_subj', 'sme_new_loans_subj_f', 'sme_new_loans_subj_i',
    'debt_0105a', 'fd_okved2', 'issuance_0104a', 'sme_borrowers_info', 'sme_by_activity',
    'sme_debt', 'sme_debt_activity', 'sme_debt_subj_f', 'sme_debt_subj_i',
    'sme_fd_okved2', 'sme_ie_debt_activity', 'structure_by_benchmark_interest_rate_type'))

_STATISTICAL_TARGETS = (
    *_INDUSTRY_TARGETS, 'cbr.banking_sector_structure.obs_table_20s', 'cbr.exchange_rates.exchange_rate',
    *("cbr.external_debt." + name for name in ('debt_cur-mat_new', 'debt_maturity', 'debt_new')),
    *("cbr.funding." + name for name in ('budget_all', 'dep_corp', 'dep_entrepreneur', 'dep_ind',
      'dep_ind_no_escrow', 'escrow_accounts', 'funds_all', 'funds_clients', 'funds_org')),
    *("cbr.household_finance." + name for name in ('households_bm', 'households_om')),
    *("cbr.household_lending." + name for name in ('mortgage_debt', 'mortgage_debt_ind',
      'mortgage_full', 'mortgage_ihc', 'mortgage_new_loans', 'mortgage_quantity', 'mortgage_scpa_debt',
      'mortgage_scpa_full', 'mortgage_scpa_new_loans', 'mortgage_scpa_quantity', 'new_loans_ind')),
    *("cbr.monetary_statistics." + name for name in ('annex_survey_dc', 'balance_odc', 'monetary_agg',
      'survey_cb', 'survey_dc_new', 'survey_odc')),
    'cbr.project_finance.escrow', 'cbr.securities.debt_securities',
    'cbr.service_network.bank_offices', 'cbr.service_network.territorial_offices',
    *("cbr.reporting_forms.f" + name for name in ('101', '102', '123', '134', '135', '802', '803', '805')),
)

@dataclass(frozen=True, slots=True)
class Sheet:
    __semantic_type_id__ = 'domain.cbr.products._common.sheet'
    metric: str
    title: str
    name: str
    number_format: str = "#,##0.##########"

@dataclass(frozen=True, slots=True)
class ProductSettings:
    __semantic_type_id__ = 'domain.cbr.products._common.product_settings'
    kind: str
    sheets: tuple[Sheet, ...] = ()

ESCROW_CONTENT = ProductSettings("escrow", (
    Sheet("active_credit_contracts_count", "Кол-во действующих кредитных договоров", "КДКД"),
    Sheet("active_credit_contracts_amount_mln_rub", "Сумма действующих кредитных договоров, млн руб.", "СДКДМР"),
    Sheet("debt_mln_rub", "Задолженность, млн руб.", "ЗМР"),
    Sheet("escrow_accounts_count", "Кол-во счетов эскроу", "КСЭ"),
    Sheet("escrow_accounts_with_balance_count", "Кол-во счетов эскроу с остатками", "КСЭИО"),
    Sheet("escrow_balance_mln_rub", "Остатки средств на счетах эскроу, млн руб.", "ОСНСЭМР"),
    Sheet("weighted_rate_federal_district_percent", "Средневзвешенная ставка по договорам, %", "ССПКДПФО", "#,##0.00"),
    Sheet("average_rate_federal_district_percent", "Средняя ставка по договорам, %", "СПКДПФО", "#,##0.00"),
    Sheet("revealed_escrow_accounts_count", "Кол-во раскрытых счетов эскроу", "КРСЭ"),
    Sheet("revealed_escrow_amount_mln_rub", "Средства с раскрытых счетов эскроу, млн руб.", "ССПСРСЭМР"),
))
