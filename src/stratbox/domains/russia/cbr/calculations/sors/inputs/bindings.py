"""Bind SORS input roles to the interpretation settings of one series selection."""
from __future__ import annotations

from collections.abc import Mapping
from dataclasses import dataclass
from types import MappingProxyType

from stratbox.domains.russia.cbr.common.contracts import CorporateMeaning
from stratbox.shared.errors import StratboxValueError
from .dependencies import DEPENDENCIES


def bind_sources(series):
    """Project immutable settings. The legacy regional workbook has its own parser."""
    records = tuple(series.values() if isinstance(series, Mapping) else series)
    by_code = {}
    for record in records:
        command = record.commands.get("command.table.interpret")
        settings = getattr(command, "settings", None)
        meaning = getattr(settings, "corporate", None)
        if isinstance(meaning, CorporateMeaning):
            by_code.setdefault(meaning.publisher_code, []).append((record.id, settings))
    bindings = {}
    for role in DEPENDENCIES:
        if role.input_name == "regional_traditional":
            if sum(record.id == role.series_id for record in records) != 1:
                raise StratboxValueError("sors.source_series_mismatch")
            continue
        candidates = by_code.get(role.source_series, ())
        if not candidates and not role.required and not any(r.id == role.series_id for r in records):
            continue
        if len(candidates) != 1 or role.source_series in bindings:
            raise StratboxValueError("sors.source_meaning_unsupported")
        series_id, settings = candidates[0]
        if (series_id != role.series_id or settings.series_id != role.series_id
                or sum(record.id == series_id for record in records) != 1):
            raise StratboxValueError("sors.source_series_mismatch")
        bindings[role.source_series] = settings.corporate
    return MappingProxyType(bindings)


def standalone_bindings():
    from stratbox.domains.russia.cbr.series.corporate_lending._manifest import SERIES
    return bind_sources(SERIES)


@dataclass(frozen=True, slots=True)
class BoundSource:
    value: object
    meaning: CorporateMeaning


def resolve_source(value, publisher_code):
    matches = tuple(role for role in DEPENDENCIES if role.source_series == publisher_code)
    if len(matches) != 1:
        raise StratboxValueError("sors.source_meaning_unsupported")
    if not isinstance(value, BoundSource):
        value = BoundSource(value, standalone_bindings().get(publisher_code))
    if not isinstance(value.meaning, CorporateMeaning) or value.meaning.publisher_code != publisher_code:
        raise StratboxValueError("sors.source_meaning_unsupported")
    return value.value, matches[0].series_id, value.meaning
