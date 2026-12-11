"""Versioned canonical JSON representation of authored forecast content."""
from __future__ import annotations

from dataclasses import asdict
from datetime import date
from decimal import Decimal, InvalidOperation
from hashlib import sha256
import json

from stratbox.forecasting.calendar import parse_period
from stratbox.forecasting.models import (FORECAST_SCHEMA, CellKey, ForecastDocument, ForecastFacts, ForecastRevision,
                                         ForecastRule, ForecastRuleSet, ForecastScenario, HistoricalValue,
                                         IndicatorBinding, NoteBlock)
from stratbox.shared.data.state_evidence import AcceptedUseRef
from stratbox.shared.errors import StratboxValueError

SCHEMA_VERSION = FORECAST_SCHEMA


def _key(key: CellKey) -> list[str]:
    return [key.indicator_id, key.scenario_id, key.period.label]


def _decode_key(item: list[str]) -> CellKey:
    indicator, scenario, period = item
    return CellKey(indicator, scenario, parse_period(period))


def _rule(rule: ForecastRule) -> dict:
    return {'id': rule.id, 'method': rule.method, 'output': _key(rule.output),
            'inputs': [_key(key) for key in rule.inputs], 'authority': rule.authority,
            'purpose': rule.purpose, 'required': rule.required, 'blocking': rule.blocking,
            'absolute_tolerance': str(rule.absolute_tolerance), 'relative_tolerance': str(rule.relative_tolerance)}


def _decode_rule(row: dict) -> ForecastRule:
    return ForecastRule(**{**row, 'output': _decode_key(row['output']),
                           'inputs': tuple(_decode_key(key) for key in row['inputs']),
                           'absolute_tolerance': Decimal(row['absolute_tolerance']),
                           'relative_tolerance': Decimal(row['relative_tolerance'])})


def _facts(facts: ForecastFacts | None) -> dict | None:
    if facts is None:
        return None
    return {'reference': asdict(facts.reference), 'cutoff': facts.cutoff.isoformat(),
            'values': [[value.indicator_id, value.period.label, str(value.value), value.unit, value.observation_identity]
                       for value in facts.values]}


def _decode_facts(row: dict | None) -> ForecastFacts | None:
    if row is None:
        return None
    return ForecastFacts(AcceptedUseRef(**row['reference']), date.fromisoformat(row['cutoff']), tuple(
        HistoricalValue(indicator, parse_period(period), Decimal(value), unit, observation)
        for indicator, period, value, unit, observation in row['values']))


def _authored(document: ForecastDocument) -> dict:
    return {'schema_version': SCHEMA_VERSION, 'id': document.id, 'title': document.title,
            'indicators': [{'id': item.id, 'title': item.title, 'unit': item.unit, 'kind': item.kind,
                            'periods': [period.label for period in item.periods]} for item in document.indicators],
            'scenarios': [asdict(item) for item in document.scenarios], 'facts': _facts(document.facts),
            'rules': {'version': document.rules.version, 'precision': document.rules.precision,
                      'rules': [_rule(rule) for rule in document.rules.rules]},
            'entered': [[_key(key), str(value)] for key, value in sorted(document.entered.items())],
            'note': [asdict(block) for block in document.note],
            'required_cells': [_key(key) for key in document.required_cells]}


def _json(value: dict) -> str:
    return json.dumps(value, ensure_ascii=True, sort_keys=True, separators=(',', ':'), allow_nan=False)


def encode_document(document: ForecastDocument) -> str:
    return _json({**_authored(document), 'version': document.version})


def decode_document(payload: str) -> ForecastDocument:
    try:
        row = json.loads(payload)
        if row['schema_version'] != SCHEMA_VERSION:
            raise StratboxValueError('forecast.schema_invalid')
        rules = row['rules']
        result = ForecastDocument(row['id'], row['title'], tuple(
            IndicatorBinding(**{**item, 'periods': tuple(parse_period(label) for label in item['periods'])})
            for item in row['indicators']), tuple(ForecastScenario(**item) for item in row['scenarios']),
            ForecastRuleSet(rules['version'], tuple(_decode_rule(item) for item in rules['rules']), rules['precision']),
            _decode_facts(row['facts']), {_decode_key(key): Decimal(value) for key, value in row['entered']},
            tuple(NoteBlock(**block) for block in row['note']), row['version'],
            tuple(_decode_key(key) for key in row['required_cells']))
        if encode_document(result) != payload:
            raise StratboxValueError('forecast.schema_invalid')
        return result
    except (AttributeError, KeyError, TypeError, ValueError, InvalidOperation) as error:
        raise StratboxValueError('forecast.schema_invalid') from error


def make_revision(document: ForecastDocument) -> ForecastRevision:
    digest = sha256(_json(_authored(document)).encode()).hexdigest()
    return ForecastRevision(f'{SCHEMA_VERSION}:{digest}', document, SCHEMA_VERSION)
