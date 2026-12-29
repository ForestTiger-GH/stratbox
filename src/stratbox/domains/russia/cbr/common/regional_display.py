"""Regional indicator names, measurement units and public report destinations."""
from __future__ import annotations

from stratbox.domains.russia.cbr.common.escrow import INDICATORS
from stratbox.domains.russia.cbr.common.publications import ESCROW_INDEX, SORS_INDEX
from stratbox.shared.data.indicator import Sheet
from stratbox.shared.time.aggregation import PeriodRule

CURRENCY = (('total', 'все', 'всего'), ('rub', 'руб', 'в рублях'), ('source_fx', 'вал', 'иностранная валюта и драгоценные металлы'))
ESCROW = 'cbr.project_finance.escrow'
MONEY = 'млрд руб.'
_RUB = dict(native_unit='RUB', native_scale=10**6, output_scale=10**9)
COUNT = 'ед.'
CORP = 'cbr.corporate_lending.'
RETAIL = 'cbr.household_lending.'
CBR = 'Банк России'


PERIODS = {
    'monthly': ('мес', 'месяц'),
    'quarterly': ('кв', 'квартал'),
    'annual': ('год', 'год'),
}

_CREDIT = {
    'corp': ('ЮЛИП', 'Кредиты юридическим лицам и индивидуальным предпринимателям', CORP+'corp_debt_subj', CORP+'corp_new_loans_subj'),
    # The publisher puts overall household debt in its Mortgage directory.
    'households': ('ФЛ', 'Кредиты физическим лицам', RETAIL+'mortgage_debt_ind', RETAIL+'new_loans_ind'),
    'apk': ('АПК', 'Кредиты агропромышленному комплексу', CORP+'debt_0105a', CORP+'issuance_0104a'),
    'sme': ('МСП', 'Кредиты субъектам малого и среднего предпринимательства', CORP+'sme_debt_subj_f', CORP+'sme_new_loans_subj_f'),
    'sme_ip': ('МСП-ИП', 'Кредиты индивидуальным предпринимателям в составе МСП', CORP+'sme_debt_subj_i', CORP+'sme_new_loans_subj_i'),
}


def lending(groups, role):
    short, period = PERIODS[role]
    for key in groups:
        label, name, debt, flow = _CREDIT[key]
        for measure, slug, title, target, rule in (
            ('debt', f'Кр_{label}_долг', 'задолженность', debt, PeriodRule.END),
            ('overdue', f'Кр_{label}_проср', 'просроченная задолженность', debt, PeriodRule.END),
            ('issued', f'Выд_{label}_{short}', f'выдано за {period}', flow, PeriodRule.SUM),
        ):
            for cur, suffix, unit in CURRENCY:
                yield Sheet(f'credit.{key}.{measure}.{cur}', f'{slug}_{suffix}',
                            f'{name} · {title} · {unit}', MONEY, CBR, (target,), rule, SORS_INDEX, **_RUB)


def funding():
    for metric, name, title in (
        ('funds_clients', 'СрКлиентов', 'Средства клиентов'),
        ('funds_org', 'СчетаОрг', 'Средства на счетах организаций'),
        ('dep_corp', 'ДепЮЛ', 'Депозиты юридических лиц без ИП'),
        ('dep_entrepreneur', 'СредстваИП', 'Средства индивидуальных предпринимателей'),
        ('dep_ind', 'ФЛСЭскроу', 'Средства физических лиц с эскроу'),
        ('dep_ind_no_escrow', 'ФЛБезЭскроу', 'Средства физических лиц без эскроу'),
        ('escrow_accounts', 'Эскроу', 'Счета эскроу'),
    ):
        for cur, suffix, group in CURRENCY:
            if metric == 'escrow_accounts' and cur != 'rub':
                continue
            yield Sheet(f'funding.{metric}.{cur}', f'{name}_{suffix}', f'{title} · {group}',
                        MONEY, CBR, ('cbr.funding.'+metric,), report=SORS_INDEX, **_RUB)


def _quantity(key):
    source = INDICATORS[key]
    return dict(native_unit=source.unit, native_scale=int(source.scale),
                output_scale=10**9 if source.unit == 'RUB' else 1)


def project_finance(role):
    short, period = PERIODS[role]
    for key, name, title, unit in (
        ('active_credit_contracts_count', 'Договоры', 'Действующие кредитные договоры', COUNT),
        ('active_credit_contracts_amount_mln_rub', 'СуммаДоговоров', 'Сумма действующих договоров', MONEY),
        ('debt_mln_rub', 'Долг', 'Задолженность', MONEY),
        ('escrow_accounts_count', 'Счета', 'Счета эскроу', COUNT),
        ('escrow_accounts_with_balance_count', 'СчетаСОстатком', 'Счета эскроу с остатками', COUNT),
        ('escrow_balance_mln_rub', 'ОстатокЭскроу', 'Остатки на счетах эскроу', MONEY),
        ('weighted_rate_federal_district_percent', 'СтавкаВзвФО', 'Средневзвешенная ставка по ФО на конец периода', '%'),
        ('average_rate_federal_district_percent', 'СтавкаСредФО', 'Средняя ставка по ФО на конец периода', '%'),
    ):
        yield Sheet('project_finance.'+key, 'ПФ_'+name, 'Проектное финансирование · '+title, unit,
                    CBR, (ESCROW,), report=ESCROW_INDEX, **_quantity(key))
    for key, name, title, unit in (
        ('revealed_escrow_accounts_count', 'РаскрытоСчетов', 'Раскрытые счета', COUNT),
        ('revealed_escrow_amount_mln_rub', 'Перечислено', 'Перечислено с раскрытых счетов', MONEY),
    ):
        yield Sheet('project_finance.'+key, f'ПФ_{name}_{short}', f'Проектное финансирование · {title} за {period}', unit,
                    CBR, (ESCROW,), PeriodRule.SUM, ESCROW_INDEX, **_quantity(key))
