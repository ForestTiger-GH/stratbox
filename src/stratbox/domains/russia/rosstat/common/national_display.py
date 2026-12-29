"""One stable Russian display catalogue for the native KEP intervals."""
from __future__ import annotations

from dataclasses import dataclass

from stratbox.domains.russia.rosstat.common.kep2 import KEP2_INDICATORS

TARGET = 'rosstat.short_term_indicators'


@dataclass(frozen=True)
class Indicator:
    key: str
    title: str
    source_unit: str
    divisor: int
    unit: str
    group: str
    publisher: str = 'Росстат'

    def applicable(self, role, day):
        return not (self.key.startswith('investment.') and role == 'monthly' and day.year >= 2016)


def _catalogue():
    production = 'Производство и инвестиции'
    trade = 'Торговля и услуги'
    billion = ('RUB', 10**9, 'млрд руб.')
    percent = ('percent', 1, '%')
    for group, topic, title, comparison, units in (
        (production, 'investment', 'Инвестиции в основной капитал',
         'Индекс физического объёма инвестиций в основной капитал', billion),
        (production, 'construction', 'Объём работ по виду деятельности «Строительство»',
         'Индекс физического объёма строительных работ', billion),
        (production, 'agriculture', '', 'Индекс производства продукции сельского хозяйства в хозяйствах всех категорий', None),
        ('Транспорт', 'freight_turnover', 'Грузооборот транспорта', 'Индекс грузооборота транспорта',
         ('tonne_km', 10**9, 'млрд т·км')),
        (trade, 'retail', 'Оборот розничной торговли', 'Индекс физического объёма оборота розничной торговли', billion),
        (trade, 'retail_food', 'Розничная торговля пищевыми продуктами, напитками и табачными изделиями',
         'Индекс физического объёма розничных продаж пищевых продуктов, напитков и табачных изделий', billion),
        (trade, 'retail_nonfood', 'Розничная торговля непродовольственными товарами',
         'Индекс физического объёма розничных продаж непродовольственных товаров', billion),
        (trade, 'catering', 'Оборот общественного питания',
         'Индекс физического объёма оборота общественного питания', billion),
        (trade, 'wholesale', 'Оборот оптовой торговли', 'Индекс физического объёма оборота оптовой торговли', billion),
        (trade, 'paid_services', 'Объём платных услуг населению',
         'Индекс физического объёма платных услуг населению', billion),
        ('Труд и доходы', 'wages', 'Среднемесячная номинальная начисленная заработная плата работников организаций',
         'Индекс среднемесячной номинальной начисленной заработной платы', ('RUB', 1, 'руб.')),
    ):
        if units:
            yield Indicator(topic + '.absolute', title, *units, group)
        yield Indicator(topic + '.year_on_year_index',
                        comparison + ' к соответствующему периоду предыдущего года', *percent, group)
        if units:
            yield Indicator(topic + '.previous_period_index', comparison + ' к предыдущему периоду', *percent, group)


INDICATORS = tuple(_catalogue())
BY_KEY = {indicator.key: indicator for indicator in INDICATORS}
if len(BY_KEY) != 31 or {key.split('.')[0] for key in BY_KEY} != {item.id for item in KEP2_INDICATORS}:
    raise ValueError('KEP topics and national indicator catalogue differ.')
