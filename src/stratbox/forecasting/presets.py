"""An annual lending forecast with optional detail for corporate lending."""
from decimal import Decimal

from stratbox.forecasting.calendar import parse_period, subperiods
from stratbox.forecasting.models import (CellKey, ForecastDocument, ForecastFacts, ForecastRule, ForecastRuleSet,
                                         ForecastScenario, IndicatorBinding)
from stratbox.shared.errors import StratboxValueError


def lending_forecast(document_id: str, title: str, *, first_year: int, last_year: int,
                     scenarios: tuple[ForecastScenario, ...], facts: ForecastFacts | None = None,
                     entered_growth: frozenset[str] = frozenset()) -> ForecastDocument:
    if (type(first_year) is not int or type(last_year) is not int or not 2 <= first_year <= last_year <= 9999
            or not entered_growth <= {'corporate', 'retail'}):
        raise StratboxValueError('forecast.document_invalid')
    years = tuple(parse_period(f'{year:04d}') for year in range(first_year, last_year + 1))
    detail = tuple(period for year in years for frequency in ('Q', 'M') for period in subperiods(year, frequency))
    indicators = (IndicatorBinding('corporate', 'Corporate lending', 'RUB', 'stock', (*years, *detail)),
                  IndicatorBinding('corporate_growth', 'Corporate lending growth, y/y', '1', 'growth', years),
                  IndicatorBinding('retail', 'Retail lending', 'RUB', 'stock', years),
                  IndicatorBinding('retail_growth', 'Retail lending growth, y/y', '1', 'growth', years))
    rules = []
    required_cells = []
    for scenario in scenarios:
        for period in detail:
            if period.frequency == 'Q' and (not facts or period.end > facts.cutoff):
                month = subperiods(period, 'M')[-1]
                out = CellKey('corporate', scenario.id, period)
                rules.append(ForecastRule(f'{scenario.id}.corporate.close.{period.label}', 'close', out,
                                          (CellKey('corporate', scenario.id, month),)))
        for period in years:
            if facts and period.end <= facts.cutoff:
                raise StratboxValueError('forecast.facts_read_only')
            for indicator in ('corporate', 'retail'):
                level = CellKey(indicator, scenario.id, period)
                required_cells.append(level)
                growth = CellKey(f'{indicator}_growth', scenario.id, period)
                prior = CellKey(indicator, scenario.id, period.shift(-1))
                prefix = f'{scenario.id}.{indicator}.{period.label}'
                if indicator in entered_growth:
                    rules.append(ForecastRule(f'{prefix}.level', 'level', level, (prior, growth), required=True))
                else:
                    rules.append(ForecastRule(f'{prefix}.growth', 'growth_yoy', growth, (prior, level),
                                              absolute_tolerance=Decimal('0.00005')))
                if indicator == 'corporate':
                    quarter = subperiods(period, 'Q')[-1]
                    rules.append(ForecastRule(f'{prefix}.close', 'close', level,
                                              (CellKey(indicator, scenario.id, quarter),),
                                              purpose='validate' if indicator in entered_growth else 'calculate'))
    return ForecastDocument(document_id, title, indicators, scenarios, ForecastRuleSet('lending/1', tuple(rules)), facts,
                            required_cells=tuple(required_cells))
