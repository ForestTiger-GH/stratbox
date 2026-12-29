"""Shared strict physical cell, industry-header and geographic-row parsing for SORS XLSX."""

from __future__ import annotations

from stratbox.shared.errors import StratboxValueError
from stratbox.shared.errors.context import reference_context, safe_reference

import math
import re
from decimal import Decimal, InvalidOperation

from stratbox.domains.russia.cbr.methods.tables.corporate_lending.industry.normalization import normalize_industry_text

def _coerce_numeric_value(value: object, *, coordinate: str, sheet_name: str) -> int | float | None:
    if value is None:
        return None
    if isinstance(value, bool):
        raise StratboxValueError('cbr.industry_cell_invalid', context={'condition': 'boolean', **reference_context(sheet_ref=sheet_name, cell=coordinate, value_ref=value)})
    if isinstance(value, int):
        return value
    if isinstance(value, float):
        if not math.isfinite(value):
            raise StratboxValueError('cbr.industry_cell_invalid', context={'condition': 'non_finite', **reference_context(sheet_ref=sheet_name, cell=coordinate, value_ref=value)})
        return int(value) if value.is_integer() else value

    text = str(value).replace("\xa0", " ").strip()
    if not text or text in {"-", "—", "–", "...", "…", "х", "x"}:
        return None
    normalized = text.replace(" ", "").replace(",", ".")
    try:
        number = Decimal(normalized)
    except InvalidOperation as exc:
        raise StratboxValueError('cbr.industry_cell_invalid', context={'condition': 'non_numeric', **reference_context(sheet_ref=sheet_name, cell=coordinate, value_ref=value)}) from exc
    if not number.is_finite():
        raise StratboxValueError('cbr.industry_cell_invalid', context={'condition': 'non_finite', **reference_context(sheet_ref=sheet_name, cell=coordinate, value_ref=value)})
    if number == number.to_integral_value():
        return int(number)
    return float(number)


def _non_empty_industry_headers(
    sheet_rows: list[tuple[object, ...]],
    *,
    sheet_name: str,
) -> list[tuple[int, object]]:
    if len(sheet_rows) < 3:
        raise StratboxValueError('cbr.industry_layout_invalid', context={'condition': 'sheet_short', 'actual_count': len(sheet_rows), 'expected_count': 3, **reference_context(sheet_ref=sheet_name)})
    headers: list[tuple[int, object]] = []
    for column, value in enumerate(sheet_rows[2][1:], start=2):
        if normalize_industry_text(value):
            headers.append((column, value))
    return headers


def _region_names(
    sheet_rows: list[tuple[object, ...]],
    *,
    sheet_name: str,
) -> tuple[list[int], list[str]]:
    rows: list[int] = []
    names: list[str] = []
    for row, values in enumerate(sheet_rows[3:], start=4):
        value = values[0] if values else None
        if value is None or not str(value).replace("\xa0", " ").strip():
            continue
        rows.append(row)
        names.append(re.sub(r"\s+", " ", str(value).replace("\xa0", " ")).strip())
    if not rows:
        raise StratboxValueError('cbr.industry_layout_invalid', context={'condition': 'regions_missing', 'actual_count': len(rows), **reference_context(sheet_ref=sheet_name)})
    return rows, names


def _match_sheet_regions(expected, actual):
    """Align physical rows to the series geography after the first validated sheet."""
    lookup = {normalize_industry_text(item.source_name): item for item in expected}
    names = tuple(normalize_industry_text(name) for name in actual)
    if len(lookup) != len(expected) or len(set(names)) != len(names) or set(names) != lookup.keys():
        raise StratboxValueError('cbr.industry_layout_invalid', context={'condition': 'regions_mismatch', 'expected_count': len(expected), 'actual_count': len(actual), 'duplicate_count': len(names)-len(set(names))})
    return tuple(lookup[name] for name in names)


def _sheet_rows(rows, first, *, checkpoint):
    data = [first]
    for number, row in enumerate(rows):
        if checkpoint is not None and number % 128 == 0:
            checkpoint()
        data.append(tuple(row))
    return data


def _check_published_unit(title):
    unit_words = normalize_industry_text(title)
    if re.search(r"\b(?:тыс|млрд)\s+(?:российских\s+)?руб\w*\b", unit_words) or "%" in str(title):
        raise StratboxValueError('cbr.industry_layout_invalid', context={'condition': 'unit_conflict', **reference_context(title_ref=title)})


