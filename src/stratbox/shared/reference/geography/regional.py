"""Ordered Russian reporting geography and non-mutating column operations."""

from __future__ import annotations

from collections import defaultdict
from collections.abc import Mapping
from dataclasses import dataclass
from datetime import date
import sys

from stratbox.shared.reference.geography._regional_data import (
    BY_ID, EDITION, ROWS, RegionalRow, registry_bytes, registry_digest,
)
from stratbox.shared.reference.geography._regional_match import (
    RegionalMatch, _missing, resolve_region, resolve_row,
)


class RegionalResolutionError(ValueError):
    """All failed input positions, before constructing any transformed column."""

    def __init__(self, issues):
        self.issues = tuple(issues)
        super().__init__('Unresolved regional positions: ' + ', '.join(
            f'{position} ({status})' for position, status in self.issues
        ))


def _series(values):
    # A Series already has pandas loaded. Use its public type, including subclasses.
    series = getattr(sys.modules.get('pandas'), 'Series', None)
    return series is not None and isinstance(values, series)


def _column(values):
    if (isinstance(values, (str, bytes, Mapping, set, frozenset))
            or getattr(values, 'ndim', 1) != 1):
        raise TypeError('Expected one ordered column of region labels.')
    return list(values)


def _restore(original, result):
    if _series(original):
        import pandas as pd
        return pd.Series(result, index=original.index, name=original.name, dtype=object)
    return tuple(result) if isinstance(original, tuple) else result


def _context(original, size, value):
    if value is None or isinstance(value, (str, date)):
        return [value] * size
    if _series(original) and _series(value) and not value.index.equals(original.index):
        raise ValueError('Context index must match the input index in order, including duplicates.')
    column = _column(value)
    if len(column) != size:
        raise ValueError('Each context column must match the number of labels.')
    return column


def resolve_regions(labels, *, source='', code='', as_of=None, role=''):
    """Inspect every position. Context arguments may be scalars or aligned columns."""
    values = _column(labels)
    contexts = [_context(labels, len(values), arg) for arg in (source, code, as_of, role)]
    decisions = []
    for text, family, identifier, day, kind in zip(values, *contexts):
        decisions.append(resolve_region(
            text, source='' if _missing(family) else family,
            code='' if _missing(identifier) else identifier,
            as_of=None if _missing(day) else day, role='' if _missing(kind) else kind,
        ))
    return _restore(labels, decisions)


def _strict(decisions):
    issues = [(i, match.status) for i, match in enumerate(decisions)
              if not match.row_id and match.status != 'missing']
    if issues:
        raise RegionalResolutionError(issues)


def _format(match: RegionalMatch, form: str):
    if form == 'raw' or match.status == 'missing':
        return match.raw_name
    if form == 'code':
        return match.code or None
    if form in ('geo_id', 'row_id'):
        return getattr(match, form)
    if not match.row_id:
        # A neutral name preserves source scope, unlike either qualified row.
        return match.raw_name
    row = BY_ID[match.row_id]
    return row.display_ru if form == 'full' else row.short_ru


def format_regions(matches, form='full', *, strict=False):
    """Render full or short names, raw labels, source codes, geo_id or row_id."""
    if form not in ('full', 'short', 'raw', 'code', 'geo_id', 'row_id'):
        raise ValueError('Unknown regional format.')
    decisions = _column(matches)
    if strict:
        _strict(decisions)
    return _restore(matches, [_format(match, form) for match in decisions])


def replace_regions(labels, form='full', *, source='', code='', as_of=None, role='', strict=False):
    """Return a new list, tuple or Series without sorting or dropping missing positions."""
    decisions = resolve_regions(labels, source=source, code=code, as_of=as_of, role=role)
    return format_regions(decisions, form, strict=strict)


def order_regions(labels, values=None, *, source='', code='', as_of=None, role=''):
    """Project unique rows to an ordered row_id -> value mapping. Missing slots are None."""
    decisions = resolve_regions(labels, source=source, code=code, as_of=as_of, role=role)
    column = ([match.raw_name for match in decisions] if values is None else
              _context(labels, len(decisions), values))
    _strict(decisions)
    grid = dict.fromkeys(row.row_id for row in ROWS)
    seen = set()
    for position, (match, value) in enumerate(zip(decisions, column)):
        if not match.row_id:
            if values is not None and not _missing(value):
                raise RegionalResolutionError([(position, 'missing_label')])
            continue
        if match.row_id in seen:
            raise ValueError(f'Duplicate regional row: {match.row_id}')
        seen.add(match.row_id)
        grid[match.row_id] = value
    return grid


@dataclass(frozen=True, slots=True)
class RegionalReview:
    """Proposal for human review. No rule is automatically added to the registry."""

    source: str
    role: str
    code: str
    normalized_name: str
    status: str
    candidates: tuple[str, ...]
    count: int
    examples: tuple[str, ...]


def review_region_aliases(matches) -> tuple[RegionalReview, ...]:
    """Group unresolved names, scope issues and code conflicts by source and role."""
    grouped = defaultdict(list)
    for match in matches:
        if not match.row_id and match.status != 'missing':
            key = (match.source, match.role, match.code, match.normalized_name,
                   match.status, match.candidates)
            grouped[key].append(match.raw_name)
    return tuple(RegionalReview(*key, len(names), tuple(dict.fromkeys(names)))
                 for key, names in grouped.items())
