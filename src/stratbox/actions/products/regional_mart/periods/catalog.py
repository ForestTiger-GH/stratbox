"""Economic definitions for the standard regional editions. One binding can feed many sheets."""
from __future__ import annotations

from dataclasses import dataclass
from datetime import date, timedelta
from functools import lru_cache

from stratbox.domains.fns.methods.products.requirements import LEGAL, LEGAL_METRICS, REGISTER_METRICS, SME
from stratbox.shared.time.aggregation import PeriodRule
from ..contracts import DEFAULT_PROFILE, PERIOD_PROFILES

OPENING = date(2019, 12, 31)
START = date(2020, 1, 1)
CURRENCY = (('total', 'все', 'всего'), ('rub', 'руб', 'рубли'), ('source_fx', 'вал', 'валютная группа'))
BANKS = (
    ('1481', 'Сбер'), ('1000', 'ВТБ'), ('354', 'ГПБ'), ('3251', 'ПСБ'),
    ('1326', 'Альфа'), ('2673', 'ТБанк'), ('963', 'Совком'), ('2312', 'ДОМРФ'),
    ('1978', 'МКБ'), ('3542', 'Озон'), ('3027', 'Яндекс'), ('841', 'ВБ'),
)
BANK_NUMBERS = tuple(k for k, _ in BANKS)
BANK = 'cbr.service_network.bank_offices'
SECTOR = 'cbr.service_network.territorial_offices'
ESCROW = 'cbr.project_finance.escrow'
POPULATION = 'rosstat.population_municipalities'
INDUSTRY = 'rosstat.socioeconomic_regions.industrial_production'
MONEY = 'млн руб.'
COUNT = 'ед.'
CORP = 'cbr.corporate_lending.'
RETAIL = 'cbr.household_lending.'
CBR = 'Банк России'


@dataclass(frozen=True)
class Sheet:
    metric_id: str
    name: str
    title: str
    unit: str
    source: str
    targets: tuple[str, ...]
    rule: PeriodRule = PeriodRule.END

    @property
    def sme(self):
        return self.metric_id.startswith(('credit.sme.', 'credit.sme_ip.', 'fns.sme.'))


def calendar(end: date):
    """Use actual month ends. The December comparison belongs to all three projections."""
    if type(end) is not date or end < OPENING or end.year > 2199:
        raise ValueError('The regional horizon must end between 2019-12-31 and 2199-12-31.')
    months = []
    point = OPENING
    while point <= end:
        months.append(point)
        first = point + timedelta(days=1)
        point = date(first.year + (first.month == 12), first.month % 12 + 1, 1) - timedelta(days=1)
    return {role: tuple(d for d in months if d.month % step == 0)
            for role, step in (('monthly', 1), ('quarterly', 3), ('annual', 12))}


_PERIODS = {
    'monthly': ('мес', 'месяц'),
    'quarterly': ('кв', 'квартал'),
    'annual': ('год', 'год'),
}

_CREDIT = {
    'corp': ('ЮЛИП', 'ЮЛ и ИП', CORP+'corp_debt_subj', CORP+'corp_new_loans_subj'),
    # The publisher puts overall household debt in its Mortgage directory.
    'households': ('ФЛ', 'Физические лица', RETAIL+'mortgage_debt_ind', RETAIL+'new_loans_ind'),
    'apk': ('АПК', 'АПК', CORP+'debt_0105a', CORP+'issuance_0104a'),
    'sme': ('МСП', 'МСП', CORP+'sme_debt_subj_f', CORP+'sme_new_loans_subj_f'),
    'sme_ip': ('МСП-ИП', 'ИП в составе МСП', CORP+'sme_debt_subj_i', CORP+'sme_new_loans_subj_i'),
}


def _lending(groups, role):
    short, period = _PERIODS[role]
    for key in groups:
        label, name, debt, flow = _CREDIT[key]
        for measure, slug, title, target, rule in (
            ('debt', f'Кр_{label}_долг', 'задолженность', debt, PeriodRule.END),
            ('overdue', f'Кр_{label}_проср', 'просроченная задолженность', debt, PeriodRule.END),
            ('issued', f'Выд_{label}_{short}', f'выдано за {period}', flow, PeriodRule.SUM),
        ):
            for cur, suffix, unit in CURRENCY:
                yield Sheet(f'credit.{key}.{measure}.{cur}', f'{slug}_{suffix}',
                            f'{name} · {title} · {unit}', MONEY, CBR, (target,), rule)


def _funding():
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
                        MONEY, CBR+' · привлечённые средства', ('cbr.funding.'+metric,))


def _legal():
    for metric, (name, label) in zip(LEGAL_METRICS, (
        ('НеПрекратили', 'ЮЛ, не прекратившие деятельность'),
        ('ВБанкротстве', 'ЮЛ в процедурах банкротства'),
        ('ЛиквБанкротство', 'ЮЛ, ликвидированные в порядке банкротства · показатель формы на дату'),
    ), strict=True):
        yield Sheet(metric, 'ЮЛ_'+name, label, COUNT, 'ФНС · 1-ЮР', (LEGAL,))


def _register(role):
    basis = {'monthly': '10-е число месяца', 'quarterly': '10-е число последнего месяца квартала',
             'annual': '10 декабря'}[role]
    source = 'ФНС · ЕРМСП · ' + basis
    for metric, name in zip(REGISTER_METRICS[:3], ('Всего', 'ЮЛ', 'ИП'), strict=True):
        yield Sheet(metric, 'МСП_'+name, 'Субъекты МСП · '+name, COUNT, source, (SME,))
    for metrics, segment in ((REGISTER_METRICS[9:], ''), (REGISTER_METRICS[3:6], 'ЮЛ_'),
                             (REGISTER_METRICS[6:9], 'ИП_')):
        for metric, name in zip(metrics, ('Микро', 'Малые', 'Средние'), strict=True):
            yield Sheet(metric, 'МСП_'+segment+name,
                        'МСП · '+segment.replace('_', ' · ')+name, COUNT, source, (SME,))


def _project_finance(role):
    short, period = _PERIODS[role]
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
        yield Sheet('project_finance.'+key, 'ПФ_'+name, title, unit, CBR+' · проектное финансирование', (ESCROW,))
    for key, name, title, unit in (
        ('revealed_escrow_accounts_count', 'РаскрытоСчетов', 'Раскрытые счета', COUNT),
        ('revealed_escrow_amount_mln_rub', 'Перечислено', 'Перечислено с раскрытых счетов', MONEY),
    ):
        yield Sheet('project_finance.'+key, f'ПФ_{name}_{short}', f'{title} за {period}', unit,
                    CBR+' · проектное финансирование', (ESCROW,), PeriodRule.SUM)


def _industry(role):
    if role in (None, 'monthly'):
        for key, name, base in (('mom', 'кПредМес', 'месяц к предыдущему месяцу'),
                                ('yoy', 'кГоду', 'месяц к тому же месяцу прошлого года')):
            yield Sheet('industrial_production.'+key, 'ИПП_'+name, 'Индекс промышленного производства · '+base,
                        '%', 'Росстат · СЭП', (INDUSTRY,), PeriodRule.RATIO)
    if role in (None, 'annual'):
        yield Sheet('industrial_production.ytd', 'ИПП_годКГоду',
                    'Индекс промышленного производства · январь–декабрь к январю–декабрю предыдущего года',
                    '%', 'Росстат · СЭП', (INDUSTRY,), PeriodRule.YEAR_TO_DATE)


def _catalog(profile, role):
    period = role or 'monthly'
    yield from _lending(('corp', 'households', 'apk'), period)
    yield from _funding()
    if profile in ('ru-core-escrow', 'ru-macro'):
        yield from _project_finance(period)
    yield from _legal()
    yield Sheet('population.permanent', 'Население', 'Численность постоянного населения',
                'чел.', 'Росстат · 1 января следующего года', (POPULATION,))
    if profile == 'ru-macro':
        yield from _industry(role)
    yield from _lending(('sme', 'sme_ip'), period)
    yield from _register(period)


@lru_cache(maxsize=8)
def sheets_for(profile=DEFAULT_PROFILE, role=None):
    """Return the active input union, or the exact ordered display plan for one book."""
    if profile not in PERIOD_PROFILES:
        raise ValueError('Unknown regional profile. Choose ru-core, ru-core-escrow or ru-macro.')
    if role is not None and role not in _PERIODS:
        raise ValueError('Unknown regional frequency.')
    sheets = tuple(_catalog(profile, role))
    if (len({s.metric_id for s in sheets}) != len(sheets)
            or len({s.name.casefold() for s in sheets}) != len(sheets)
            or any(not s.name or len(s.name) > 31 or set(s.name) & set(':/\\?*[]') for s in sheets)):
        raise ValueError('The regional catalog requires unique metrics and valid worksheet names.')
    return sheets


def targets_for(sheets):
    return tuple(dict.fromkeys(target for sheet in sheets for target in sheet.targets))
