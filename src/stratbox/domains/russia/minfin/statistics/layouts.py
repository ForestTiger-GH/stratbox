"""Reviewed line identities, including different meanings at identical addresses."""
from decimal import Decimal
import re

from stratbox.domains.russia.minfin.common.semantics import RowRule


def normalized(label):
    """Match complete labels. Preserve original spelling for native data."""
    text = " ".join(label.split()).casefold().replace("ё", "е")
    return re.sub(r"[\s:*⁰¹²³⁴⁵⁶⁷⁸⁹]+$", "", text)


_EXPENSE = (
    ('2', 'expenditure', 'Расходы, всего'),
    ('2.1', 'public_services', 'Общегосударственные вопросы'),
    ('2.2', 'defence', 'Национальная оборона'),
    ('2.3', 'security', 'Национальная безопасность и правоохранительная деятельность'),
    ('2.4', 'economy', 'Национальная экономика'),
    ('2.5', 'housing', 'Жилищно-коммунальное хозяйство'),
    ('2.6', 'environment', 'Охрана окружающей среды'),
    ('2.7', 'education', 'Образование'),
    ('2.8', 'culture', 'Культура, кинематография'),
    ('2.9', 'health', 'Здравоохранение'),
    ('2.10', 'social_policy', 'Социальная политика'),
    ('2.11', 'sport', 'Физическая культура и спорт'),
    ('2.12', 'media', 'Средства массовой информации'),
    ('2.13', 'debt_service', 'Обслуживание государственного и муниципального долга'),
)

_FEDERAL = (
    ('1', 'revenue', 'Доходы, всего'),
    ('1.1', 'oil_gas', 'Нефтегазовые доходы'),
    ('1.2', 'non_oil', 'Ненефтегазовые доходы'),
    ('1.2.1', 'domestic', 'Связанные с внутренним производством'),
    ('1.2.1.1', 'domestic_vat', 'НДС (внутренний)'),
    ('1.2.1.2', 'domestic_excise', 'Акцизы'),
    ('1.2.1.3', 'profit_tax', 'Налог на прибыль'),
    ('1.2.1.4', 'personal_income_tax', 'Налог на доходы физических лиц'),
    ('1.2.2', 'imports', 'Связанные с импортом'),
    ('1.2.2.1', 'import_vat', 'НДС на ввозимые товары'),
    ('1.2.2.2', 'import_excise', 'Акцизы на ввозимые товары'),
    ('1.2.2.3', 'import_duties', 'Ввозные пошлины'),
    ('1.2.3', 'other_revenue', 'Прочие'),
    *_EXPENSE,
    ('2.14', 'general_transfers', 'Межбюджетные трансферты общего характера бюджетам бюджетной системы Российской Федерации'),
    ('3', 'balance', 'Дефицит (-)/Профицит (+)'),
    ('3.1', 'non_oil_balance', 'Ненефтегазовый дефицит'),
    ('4', 'financing', 'Источники финансирования дефицита федерального бюджета - всего'),
    ('4.1', 'domestic_financing', 'Источники внутреннего финансирования дефицита'),
    ('4.1.1', 'domestic_ex_balances', 'Источники внутреннего финансирования дефицита (без учета изменения остатков на счетах)'),
    ('4.1.2', 'domestic_debt_net', 'Сальдо внутреннего долга'),
    ('4.1.2.1', 'domestic_borrowing', 'привлечение'),
    ('4.1.2.2', 'domestic_redemption', 'погашение государственного внутреннего долга'),
    ('4.1.3', 'budget_loans', 'Бюджетные кредиты'),
    ('4.1.3.1', 'budget_loans_issued', 'предоставление'),
    ('4.1.3.2', 'budget_loans_repaid', 'возврат'),
    ('4.1.4', 'disposals', 'Поступления от продажи акций и земельных участков, находящихся в государственной собственности'),
    ('4.1.5', 'exchange_effect', 'Курсовая разница'),
    ('4.1.6', 'balances', 'Изменение остатков на счетах'),
    ('4.1.7', 'other_domestic', 'Прочее'),
    ('4.2', 'external_financing', 'Источники внешнего финансирования дефицита'),
    ('4.2.1', 'external_borrowing', 'Привлечение кредитов и размещение ценных бумаг'),
    ('4.2.2', 'external_redemption', 'Погашение внешнего долга'),
    ('4.2.3', 'other_external', 'Другие источники внешнего финансирования'),
)

_CONSOLIDATED = (
    ('1', 'revenue', 'Доходы, всего'),
    ('1.1', 'oil_gas', 'Нефтегазовые доходы'),
    ('1.2', 'non_oil', 'Ненефтегазовые доходы'),
    ('1.2.1', 'vat', 'НДС'),
    ('1.2.2', 'excise', 'Акцизы'),
    ('1.2.3', 'profit_tax', 'Налог на прибыль'),
    ('1.2.4', 'personal_income_tax', 'Налог на доходы физических лиц'),
    ('1.2.5', 'import_duties', 'Ввозные пошлины'),
    ('1.2.6', 'social_contributions', 'Страховые взносы на обязательное социальное страхование'),
    ('1.2.7', 'other_revenue', 'Прочие'),
    *_EXPENSE,
    ('2.14', 'general_transfers', 'Межбюджетные трансферты общего характера бюджетам субъектов Российской Федерации и муниципальных образований'),
    ('3', 'balance', 'Дефицит (-)/Профицит (+)'),
    ('3.1', 'non_oil_balance', 'Ненефтегазовый дефицит'),
    ('4', 'unallocated_tax_account', 'Остаток нераспределенных средств на ЕНС'),
)

_SUBJECTS = (
    ('1', 'revenue', 'Доходы, всего'),
    ('1.1', 'transfers_received', 'Безвозмездные поступления от других бюджетов бюджетной системы Российской Федерации'),
    ('1.2', 'own_revenue', 'Собственные доходы (стр.(1) - стр.(1.1.))'),
    ('1.2.1', 'profit_tax', 'Налог на прибыль'),
    ('1.2.2', 'personal_income_tax', 'Налог на доходы физических лиц'),
    ('1.2.3', 'other_revenue', 'Прочие'),
    *_EXPENSE,
    ('2.14', 'general_transfers', 'Межбюджетные трансферты общего характера бюджетам субъектов Российской Федерации и муниципальных образований'),
    ('3', 'balance', 'Дефицит (-)/Профицит (+)'),
    ('4', 'financing', 'Источники финансирования дефицита'),
    ('4.1', 'securities', 'Государственные (муниципальные) ценные бумаги, номинальная стоимость которых указана в валюте Российской Федерации'),
    ('4.1.1', 'securities_issued', 'привлечение'),
    ('4.1.2', 'securities_redeemed', 'погашение'),
    ('4.2', 'interbudget_loans', 'Бюджетные кредиты от других бюджетов бюджетной системы Российской Федерации'),
    ('4.2.1', 'interbudget_borrowing', 'получение'),
    ('4.2.2', 'interbudget_repayment', 'погашение'),
    ('4.3', 'bank_loans', 'Кредиты кредитных организаций в валюте Российской Федерации'),
    ('4.3.1', 'bank_borrowing', 'получение'),
    ('4.3.2', 'bank_repayment', 'погашение'),
    ('4.4', 'other_financing', 'Прочее'),
)

_FUND = (
    ('1', 'opening', 'Объем на начало периода'),
    ('1.1', 'receipts', 'Поступления'),
    ('1.1.1', 'investment_income', 'в т.ч. доходы от размещения'),
    ('1.2', 'withdrawals', 'Изъятия'),
    ('1.3', 'revaluation', 'Курсовая разница от переоценки активов в иностранной валюте и золота'),
    ('2', 'total', 'Объем на конец периода'),
    ('2.1', 'percent_gdp', 'в т.ч. в процентах к ВВП'),
    ('3.1', 'total_usd', 'Объем средств фонда на конец периода (млрд. долларов США)'),
    ('3.2', 'federal_income', 'Доходы от размещения, зачисленные в федеральный бюджет'),
    ('3.3', 'estimated_income', 'Расчетная сумма дохода от размещения на счетах в Банке России на конец периода'),
    ('4.1', 'accounts_usd', 'доллары США'),
    ('4.2', 'accounts_eur', 'евро'),
    ('4.3', 'accounts_gbp', 'фунты стерлингов'),
    ('4.4', 'accounts_jpy', 'японские иены'),
    ('4.5', 'accounts_cny', 'китайские юани'),
    ('4.6', 'accounts_gold', 'золото в обезличенной форме'),
    ('4.7', 'accounts_rub', 'рубли'),
    ('5', 'other_assets', 'Размещено в иные разрешенные активы на конец периода'),
    ('5.1', 'other_assets_rub', 'рубли'),
    ('5.2', 'other_assets_fx', 'иностранная валюта'),
)

_FAMILIES = {
    'minfin.fedbud': _FEDERAL, 'minfin.conbud': _CONSOLIDATED, 'minfin.subbud': _SUBJECTS,
}
_OLD = {
    '2.8': ('culture_media', 'Культура, кинематография и средства массовой информации'),
    '2.9': ('health_sport', 'Здравоохранение и спорт'),
    '2.14': ('transfers_legacy', 'Межбюджетные трансферты'),
}
_FUND_UNIT = {
    '2.1': 'percent', '3.1': 'USD', '4.1': 'USD', '4.2': 'EUR', '4.3': 'GBP',
    '4.4': 'JPY', '4.5': 'CNY', '4.6': 'tonne', '4.7': 'RUB',
}


def _fund():
    for code, metric, label in _FUND:
        basis = ('opening' if code == '1' else
                 'period_flow' if code in {'1.1', '1.1.1', '1.2', '1.3', '3.2'} else
                 'ratio' if code == '2.1' else 'stock')
        unit = _FUND_UNIT.get(code, 'RUB')
        yield RowRule(code, 'nwf.' + metric, label, basis, unit,
                      Decimal(1) if unit in {'percent', 'tonne'} else Decimal('1e9'))


def _budget(family, frequency):
    for code, metric, label in _FAMILIES[family]:
        if frequency == 'annual' and code in _OLD and not (family == 'minfin.conbud' and code == '2.14'):
            legacy, old_label = _OLD[code]
            yield RowRule(code, 'budget.' + legacy, old_label, 'source')
            code += '.detail'
        basis = 'stock' if metric == 'unallocated_tax_account' else 'source'
        yield RowRule(code, 'budget.' + metric, label, basis)
        if frequency == 'annual' and code == '2.1':
            yield RowRule('2.1.detail', 'budget.debt_service_included',
                          'в т.ч. обслуживание государственного и муниципального долга', 'annual')


def rules(family, frequency):
    return tuple(_fund() if family == 'minfin.nwf' else _budget(family, frequency))


def applicable(rule, year):
    """Restrict the historic subtotal and its successor in split annual rows."""
    if rule.metric in {'budget.culture_media', 'budget.health_sport', 'budget.transfers_legacy',
                       'budget.debt_service_included'}:
        return year < 2011
    return not rule.code.endswith('.detail') or year >= 2011
