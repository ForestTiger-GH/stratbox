"""Delivery-owned table discovery. Only explicit captions can supply statistical meaning."""
from __future__ import annotations

from dataclasses import replace
from datetime import date, datetime
from decimal import Decimal
import re
from types import MappingProxyType
from unicodedata import normalize

from stratbox.domains.russia.frank_rg.common.layouts import CellRule, CellAnchor, TableRules
from stratbox.domains.russia.frank_rg.common.naming import normalize_label_text
from stratbox.domains.russia.frank_rg.common.recognition import RULES
from stratbox.shared.errors import StratboxValueError

COMPACT = 'delivery'
# The role is part of the metric. In particular refinancing and total issuance
# have different perimeters even if a publisher calls both columns "Amount".
ROLES = MappingProxyType({
    'frg.express.issuance': ('issuance', 'flow'),
    'frg.express.issuance_cards': ('cards_issued', 'flow'),
    'frg.express.issuance_weekly': ('weekly_issuance', 'flow'),
    'frg.express.passives': ('liabilities', 'stock'),
    'frg.express.portfolios': ('loan_book', 'stock'),
    'frg.rbm.portfolios_q': ('rbm_loan_book', 'stock'),
    'frg.rbm.volumes_cards_q': ('rbm_cards_issued', 'flow'),
    'frg.rbm.volumes_q': ('rbm_issuance', 'flow'),
    'frg.regional.issuance': ('regional_issuance', 'flow'),
    'frg.regional.issuance_cards': ('regional_cards_issued', 'flow'),
    'frg.regional.issuance_mortgage': ('regional_mortgage_issuance', 'flow'),
    'frg.regional.portfolios': ('regional_loan_book', 'stock'),
    'frg.regional.portfolios_mortgage': ('regional_mortgage_book', 'stock'),
    'frg.special.mortgage_refinancing': ('mortgage_refinancing', 'flow'),
})
_UNITS = {'руб': 1, 'рубли': 1, 'rub': 1, 'тыс руб': 1000, 'млн руб': 1000000,
          'млрд руб': 1000000000, 'rub mn': 1000000, 'rub bn': 1000000000}
_AXES = {'банк': 'bank', 'bank': 'bank', 'регион': 'region', 'region': 'region',
         'продукт': 'product', 'product': 'product'}
_TITLES = {normalize_label_text(r.canonical_label): r.source_id for r in RULES}


def table_roles(target):
    return (ROLES[target][0],)


def candidate(target, day):
    return None  # The observed delivery is independent of every statistical period.


def codes(target):
    # These are observed-only publisher metrics. No cross-source equivalence
    # until publisher layouts and populations have been independently reviewed.
    return {}


def synonym(text):
    return None


def check_issue(target, issue):
    if target == 'frg.express.issuance_weekly':
        if not re.fullmatch(r'20[0-9]{2}-(0[1-9]|1[0-2]) week [1-6]', issue):
            raise ValueError('frg.publication_week_invalid')
    elif date.fromisoformat(issue).isoformat() != issue:
        raise ValueError('frg.publication_period_mismatch')


def _reject():
    raise StratboxValueError('frg.table_geometry_unsupported')


def _text(cell):
    if cell is None or cell.formula or not isinstance(cell.value, str):
        return ''
    return ' '.join(normalize('NFKC', cell.value).split())


def _period(cell, kind):
    if cell is None or cell.formula:
        _reject()
    value = cell.value
    if isinstance(value, datetime):
        if value.time().isoformat() != '00:00:00':
            _reject()
        value = value.date()
    text = value.isoformat() if isinstance(value, date) else _text(cell)
    parts = re.split(r'\s*(?:\.\.|[–—]| to | - )\s*', text)
    if len(parts) != (2 if kind == 'flow' else 1):
        _reject()
    try:
        days = tuple(date.fromisoformat(p) if re.fullmatch(r'\d{4}-\d\d-\d\d', p)
                     else datetime.strptime(p, '%d.%m.%Y').date() for p in parts)
    except ValueError:
        _reject()
    if days[-1] < days[0]:
        _reject()
    return tuple(d.isoformat() for d in days) if kind == 'flow' else days[0].isoformat()


def resolve(settings, physical, context):
    """Expand one bounded, captioned bank/region matrix per populated sheet."""
    if settings.cells or 'table_rules' in context.parameters:
        return settings
    target = settings.source_id
    role, kind = ROLES[target]
    shapes, rules, anchors = [], [], []
    sheets = physical.workbook.sheets
    if (len(sheets) > 64 or len({s.name for s in sheets}) != len(sheets)
            or sum(len(s.cells) for s in sheets) > 500000):
        _reject()
    unknown = False
    for sheet in sheets:
        context.checkpoint()
        shapes.append((sheet.name, sheet.rows, sheet.columns))
        grid = {(c.row, c.column): c for c in sheet.cells if c.value is not None or c.formula}
        if not grid:
            continue
        top = [(pos, c) for pos, c in grid.items() if pos[0] <= 24 and pos[1] <= 12]
        titles = [(pos, _TITLES[tag]) for pos, c in top if (tag := normalize_label_text(_text(c))) in _TITLES]
        if not titles:
            unknown = True
            continue
        if len(titles) != 1 or titles[0][1] != target:
            raise StratboxValueError('frg.table_anchor_mismatch')
        unit = [(pos, _UNITS[tag]) for pos, c in top if (tag := normalize_label_text(_text(c))) in _UNITS]
        if len(unit) != 1 or getattr(sheet, 'hidden', False):
            _reject()
        first = 'region' if target.startswith('frg.regional.') else 'bank'
        headers = [pos for pos, c in top if _AXES.get(_text(c).casefold()) == first]
        if len(headers) != 1:
            _reject()
        row, start = headers[0]
        if max(titles[0][0][0], unit[0][0][0]) >= row:
            _reject()
        axes = []
        col = start
        while axis := _AXES.get(_text(grid.get((row, col))).casefold()):
            if axis in axes:
                _reject()
            axes.append(axis)
            col += 1
        last = max(x for y, x in grid if y == row)
        bottom = max(y for y, x in grid)
        if (not 1 <= last - col + 1 <= 240 or not 1 <= bottom - row <= 20000
                or len(rules) + (bottom - row) * (last - col + 1) > 50000
                or any(y >= row and not start <= x <= last for y, x in grid)
                or any(y < row and (y, x) not in {titles[0][0], unit[0][0]} for y, x in grid)):
            _reject()
        periods = {x: _period(grid.get((row, x)), kind) for x in range(col, last + 1)}
        if len(set(periods.values())) != len(periods):
            _reject()
        for (y, x), cell in grid.items():
            if y <= row:
                anchors.append(CellAnchor(sheet.name, y, x, cell.value))
        seen = set()
        for y in range(row + 1, bottom + 1):
            if (y - row) % 128 == 0:
                context.checkpoint()
            labels = tuple(_text(grid.get((y, x))) for x in range(start, col))
            key = tuple(label.casefold() for label in labels)
            if not all(labels) or key in seen or any(len(label) > 256 for label in labels):
                _reject()
            seen.add(key)
            dims = tuple(zip(axes[1:], labels[1:]))
            if not any((y, x) in grid for x in periods):
                _reject()
            for x, period in periods.items():
                cell = grid.get((y, x))
                if cell and cell.formula:
                    _reject()
                rules.append(CellRule(sheet.name, y, x, 'frg.' + role, labels[0], 'RUB',
                    kind, period, 'explicit_interval' if kind == 'flow' else 'as_of', target,
                    subject_namespace=first, scale=Decimal(unit[0][1]), dimensions=dims,
                    decimal_separator=',' if ',' in _text(cell) else '.'))
    if not rules:
        return settings
    if unknown:
        _reject()
    return TableRules(target, tuple(rules), physical.material.identity, tuple(shapes), tuple(anchors))


def select(dataset, metrics=(), periods=(), regions=()):
    wanted, ends, areas = set(metrics), set(periods), set(regions)
    selected = tuple(r for r in dataset.rows if (not wanted or r['metric'] in wanted)
                     and (not ends or r['period_end'] in ends)
                     and (not areas or r['subject_namespace'] == 'region' and r['subject'] in areas))
    if (not selected or wanted - {r['metric'] for r in selected}
            or ends - {r['period_end'] for r in selected} or areas - {r['subject'] for r in selected}):
        raise ValueError('frg.selection_outside_delivery')
    if len(selected) == len(dataset.rows):
        return dataset
    return replace(dataset, rows=selected, validation_certificates=(), history_membership=None,
                   semantics={**dataset.semantics, 'filtered': True})


def align(dataset):
    from stratbox.domains.russia.frank_rg.methods.alignment.observations import align as apply
    from types import SimpleNamespace
    return apply({'dataset': dataset}, TableRules(dataset.source_id),
                 SimpleNamespace(parameters={}, checkpoint=lambda: None))['dataset']
