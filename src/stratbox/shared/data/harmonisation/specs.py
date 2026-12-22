"""Finite declarations for meaning, physical selection and governed additions."""
from __future__ import annotations

from collections.abc import Mapping
from dataclasses import dataclass, field
from datetime import date
from decimal import Decimal
from types import MappingProxyType

from stratbox.shared.data.codecs.identity import fingerprint
from stratbox.shared.data.datasets.coverage import identifiers
from stratbox.shared.data.harmonisation.proof import positive_scale, reference_map
from stratbox.shared.errors import StratboxValueError


def _names(record, *names):
    for name in names:
        identifiers((getattr(record, name),))


def _terms(record, *names):
    for name in names:
        values = reference_map(getattr(record, name))
        if set(values) != {'ru', 'en'}:
            raise StratboxValueError('statistics.labels_required')
        object.__setattr__(record, name, values)


def _lists(record, *names):
    for name in names:
        object.__setattr__(record, name, identifiers(getattr(record, name)))


def _span(record):
    span = record.effective_span
    if (type(span) not in (tuple, list) or len(span) != 2
            or any(day is not None and type(day) is not date for day in span)
            or (all(span) and span[0] > span[1])):
        raise StratboxValueError('statistics.invalid_span')
    object.__setattr__(record, 'effective_span', tuple(span))


@dataclass(frozen=True, slots=True)
class IndicatorSpec:
    """One owner and a single canonical quantity for a qualified concept."""
    __semantic_type_id__ = 'statistics.indicator'
    id: str
    owner: str
    definition_id: str
    meaning: str
    population: str
    measure_kind: str
    time_basis: str
    frequency: str
    unit: str
    scale: int | Decimal
    aggregation: str
    titles: Mapping[str, str]
    short_titles: Mapping[str, str]
    unit_titles: Mapping[str, str]
    allowed_dimensions: tuple[str, ...] = ()
    required_dimensions: tuple[str, ...] = ()
    allowed_uses: tuple[str, ...] = ('source',)
    aliases: Mapping[str, tuple[str, ...]] = field(default_factory=dict)
    successor: str = ''

    def __post_init__(self):
        _names(self, 'id', 'owner', 'definition_id', 'meaning', 'population', 'measure_kind',
               'time_basis', 'frequency', 'unit', 'aggregation')
        positive_scale(self.scale)
        _terms(self, 'titles', 'short_titles', 'unit_titles')
        _lists(self, 'allowed_dimensions', 'required_dimensions', 'allowed_uses')
        if not set(self.required_dimensions) <= set(self.allowed_dimensions):
            raise StratboxValueError('statistics.unknown_dimension')
        if (not self.allowed_uses or type(self.successor) is not str or self.successor == self.id
                or not isinstance(self.aliases, Mapping) or set(self.aliases) - {'ru', 'en'}):
            raise StratboxValueError('statistics.invalid_indicator')
        object.__setattr__(self, 'aliases', MappingProxyType({
            language: identifiers(names) for language, names in self.aliases.items()}))

    @property
    def meaning_identity(self):
        """Stable under translation and synonym revisions."""
        return fingerprint((self.id, self.owner, self.definition_id, self.meaning, self.population,
                            self.measure_kind, self.time_basis, self.frequency, self.unit, self.scale,
                            self.aggregation, self.allowed_dimensions, self.required_dimensions, self.allowed_uses))

    def display_identity(self, language):
        return fingerprint((self.id, language, self.titles[language], self.short_titles[language],
                            self.unit_titles[language]))


@dataclass(frozen=True, slots=True)
class MemberSpec:
    """Only reviewed coordinate tuples are selectable catalog members."""
    __semantic_type_id__ = 'statistics.member'
    indicator_id: str
    dimension_values: Mapping[str, str]
    titles: Mapping[str, str]
    short_titles: Mapping[str, str]
    status: str = 'reported'
    calculation: str = ''

    def __post_init__(self):
        _names(self, 'indicator_id')
        _terms(self, 'titles', 'short_titles')
        object.__setattr__(self, 'dimension_values', reference_map(self.dimension_values))
        if (self.status not in ('reported', 'computable', 'unavailable')
                or type(self.calculation) is not str or (self.status == 'computable') != bool(self.calculation)):
            raise StratboxValueError('statistics.invalid_indicator')

    @property
    def key(self):
        return self.indicator_id, tuple(self.dimension_values.items())


@dataclass(frozen=True, slots=True)
class FieldBinding:
    """The native role is independent of its physical address in a release."""
    __semantic_type_id__ = 'statistics.field_binding'
    series: str
    asset: str
    schema: str
    layout: str
    native_role: str
    native_unit: str
    native_scale: int | Decimal
    indicator_id: str
    definition_id: str
    effective_span: tuple[date | None, date | None] = (None, None)
    qualifiers: Mapping[str, str] = field(default_factory=dict)
    dimension_values: Mapping[str, str] = field(default_factory=dict)
    dynamic_dimensions: tuple[str, ...] = ()
    calendar_rule: str = 'native'
    territory_rule: str = 'native'
    quantity_rule: str = 'native'
    restrictions: tuple[str, ...] = ()
    correspondence: str = ''

    def __post_init__(self):
        _names(self, 'series', 'asset', 'schema', 'layout', 'native_role', 'native_unit',
               'indicator_id', 'definition_id', 'calendar_rule', 'territory_rule', 'quantity_rule')
        _span(self)
        positive_scale(self.native_scale)
        _lists(self, 'dynamic_dimensions', 'restrictions')
        for name in ('qualifiers', 'dimension_values'):
            object.__setattr__(self, name, reference_map(getattr(self, name)))
        if set(self.dynamic_dimensions).intersection(self.dimension_values) or type(self.correspondence) is not str:
            raise StratboxValueError('statistics.unknown_dimension')

    @property
    def address(self):
        return self.series, self.asset, self.schema, self.layout, self.native_role

    def applies(self, day):
        start, end = self.effective_span
        return type(day) is date and (not start or day >= start) and (not end or day <= end)


@dataclass(frozen=True, slots=True)
class ExtractionSpec:
    """Physical selection owned by a series, independently of terminology."""
    __semantic_type_id__ = 'statistics.extraction'
    part: str
    column_roles: Mapping[str, str]
    parser_method: str = 'command.table.interpret'
    member_patterns: tuple[str, ...] = ()
    layout_guards: tuple[str, ...] = ()
    sheets: tuple[str, ...] = ()
    sections: tuple[str, ...] = ()
    row_keys: tuple[str, ...] = ()
    native_dates: tuple[str, ...] = ()
    controls: tuple[str, ...] = ()
    exclusions: tuple[str, ...] = ()

    def __post_init__(self):
        _names(self, 'part', 'parser_method')
        _lists(self, 'member_patterns', 'layout_guards', 'sheets', 'sections', 'row_keys',
               'native_dates', 'controls', 'exclusions')
        object.__setattr__(self, 'column_roles', reference_map(self.column_roles))
        if not self.column_roles or set(self.exclusions).intersection(self.controls):
            raise StratboxValueError('statistics.invalid_selection')


@dataclass(frozen=True, slots=True)
class RuleSpec:
    """A property producer with explicit prerequisites and scoped references."""
    __semantic_type_id__ = 'statistics.rule'
    id: str
    property_id: str
    method: str
    scope: str
    prerequisites: tuple[str, ...] = ()
    references: Mapping[str, str] = field(default_factory=dict)
    shape: str = 'column'
    output_kind: str = 'enriched'
    arithmetic: str = 'exact'
    checks: tuple[str, ...] = ()
    conflict_policy: str = 'reject'
    effective_span: tuple[date | None, date | None] = (None, None)
    diagnostics: tuple[str, ...] = ()

    def __post_init__(self):
        _names(self, 'id', 'property_id', 'method', 'scope')
        _span(self)
        _lists(self, 'prerequisites', 'checks', 'diagnostics')
        object.__setattr__(self, 'references', reference_map(self.references))
        if (self.shape not in ('column', 'table', 'dictionary')
                or self.output_kind not in ('enriched', 'aligned')
                or self.arithmetic != 'exact' or self.conflict_policy not in ('reject', 'unresolved')):
            raise StratboxValueError('statistics.invalid_rule')

    @property
    def identity(self):
        return fingerprint(self)
