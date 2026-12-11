"""Atomic cell edits shared by direct, rectangular and heading-based entry."""
from __future__ import annotations

from collections import Counter
from collections.abc import Sequence
import csv
from dataclasses import dataclass, replace
from decimal import Decimal, InvalidOperation
from io import StringIO
import re
from typing import Literal

from stratbox.forecasting.calendar import ForecastPeriod, parse_period
from stratbox.forecasting.evaluate import ForecastEvaluation, evaluate
from stratbox.forecasting.models import CellKey, ForecastDocument, ForecastRuleSet, NoteBlock, require_number
from stratbox.forecasting.validation import ForecastFinding
from stratbox.shared.errors import StratboxValueError

NumberLocale = Literal['en-US', 'ru-RU']


def parse_number(value: str, *, locale: NumberLocale) -> Decimal:
    text = value.strip().replace('\u2212', '-')
    if locale == 'ru-RU':
        pattern = r'[+-]?(?:[0-9]+|[0-9]{1,3}(?:[ \xa0\u202f][0-9]{3})+)(?:,[0-9]+)?'
        normalized = re.sub(r'[ \xa0\u202f]', '', text).replace(',', '.')
    elif locale == 'en-US':
        pattern = r'[+-]?(?:[0-9]+|[0-9]{1,3}(?:,[0-9]{3})+)(?:\.[0-9]+)?'
        normalized = text.replace(',', '')
    else:
        raise StratboxValueError('forecast.locale_invalid')
    percentage = text.endswith('%')
    token = text[:-1].rstrip() if percentage else text
    if re.fullmatch(pattern, token) is None:
        raise StratboxValueError('forecast.value_invalid')
    try:
        number = Decimal(normalized[:-1].rstrip() if percentage else normalized)
    except InvalidOperation as error:
        raise StratboxValueError('forecast.value_invalid') from error
    if percentage:
        parts = number.as_tuple()
        number = Decimal((parts.sign, parts.digits, parts.exponent - 2))
    require_number(number)
    return number


@dataclass(frozen=True, slots=True)
class CellEdit:
    key: CellKey
    value: Decimal | None

    def __post_init__(self) -> None:
        if not isinstance(self.key, CellKey):
            raise StratboxValueError('forecast.cell_invalid')
        if self.value is not None:
            require_number(self.value)


@dataclass(frozen=True, slots=True)
class ForecastPatch:
    expected_version: int
    edits: tuple[CellEdit, ...] = ()
    note: tuple[NoteBlock, ...] | None = None
    source_errors: tuple[ForecastFinding, ...] = ()
    rules: ForecastRuleSet | None = None

    def __post_init__(self) -> None:
        edits = tuple(self.edits)
        if type(self.expected_version) is not int or self.expected_version < 0 or any(
                not isinstance(edit, CellEdit) for edit in edits):
            raise StratboxValueError('forecast.patch_invalid')
        source_errors = tuple(self.source_errors)
        if any(not isinstance(item, ForecastFinding) or not item.blocking for item in source_errors):
            raise StratboxValueError('forecast.patch_invalid')
        object.__setattr__(self, 'source_errors', source_errors)
        object.__setattr__(self, 'edits', edits)
        if self.rules is not None and not isinstance(self.rules, ForecastRuleSet):
            raise StratboxValueError('forecast.rule_invalid')
        if self.note is not None:
            object.__setattr__(self, 'note', tuple(self.note))


@dataclass(frozen=True, slots=True)
class CellChange:
    key: CellKey
    kind: Literal['addition', 'replacement', 'clearance']
    before: Decimal | None
    after: Decimal | None


@dataclass(frozen=True, slots=True)
class PatchPreview:
    patch: ForecastPatch
    changes: tuple[CellChange, ...] = ()
    errors: tuple[ForecastFinding, ...] = ()
    findings: tuple[ForecastFinding, ...] = ()
    skipped: int = 0
    evaluation: ForecastEvaluation | None = None

    @property
    def applicable(self) -> bool:
        return not self.errors


def preview_patch(document: ForecastDocument, patch: ForecastPatch, *, previous=None) -> PatchPreview:
    if patch.expected_version != document.version:
        return PatchPreview(patch, errors=(ForecastFinding('forecast.version_conflict', 'error'),))
    entries = dict(document.entered)
    indicator_by_id = {indicator.id: indicator for indicator in document.indicators}
    scenarios = {scenario.id for scenario in document.scenarios}
    counts = Counter(edit.key for edit in patch.edits)
    changes, errors = [], list(patch.source_errors)
    skipped = 0
    for edit in patch.edits:
        indicator = indicator_by_id.get(edit.key.indicator_id)
        if counts[edit.key] > 1:
            errors.append(ForecastFinding('forecast.cell_duplicate', 'error', edit.key))
            continue
        if (indicator is None or edit.key.scenario_id not in scenarios
                or indicator.periods and edit.key.period not in indicator.periods):
            errors.append(ForecastFinding('forecast.cell_invalid', 'error', edit.key))
            continue
        if document.facts and edit.key.period.end <= document.facts.cutoff:
            errors.append(ForecastFinding('forecast.facts_read_only', 'error', edit.key))
            continue
        old = entries.get(edit.key)
        if (old is None and edit.value is None or old is not None and edit.value is not None
                and old.as_tuple() == edit.value.as_tuple()):
            skipped += 1
            continue
        if edit.value is None:
            entries.pop(edit.key)
            kind = 'clearance'
        else:
            entries[edit.key] = edit.value
            kind = 'addition' if old is None else 'replacement'
        changes.append(CellChange(edit.key, kind, old, edit.value))
    note = document.note if patch.note is None else patch.note
    rules = document.rules if patch.rules is None else patch.rules
    if rules != document.rules and rules.version == document.rules.version:
        errors.append(ForecastFinding('forecast.rule_invalid', 'error'))
    if errors:
        return PatchPreview(patch, tuple(changes), tuple(dict.fromkeys(errors)), skipped=skipped)
    try:
        candidate = replace(document, entered=entries, note=note, rules=rules,
                            version=document.version + int(bool(changes or note != document.note or rules != document.rules)))
    except StratboxValueError as error:
        return PatchPreview(patch, tuple(changes), (ForecastFinding(error.code, 'error'),), skipped=skipped)
    result = evaluate(candidate, previous=previous)
    return PatchPreview(patch, tuple(changes), findings=result.findings, skipped=skipped, evaluation=result)


def _clipboard(text: str) -> list[list[str]]:
    try:
        return list(csv.reader(StringIO(text, newline=''), delimiter='\t', strict=True))
    except csv.Error as error:
        raise StratboxValueError('forecast.clipboard_invalid') from error


def _paste(document, scenario_id, rows, indicators, periods, locale, *, header, errors=()):
    findings = list(errors)
    units = {item.id: item.unit for item in document.indicators}
    edits = []
    skipped = 0
    for offset, row in enumerate(rows):
        if offset >= len(indicators) or len(row) > len(periods):
            findings.append(ForecastFinding('forecast.clipboard_bounds', 'error', row=offset + 1 + header))
            continue
        for column, value in enumerate(row):
            if not value.strip():
                skipped += 1
                continue
            if indicators[offset] is None or periods[column] is None:
                continue
            key = CellKey(indicators[offset], scenario_id, periods[column])
            try:
                number = parse_number(value, locale=locale)
                if value.strip().endswith('%'):
                    if units.get(key.indicator_id) != '1':
                        raise StratboxValueError('forecast.unit_mismatch')
                edits.append(CellEdit(key, number))
            except StratboxValueError as error:
                findings.append(ForecastFinding(error.code, 'error', key, row=offset + 1 + header,
                                                 column=column + 1 + header))
    patch = ForecastPatch(document.version, tuple(edits), source_errors=tuple(findings))
    preview = preview_patch(document, patch)
    return replace(preview, skipped=skipped + preview.skipped)


def preview_rectangle(document: ForecastDocument, text: str, *, scenario_id: str,
                      indicators: Sequence[str], periods: Sequence[ForecastPeriod],
                      locale: NumberLocale) -> PatchPreview:
    return _paste(document, scenario_id, _clipboard(text), indicators, periods, locale, header=0)


def preview_headings(document: ForecastDocument, text: str, *, scenario_id: str,
                     locale: NumberLocale) -> PatchPreview:
    rows = _clipboard(text)
    if not rows or len(rows[0]) < 2:
        error = ForecastFinding('forecast.clipboard_invalid', 'error')
        return PatchPreview(ForecastPatch(document.version, source_errors=(error,)), errors=(error,))
    indicators_by_id = {item.id for item in document.indicators}
    titles: dict[str, list[str]] = {}
    for indicator in document.indicators:
        titles.setdefault(indicator.title.casefold(), []).append(indicator.id)
    errors = []
    periods: list[ForecastPeriod | None] = []
    seen_periods: set[ForecastPeriod] = set()
    for column, text_label in enumerate(rows[0][1:], start=2):
        try:
            period = parse_period(text_label)
            if period in seen_periods:
                raise StratboxValueError('forecast.heading_duplicate')
            seen_periods.add(period)
            periods.append(period)
        except StratboxValueError as error:
            periods.append(None)
            errors.append(ForecastFinding(error.code, 'error', row=1, column=column))
    indicators: list[str | None] = []
    seen_indicators: set[str] = set()
    values = []
    for number, row in enumerate(rows[1:], start=2):
        label = row[0].strip() if row else ''
        if not label and not any(value.strip() for value in row[1:]):
            indicators.append(None)
            values.append([])
            continue
        matches = [label] if label in indicators_by_id else titles.get(label.casefold(), [])
        if len(matches) != 1 or matches[0] in seen_indicators:
            code = 'forecast.heading_duplicate' if matches else 'forecast.heading_unknown'
            errors.append(ForecastFinding(code, 'error', row=number, column=1))
            indicators.append(None)
        else:
            indicators.append(matches[0])
            seen_indicators.add(matches[0])
        values.append(row[1:])
    return _paste(document, scenario_id, values, indicators, periods, locale, header=1, errors=errors)
