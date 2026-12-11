"""Immutable authored forecasts, historical inputs and calculated projections."""
from __future__ import annotations

from collections.abc import Mapping
from dataclasses import dataclass, field
from datetime import date
from decimal import Decimal
from types import MappingProxyType
from typing import Literal

from stratbox.forecasting.calendar import ForecastPeriod
from stratbox.shared.data.state_evidence import AcceptedUseRef
from stratbox.shared.errors import StratboxValueError

FORECAST_SCHEMA = 'stratbox.forecast/1'


def require_text(value: str, *, maximum: int = 512) -> None:
    if not isinstance(value, str) or not value.strip() or len(value) > maximum or '\0' in value:
        raise StratboxValueError('forecast.document_invalid')


def require_number(value: Decimal) -> None:
    if not isinstance(value, Decimal) or not value.is_finite():
        raise StratboxValueError('forecast.value_invalid')
    coefficient = value.as_tuple()
    if len(coefficient.digits) > 1024 or abs(coefficient.exponent) > 2048:
        raise StratboxValueError('forecast.value_invalid')


@dataclass(frozen=True, order=True, slots=True)
class CellKey:
    indicator_id: str
    scenario_id: str
    period: ForecastPeriod

    def __post_init__(self) -> None:
        require_text(self.indicator_id)
        require_text(self.scenario_id)
        if not isinstance(self.period, ForecastPeriod):
            raise StratboxValueError('forecast.period_invalid')


@dataclass(frozen=True, slots=True)
class ForecastScenario:
    id: str
    title: str

    def __post_init__(self) -> None:
        require_text(self.id)
        require_text(self.title)


@dataclass(frozen=True, slots=True)
class IndicatorBinding:
    id: str
    title: str
    unit: str
    kind: Literal['stock', 'flow', 'average', 'ratio', 'growth', 'formula']
    periods: tuple[ForecastPeriod, ...] = ()

    def __post_init__(self) -> None:
        for value in (self.id, self.title, self.unit):
            require_text(value)
        if (self.kind not in {'stock', 'flow', 'average', 'ratio', 'growth', 'formula'}
                or (self.kind == 'growth' and self.unit != '1')):
            raise StratboxValueError('forecast.document_invalid')
        periods = tuple(self.periods)
        if any(not isinstance(period, ForecastPeriod) for period in periods) or len(set(periods)) != len(periods):
            raise StratboxValueError('forecast.period_invalid')
        object.__setattr__(self, 'periods', periods)


@dataclass(frozen=True, slots=True)
class HistoricalValue:
    indicator_id: str
    period: ForecastPeriod
    value: Decimal
    unit: str
    observation_identity: str | None = None

    def __post_init__(self) -> None:
        require_text(self.indicator_id)
        require_text(self.unit)
        require_number(self.value)
        if self.observation_identity is not None:
            require_text(self.observation_identity)
        if not isinstance(self.period, ForecastPeriod):
            raise StratboxValueError('forecast.period_invalid')


@dataclass(frozen=True, slots=True)
class ForecastFacts:
    reference: AcceptedUseRef
    cutoff: date
    values: tuple[HistoricalValue, ...]

    def __post_init__(self) -> None:
        if not isinstance(self.reference, AcceptedUseRef) or type(self.cutoff) is not date:
            raise StratboxValueError('forecast.facts_invalid')
        values = tuple(self.values)
        if not values or any(not isinstance(value, HistoricalValue) or value.period.end > self.cutoff
                             for value in values):
            raise StratboxValueError('forecast.facts_invalid')
        keys = {(value.indicator_id, value.period) for value in values}
        if len(keys) != len(values):
            raise StratboxValueError('forecast.facts_ambiguous')
        object.__setattr__(self, 'values', tuple(sorted(values, key=lambda value: (value.indicator_id, value.period))))


@dataclass(frozen=True, slots=True)
class NoteBlock:
    id: str
    kind: Literal['paragraph', 'factor']
    text: str

    def __post_init__(self) -> None:
        require_text(self.id)
        require_text(self.text, maximum=32767)
        if self.kind not in {'paragraph', 'factor'}:
            raise StratboxValueError('forecast.document_invalid')


RuleMethod = Literal['close', 'sum', 'weighted_average', 'ratio', 'compound', 'growth', 'growth_yoy', 'level', 'fx_total']
RULE_METHODS = frozenset({'close', 'sum', 'weighted_average', 'ratio', 'compound', 'growth', 'growth_yoy', 'level', 'fx_total'})


@dataclass(frozen=True, slots=True)
class ForecastRule:
    id: str
    method: RuleMethod
    output: CellKey
    inputs: tuple[CellKey, ...]
    authority: Literal['compare', 'entered', 'derived'] = 'compare'
    purpose: Literal['calculate', 'validate'] = 'calculate'
    required: bool = False
    blocking: bool = True
    absolute_tolerance: Decimal = Decimal('0')
    relative_tolerance: Decimal = Decimal('0')

    def __post_init__(self) -> None:
        require_text(self.id)
        inputs = tuple(self.inputs)
        if (self.method not in RULE_METHODS or self.authority not in {'compare', 'entered', 'derived'}
                or self.purpose not in {'calculate', 'validate'}
                or self.purpose == 'validate' and self.authority != 'compare'
                or not isinstance(self.output, CellKey) or any(not isinstance(key, CellKey) for key in inputs)
                or type(self.required) is not bool or type(self.blocking) is not bool):
            raise StratboxValueError('forecast.rule_invalid')
        for value in (self.absolute_tolerance, self.relative_tolerance):
            require_number(value)
            if value < 0:
                raise StratboxValueError('forecast.rule_invalid')
        object.__setattr__(self, 'inputs', inputs)


@dataclass(frozen=True, slots=True)
class ForecastRuleSet:
    version: str
    rules: tuple[ForecastRule, ...] = ()
    precision: int = 50

    def __post_init__(self) -> None:
        require_text(self.version)
        rules = tuple(self.rules)
        if (any(not isinstance(rule, ForecastRule) for rule in rules)
                or len({rule.id for rule in rules}) != len(rules)
                or type(self.precision) is not int or not 16 <= self.precision <= 1024):
            raise StratboxValueError('forecast.rule_invalid')
        outputs = [rule.output for rule in rules if rule.purpose == 'calculate']
        if len(set(outputs)) != len(outputs):
            raise StratboxValueError('forecast.rule_invalid')
        object.__setattr__(self, 'rules', rules)


@dataclass(frozen=True, slots=True)
class ForecastDocument:
    id: str
    title: str
    indicators: tuple[IndicatorBinding, ...]
    scenarios: tuple[ForecastScenario, ...]
    rules: ForecastRuleSet
    facts: ForecastFacts | None = None
    entered: Mapping[CellKey, Decimal] = field(default_factory=dict)
    note: tuple[NoteBlock, ...] = ()
    version: int = 0
    required_cells: tuple[CellKey, ...] = ()

    def __post_init__(self) -> None:
        require_text(self.id)
        require_text(self.title)
        indicators, scenarios, note = tuple(self.indicators), tuple(self.scenarios), tuple(self.note)
        for values, expected in ((indicators, IndicatorBinding), (scenarios, ForecastScenario), (note, NoteBlock)):
            if any(not isinstance(value, expected) for value in values) or len({value.id for value in values}) != len(values):
                raise StratboxValueError('forecast.document_invalid')
        if (not indicators or not scenarios or not isinstance(self.rules, ForecastRuleSet)
                or type(self.version) is not int or self.version < 0):
            raise StratboxValueError('forecast.document_invalid')
        entered = dict(self.entered)
        index = {item.id: item for item in indicators}
        scenario_ids = {item.id for item in scenarios}
        required = tuple(self.required_cells)
        keys = (*entered, *required, *(key for rule in self.rules.rules for key in (rule.output, *rule.inputs)))
        if any(not isinstance(key, CellKey) or key.indicator_id not in index or key.scenario_id not in scenario_ids
               for key in keys):
            raise StratboxValueError('forecast.cell_invalid')
        if len(set(required)) != len(required):
            raise StratboxValueError('forecast.cell_duplicate')
        editable_or_output = (*entered, *required, *(rule.output for rule in self.rules.rules))
        if any(index[key.indicator_id].periods and key.period not in index[key.indicator_id].periods
               for key in editable_or_output):
            raise StratboxValueError('forecast.cell_invalid')
        if self.facts is not None:
            if not isinstance(self.facts, ForecastFacts) or any(value.indicator_id not in index or
                    index[value.indicator_id].unit != value.unit for value in self.facts.values):
                raise StratboxValueError('forecast.facts_invalid')
            if any(key.period.end <= self.facts.cutoff for key in editable_or_output):
                raise StratboxValueError('forecast.facts_read_only')
        for value in entered.values():
            require_number(value)
        object.__setattr__(self, 'indicators', indicators)
        object.__setattr__(self, 'scenarios', scenarios)
        object.__setattr__(self, 'entered', MappingProxyType(entered))
        object.__setattr__(self, 'note', note)
        object.__setattr__(self, 'required_cells', tuple(sorted(required)))


@dataclass(frozen=True, slots=True)
class ForecastRevision:
    id: str
    document: ForecastDocument
    schema: str = FORECAST_SCHEMA


@dataclass(frozen=True, slots=True)
class ForecastCell:
    key: CellKey
    value: Decimal
    unit: str
    origin: Literal['entered', 'derived', 'fact']
    rule_id: str | None = None
    inputs: tuple[CellKey, ...] = ()
    fact_reference: AcceptedUseRef | None = None
    alternate: Decimal | None = None
