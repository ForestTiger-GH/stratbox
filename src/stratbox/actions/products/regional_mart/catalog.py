"""Economic definitions for the standard regional editions. One binding can feed many sheets."""
from __future__ import annotations

from dataclasses import dataclass
from datetime import date, timedelta
from functools import lru_cache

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
PROFILES = ('ru-core', 'ru-macro', 'ru-full')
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


def _lending():
    for key, label, name, debt, flow in (
        ('corp', 'ЮЛИП', 'ЮЛ и ИП', CORP+'corp_debt_subj', CORP+'corp_new_loans_subj'),
        ('sme', 'МСП', 'МСП', CORP+'sme_debt_subj_f', CORP+'sme_new_loans_subj_f'),
        ('sme_ip', 'МСП-ИП', 'ИП в составе МСП', CORP+'sme_debt_subj_i', CORP+'sme_new_loans_subj_i'),
        ('apk', 'АПК', 'АПК', CORP+'debt_0105a', CORP+'issuance_0104a'),
        ('households', 'ФЛ', 'Физические лица', RETAIL+'mortgage_debt_ind', RETAIL+'new_loans_ind'),
    ):
        for measure, slug, title, target in (
            ('debt', f'Кр_{label}_долг', 'задолженность', debt),
            ('overdue', f'Кр_{label}_проср', 'просроченная задолженность', debt),
            ('issued', f'Выд_{label}_мес', 'выдано за месяц', flow),
            ('issued_ytd', f'Выд_{label}_сНачГода', 'выдано с начала года', flow),
        ):
            for cur, suffix, unit in CURRENCY:
                yield Sheet(f'credit.{key}.{measure}.{cur}', f'{slug}_{suffix}',
                            f'{name} · {title} · {unit}', MONEY, CBR, (target,))


def _mortgages(*, reserve=False):
    for stock in (True, False):
        for group, slug, title in (('all', 'Ипотека', 'Ипотека'), ('ddu', 'ДДУ', 'Ипотека под залог прав по ДДУ'),
                                   ('non_ddu', 'ВнеДДУ', 'Ипотека вне ДДУ')):
            for measure, name, label in (
                ('debt', slug+'_долг', 'задолженность'),
                ('overdue', slug+'_проср', 'просроченная задолженность'),
                ('claims', slug+'_права', 'приобретённые права'),
                ('debt_with_claims', slug+'_долгСПравами', 'долг с приобретёнными правами'),
                ('issued', f'Выд_{slug}_мес', 'объём выдач за месяц'),
                ('issued_ytd', f'Выд_{slug}_сНачГода', 'объём выдач с начала года'),
                ('count', f'Кол_{slug}_мес', 'количество выдач за месяц'),
                ('count_ytd', f'Кол_{slug}_сНачГода', 'количество выдач с начала года'),
            ):
                if reserve != (measure == 'count_ytd') or stock != (measure in {'debt','overdue','claims','debt_with_claims'}):
                    continue
                count = measure.startswith('count')
                kind = 'debt' if stock else 'quantity' if count else 'new_loans'
                prefixes = {'all': ('',), 'ddu': ('scpa_',), 'non_ddu': ('', 'scpa_')}[group]
                yield Sheet(f'mortgage.{group}.{measure}.total', name, f'{title} · {label} · Итого',
                            COUNT if count else MONEY, CBR,
                            tuple(RETAIL+'mortgage_'+p+kind for p in prefixes))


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


def _core():
    yield from _lending()
    yield from _mortgages()
    yield from _funding()
    for metric, name, label in (
        ('not_ceased', 'НеПрекратили', 'ЮЛ, не прекратившие деятельность'),
        ('bankruptcy_proceedings', 'ВБанкротстве', 'ЮЛ в процедурах банкротства'),
        ('ceased_bankruptcy_liquidation', 'ЛиквБанкротство', 'ЮЛ, ликвидированные в порядке банкротства · показатель формы'),
    ):
        yield Sheet('fns.1yur.all.'+metric, 'ЮЛ_'+name, label, COUNT, 'ФНС · 1-ЮР', ('fns.1yur',))
    for metric, name in (('cnt_total', 'Всего'), ('cnt_ul_total', 'ЮЛ'), ('cnt_ip_total', 'ИП')):
        yield Sheet('fns.sme.'+metric, 'МСП_'+name, 'Субъекты МСП · '+name, COUNT, 'ФНС · ЕРМСП', ('fns.sme',))
    for code, segment in (('cnt_ul_', 'ЮЛ_'), ('cnt_ip_', 'ИП_'), ('all_', '')):
        for size, name in (('micro', 'Микро'), ('mini', 'Малые'), ('normal', 'Средние')):
            yield Sheet('fns.sme.'+code+size, 'МСП_'+segment+name,
                        'МСП · '+segment.replace('_', ' · ')+name, COUNT, 'ФНС · ЕРМСП', ('fns.sme',))
    for key, slug, title in (('stationary', 'КО', 'Стационарные офисы'),
                             ('mobile', 'Мобильные', 'Мобильные офисы и ППКО'),
                             ('total_service', 'Все', 'Стационарные и мобильные офисы')):
        yield Sheet('offices.'+key, 'Офисы_'+slug, title, COUNT, CBR, (SECTOR,))
    for number, name in BANKS:
        yield Sheet('offices.bank.'+number+'.stationary', 'Офисы_'+name,
                    f'{name} · стационарные подразделения · № {number}', COUNT, CBR, (BANK,))
    yield Sheet('population.permanent', 'Население', 'Численность постоянного населения', 'чел.', 'Росстат', (POPULATION,))


def _macro():
    for key, name, title, unit in (
        ('active_credit_contracts_count', 'Договоры', 'Действующие кредитные договоры', COUNT),
        ('active_credit_contracts_amount_mln_rub', 'СуммаДоговоров', 'Сумма действующих договоров', MONEY),
        ('debt_mln_rub', 'Долг', 'Задолженность', MONEY),
        ('escrow_accounts_count', 'Счета', 'Счета эскроу', COUNT),
        ('escrow_accounts_with_balance_count', 'СчетаСОстатком', 'Счета эскроу с остатками', COUNT),
        ('escrow_balance_mln_rub', 'ОстатокЭскроу', 'Остатки на счетах эскроу', MONEY),
        ('weighted_rate_federal_district_percent', 'СтавкаВзвФО', 'Средневзвешенная ставка по ФО', '%'),
        ('average_rate_federal_district_percent', 'СтавкаСредФО', 'Средняя ставка по ФО', '%'),
        ('revealed_escrow_accounts_count', 'РаскрытоСчетов', 'Раскрытые счета за месяц', COUNT),
        ('revealed_escrow_amount_mln_rub', 'Перечислено', 'Перечислено с раскрытых счетов за месяц', MONEY),
    ):
        yield Sheet('project_finance.'+key, 'ПФ_'+name, title, unit, CBR+' · проектное финансирование', (ESCROW,))
    for key, name, base in (('mom', 'кПредМес', 'месяц к предыдущему месяцу'),
                            ('yoy', 'кГоду', 'к тому же месяцу прошлого года'),
                            ('ytd', 'сНачГода', 'с начала года к соответствующему периоду прошлого года')):
        yield Sheet('industrial_production.'+key, 'ИПП_'+name, 'Индекс промышленного производства · '+base,
                    '%', 'Росстат · СЭП', (INDUSTRY,))


@lru_cache(maxsize=3)
def sheets_for(profile='ru-core'):
    if profile not in PROFILES:
        raise ValueError('Unknown regional profile. Choose ru-core, ru-macro or ru-full.')
    sheets = tuple(_core())
    if profile != 'ru-core':
        sheets += tuple(_macro())
    if profile == 'ru-full':
        sheets += tuple(_mortgages(reserve=True))
    return sheets


def targets_for(sheets):
    return tuple(dict.fromkeys(target for sheet in sheets for target in sheet.targets))
