"""Static content choices for separately prepared and rendered CBR products."""
from stratbox.domains.cbr._error_contracts import PRODUCTS_ACTIONS_FORMS_PREPARE, PRODUCTS_ACTIONS_PREPARE, PRODUCTS_ACTIONS_RENDER
from stratbox.actions.model.parameter_profiles import parameter_contracts
from dataclasses import dataclass
from types import MappingProxyType

from stratbox.actions.model.domains import ProductSpec, CommandSpec
from stratbox.actions.model.methods import MethodRef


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
}))
FORM_WORKBOOK = ProductSpec("cbr.forms.workbook", MappingProxyType({
    "command.view.prepare": CommandSpec(MethodRef("stratbox.domains.cbr.products.actions:prepare"), ProductSettings("forms"), parameters=parameter_contracts(('metrics', 'missing_display', 'observation_query', 'regions', 'require_complete_history')), direct_errors=PRODUCTS_ACTIONS_FORMS_PREPARE),
    "command.product.render": CommandSpec(MethodRef("stratbox.domains.cbr.products.actions:render"), ProductSettings("forms"), parameters=parameter_contracts(('format',)), direct_errors=PRODUCTS_ACTIONS_RENDER),
}))
INDUSTRY_WORKBOOK = ProductSpec("cbr.industries.workbook", MappingProxyType({
    "command.view.prepare": CommandSpec(MethodRef("stratbox.domains.cbr.products.actions:prepare"), ProductSettings("industries"), parameters=parameter_contracts(('metrics', 'missing_display', 'observation_query', 'regions', 'require_complete_history')), direct_errors=PRODUCTS_ACTIONS_PREPARE),
    "command.product.render": CommandSpec(MethodRef("stratbox.domains.cbr.products.actions:render"), ProductSettings("industries"), parameters=parameter_contracts(('format',)), direct_errors=PRODUCTS_ACTIONS_RENDER),
}))
OFFICE_TABLE = ProductSpec("cbr.offices.table", MappingProxyType({
    "command.view.prepare": CommandSpec(MethodRef("stratbox.domains.cbr.products.actions:prepare"), ProductSettings("offices"), parameters=parameter_contracts(('metrics', 'missing_display', 'observation_query', 'regions', 'require_complete_history')), direct_errors=PRODUCTS_ACTIONS_PREPARE),
    "command.product.render": CommandSpec(MethodRef("stratbox.domains.cbr.products.actions:render"), ProductSettings("offices"), parameters=parameter_contracts(('format',)), direct_errors=PRODUCTS_ACTIONS_RENDER),
}))
STATISTICAL_TABLE = ProductSpec("cbr.statistics.table", MappingProxyType({
    "command.view.prepare": CommandSpec(MethodRef("stratbox.domains.cbr.products.actions:prepare"), ProductSettings("statistics"), parameters=parameter_contracts(('metrics', 'missing_display', 'observation_query', 'regions', 'require_complete_history')), direct_errors=PRODUCTS_ACTIONS_PREPARE),
    "command.product.render": CommandSpec(MethodRef("stratbox.domains.cbr.products.actions:render"), ProductSettings("statistics"), parameters=parameter_contracts(('format',)), direct_errors=PRODUCTS_ACTIONS_RENDER),
}))
