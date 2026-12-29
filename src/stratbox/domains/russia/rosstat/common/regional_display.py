"""Regional indicator names, measurement units and public report destinations."""
from __future__ import annotations

from stratbox.domains.russia.rosstat.common.publications import POPULATION_PUBLICATION, REGIONS
from stratbox.shared.data.indicator import Sheet
from stratbox.shared.time.aggregation import PeriodRule

POPULATION = 'rosstat.population_municipalities'
INDUSTRY = 'rosstat.socioeconomic_regions.industrial_production'


def population():
    return Sheet('population.permanent', 'Население', 'Численность постоянного населения на 1 января следующего года',
                 'чел.', 'Росстат', (POPULATION,), report=POPULATION_PUBLICATION.landing_url, native_unit='person')


def industry(role):
    if role in (None, 'monthly'):
        for key, name, base in (('mom', 'кПредМес', 'месяц к предыдущему месяцу'),
                                ('yoy', 'кГоду', 'месяц к тому же месяцу прошлого года')):
            yield Sheet('industrial_production.'+key, 'ИПП_'+name, 'Индекс промышленного производства · '+base,
                        '%', 'Росстат', (INDUSTRY,), PeriodRule.RATIO, REGIONS.landing_url, native_unit='percent')
    if role in (None, 'annual'):
        yield Sheet('industrial_production.ytd', 'ИПП_годКГоду',
                    'Индекс промышленного производства · январь–декабрь к январю–декабрю предыдущего года',
                    '%', 'Росстат', (INDUSTRY,), PeriodRule.YEAR_TO_DATE, REGIONS.landing_url, native_unit='percent')
