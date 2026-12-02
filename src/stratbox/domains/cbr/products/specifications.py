"""Static content choices for separately prepared and rendered CBR products."""
from stratbox.domains.cbr._error_contracts import PRODUCTS_ACTIONS_FORMS_PREPARE, PRODUCTS_ACTIONS_PREPARE, PRODUCTS_ACTIONS_RENDER
from stratbox.actions.model.parameter_profiles import parameter_contracts
from dataclasses import dataclass
from types import MappingProxyType

from stratbox.actions.model.domains import ProductSpec, CommandSpec
from stratbox.actions.model.methods import MethodRef
from stratbox.domains.product_contracts import dataset_product_contract
from stratbox.shared.data.product_lifecycle import ProductLimits

_XLSX = 'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet'
_RENDERER = 'stratbox.domains.cbr.products.actions:render'
_SCOPE_AXES = ('selection', 'geography', 'perimeter', 'metrics', 'start', 'variant', 'source', 'form')
_INDUSTRY_TARGETS = tuple('cbr.corporate_lending.' + name for name in (
    'corp_debt_a', 'corp_debt_c', 'corp_debt_subj', 'corp_new_loans_a', 'corp_new_loans_c',
    'debt_0105a', 'fd_okved2', 'issuance_0104a', 'sme_borrowers_info', 'sme_by_activity',
    'sme_debt', 'sme_debt_activity', 'sme_debt_subj_f', 'sme_debt_subj_i',
    'sme_fd_okved2', 'sme_ie_debt_activity', 'structure_by_benchmark_interest_rate_type'))
_STATISTICAL_TARGETS = (
    *_INDUSTRY_TARGETS, 'cbr.banking_sector_structure.obs_table_20s', 'cbr.exchange_rates.exchange_rate',
    *("cbr.external_debt." + name for name in ('debt_cur-mat_new', 'debt_maturity', 'debt_new')),
    *("cbr.funding." + name for name in ('budget_all', 'dep_corp', 'dep_entrepreneur', 'dep_ind',
      'dep_ind_no_escrow', 'escrow_accounts', 'funds_all', 'funds_clients', 'funds_org')),
    *("cbr.household_finance." + name for name in ('households_bm', 'households_om')),
    *("cbr.household_lending." + name for name in ('mortgage_debt', 'mortgage_debt_ind', 'mortgage_full',
      'mortgage_ihc', 'mortgage_scpa_debt', 'mortgage_scpa_full')),
    *("cbr.monetary_statistics." + name for name in ('annex_survey_dc', 'balance_odc', 'monetary_agg',
      'survey_cb', 'survey_dc_new', 'survey_odc')),
    'cbr.project_finance.escrow', 'cbr.securities.debt_securities',
    'cbr.service_network.bank_offices', 'cbr.service_network.territorial_offices',
    *("cbr.reporting_forms.f" + name for name in ('101', '102', '123', '134', '135', '802', '803', '805')),
)


@dataclass(frozen=True, slots=True)
class Sheet:
    __semantic_type_id__ = 'domain.cbr.products.specifications.sheet'
    metric: str
    title: str
    name: str
    number_format: str = "#,##0.##########"


@dataclass(frozen=True, slots=True)
class ProductSettings:
    __semantic_type_id__ = 'domain.cbr.products.specifications.product_settings'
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

ESCROW_HISTORY = ProductSpec("cbr.escrow.history", MappingProxyType({
    "command.view.prepare": CommandSpec(MethodRef("stratbox.domains.cbr.products.actions:prepare"), ESCROW_CONTENT, parameters=parameter_contracts(('metrics', 'missing_display', 'observation_query', 'regions', 'require_complete_history')), direct_errors=PRODUCTS_ACTIONS_PREPARE),
    "command.product.render": CommandSpec(MethodRef("stratbox.domains.cbr.products.actions:render"), ESCROW_CONTENT, parameters=parameter_contracts(('format',)), direct_errors=PRODUCTS_ACTIONS_RENDER),
}), product_contract=dataset_product_contract('cbr.escrow.history',
    targets=('cbr.project_finance.escrow',), slot_policy='rolling_window', format='xlsx',
    media_type=_XLSX, renderer_id=_RENDERER, intended_use='human',
    metrics=tuple(sheet.metric for sheet in ESCROW_CONTENT.sheets),
    sheets=tuple(sheet.name for sheet in ESCROW_CONTENT.sheets), allowed_axes=_SCOPE_AXES,
    required_axes=('selection',), completeness='complete', limitations=(
        'Ten declared escrow measures must be present in the selected qualified history.',
        'Geography and history closure are limited to independently selected, accepted source scope.',)))
FORM_WORKBOOK = ProductSpec("cbr.forms.workbook", MappingProxyType({
    "command.view.prepare": CommandSpec(MethodRef("stratbox.domains.cbr.products.actions:prepare"), ProductSettings("forms"), parameters=parameter_contracts(('metrics', 'missing_display', 'observation_query', 'regions', 'require_complete_history')), direct_errors=PRODUCTS_ACTIONS_FORMS_PREPARE),
    "command.product.render": CommandSpec(MethodRef("stratbox.domains.cbr.products.actions:render"), ProductSettings("forms"), parameters=parameter_contracts(('format',)), direct_errors=PRODUCTS_ACTIONS_RENDER),
}), product_contract=dataset_product_contract('cbr.forms.workbook',
    targets=tuple('cbr.forms.f' + code + '.model' for code in ('101', '102', '123', '134', '135', '802', '803', '805')),
    slot_policy='fixed_scope', format='xlsx', media_type=_XLSX, renderer_id=_RENDERER,
    intended_use='human', qualification_kinds=('scientific_derivation',),
    allowed_types=('data.derived_dataset',), allowed_axes=_SCOPE_AXES,
    required_axes=('form', 'selection'), limitations=(
        'Only the declared financial form model and selected bank scope are represented.',
        'Reporting dates, year-to-date flows and stock periods retain their distinct meanings.',
        'Unknown historical layouts and unverified bank membership remain outside qualified completeness.',)))
INDUSTRY_WORKBOOK = ProductSpec("cbr.industries.workbook", MappingProxyType({
    "command.view.prepare": CommandSpec(MethodRef("stratbox.domains.cbr.products.actions:prepare"), ProductSettings("industries"), parameters=parameter_contracts(('metrics', 'missing_display', 'observation_query', 'regions', 'require_complete_history')), direct_errors=PRODUCTS_ACTIONS_PREPARE),
    "command.product.render": CommandSpec(MethodRef("stratbox.domains.cbr.products.actions:render"), ProductSettings("industries"), parameters=parameter_contracts(('format',)), direct_errors=PRODUCTS_ACTIONS_RENDER),
}), product_contract=dataset_product_contract('cbr.industries.workbook',
    targets=_INDUSTRY_TARGETS,
    derived_targets=('cbr.corporate_lending.debt_apk', 'cbr.corporate_lending.issuance_apk'),
    slot_policy='fixed_scope', format='xlsx', media_type=_XLSX, renderer_id=_RENDERER,
    # A selected 576-row industry retains its exact source-evidence closure
    # (6,606,390 decoded bytes in the controlled baseline), plus its View and
    # qualification proofs. Ordinary products retain the default 4 MiB limit.
    limits=ProductLimits(max_proof_bytes=32 * 1024**2),
    intended_use='human', allowed_axes=_SCOPE_AXES, required_axes=('selection',), limitations=(
        'Selected industry measures preserve debt stocks, period issuance and explicit perimeter.',
        'A source-qualified table and a scientifically derived table are distinct accepted entrances.',)))
OFFICE_TABLE = ProductSpec("cbr.offices.table", MappingProxyType({
    "command.view.prepare": CommandSpec(MethodRef("stratbox.domains.cbr.products.actions:prepare"), ProductSettings("offices"), parameters=parameter_contracts(('metrics', 'missing_display', 'observation_query', 'regions', 'require_complete_history')), direct_errors=PRODUCTS_ACTIONS_PREPARE),
    "command.product.render": CommandSpec(MethodRef("stratbox.domains.cbr.products.actions:render"), ProductSettings("offices"), parameters=parameter_contracts(('format',)), direct_errors=PRODUCTS_ACTIONS_RENDER),
}), product_contract=dataset_product_contract('cbr.offices.table',
    targets=('cbr.service_network.bank_offices', 'cbr.service_network.territorial_offices'),
    slot_policy='fixed_scope', format='xlsx', media_type=_XLSX, renderer_id=_RENDERER,
    intended_use='human', allowed_axes=_SCOPE_AXES, required_axes=('selection',), limitations=(
        'The report covers the selected office inventory and its actual capture or observation date.',
        'An observed inventory does not establish a complete historical office universe.',)))
STATISTICAL_TABLE = ProductSpec("cbr.statistics.table", MappingProxyType({
    "command.view.prepare": CommandSpec(MethodRef("stratbox.domains.cbr.products.actions:prepare"), ProductSettings("statistics"), parameters=parameter_contracts(('metrics', 'missing_display', 'observation_query', 'regions', 'require_complete_history')), direct_errors=PRODUCTS_ACTIONS_PREPARE),
    "command.product.render": CommandSpec(MethodRef("stratbox.domains.cbr.products.actions:render"), ProductSettings("statistics"), parameters=parameter_contracts(('format',)), direct_errors=PRODUCTS_ACTIONS_RENDER),
}), product_contract=dataset_product_contract('cbr.statistics.table',
    targets=_STATISTICAL_TARGETS, slot_policy='fixed_scope', format='xlsx', media_type=_XLSX,
    renderer_id=_RENDERER, intended_use='human', allowed_axes=_SCOPE_AXES,
    required_axes=('selection',), limitations=(
        'The generic report preserves the exact selected qualified statistical rows.',
        'Source measure, units, periods and perimeter remain source-specific.',)))
