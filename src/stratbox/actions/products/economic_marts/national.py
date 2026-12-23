"""Project the native national intervals without summing, averaging or filling other frequencies."""
from __future__ import annotations

from calendar import monthrange
from collections import Counter
import csv
from datetime import date, datetime
from decimal import Decimal
from io import BytesIO, StringIO
from zipfile import ZipFile

from stratbox.domains.rosstat.common.national_display import BY_KEY, INDICATORS, TARGET

from .snapshot import catalogue, fiscal, payload
from ..regional_mart.contracts import TOC
from ..regional_mart.periods.catalog import calendar
from ..regional_mart.periods.workbooks import (
    _Row, _styles, _target, _verify_sheet, _write, inspect_layout,
)

BOOK = 'Макроэкономическая_витрина.xlsx'
TABS = {'monthly': 'Месячные', 'quarterly': 'Квартальные', 'annual': 'Годовые'}
DATES = {'monthly': 'mm.yyyy', 'quarterly': 'mmm yyyy', 'annual': 'yyyy'}
_REQUIRED = frozenset(('source_id', 'issue_id', 'metric', 'subject', 'subject_namespace',
                       'frequency', 'period_kind', 'period_start', 'period_end', 'basis', 'perimeter',
                       'unit', 'scale', 'value', 'value_status', 'evidence_ref'))
_EMPTY = {'not_applicable', 'withheld', 'missing', 'blank', 'dash', 'unparsed'}


def _observation(row, issue):
    key, role = row['metric'], row['frequency']
    spec = BY_KEY[key]
    start, end = date.fromisoformat(row['period_start']), date.fromisoformat(row['period_end'])
    width = {'monthly': 1, 'quarterly': 3, 'annual': 12}[role]
    if (row['source_id'] != TARGET or row['issue_id'] != issue or row['subject'] != 'RU'
            or row['subject_namespace'] != 'iso3166-1' or row['perimeter'] != 'russia_publisher_scope'
            or row['period_kind'] != 'interval' or end.month % width or not row['evidence_ref']
            or start != date(end.year, end.month-width+1, 1) or end.day != monthrange(end.year, end.month)[1]
            or row['basis'] != key.split('.')[1] or row['unit'] != spec.source_unit):
        raise ValueError(f'Inconsistent national observation for {key} in {issue}.')
    scale = Decimal(row['scale'])
    if (not scale.is_finite() or scale not in (1, 1000, 10**6, 10**9, 10**12)
            or spec.source_unit == 'percent' and scale != 1):
        raise ValueError('Unqualified scale for the national series.')
    status = row['value_status']
    if status == 'reported':
        number = Decimal(row['value']) * scale / spec.divisor
        if not number.is_finite() or not spec.applicable(role, end) or end.isoformat()[:7] > issue:
            raise ValueError(f'Unexpected national value at {row["evidence_ref"]}.')
    elif status in _EMPTY and not row['value']:
        number = None
    else:
        raise ValueError(f'Observation status and value disagree at {row["evidence_ref"]}.')
    return (key, role, end), (number, status, issue, row['evidence_ref'])


def project(tables, axes, checkpoint):
    facts, totals = {}, Counter()
    revisions = []
    for table in sorted(tables, key=lambda x: x['issue']):
        if table['target'] in fiscal.TARGETS:
            checkpoint()
            for cell, fact in fiscal.headlines(table['target'], payload(table), table['available_on']):
                totals['input'] += 1
                _, role, day = cell
                if day not in axes[role]:
                    totals['outside'] += 1
                elif cell in facts:
                    raise ValueError(f'Competing budget observations: {cell}')
                else:
                    facts[cell] = fact
            continue
        if table['target'] != TARGET:
            continue
        issue = table['issue']
        reader = csv.DictReader(StringIO(payload(table).decode('utf-8-sig'), newline=''), strict=True)
        headers = reader.fieldnames or ()
        if not _REQUIRED.issubset(headers) or len(headers) != len(set(headers)):
            raise ValueError('Expected native KEP observation columns.')
        seen = set()
        for row in reader:
            if row.get('metric') not in BY_KEY or row.get('frequency') not in TABS:
                raise ValueError(f'Unrecognised national indicator or frequency on row {reader.line_num}.')
            if reader.line_num % 1024 == 0:
                checkpoint()
            if None in row or None in row.values():
                raise ValueError('Bad national CSV width.')
            totals['input'] += 1
            cell, fact = _observation(row, issue)
            if cell in seen:
                raise ValueError(f'Duplicate national key in {issue}: {cell}')
            seen.add(cell)
            key, role, day = cell
            if day not in axes[role] or day.isoformat()[:7] > issue:
                totals['outside'] += 1
                continue
            if not BY_KEY[key].applicable(role, day):
                totals['structural'] += 1
                continue
            prior = facts.get(cell)
            if prior:
                totals['superseded'] += 1
                if prior[:2] != fact[:2]:
                    revisions.append((key, role, day.isoformat(), prior[2], issue, prior[3], fact[3]))
            facts[cell] = fact
        if not seen:
            raise ValueError('Empty national table.')
    if not any(fact[0] is not None for fact in facts.values()):
        raise ValueError('No national records in scope.')
    coverage, traces = {}, []
    for role, axis in axes.items():
        coverage[role] = {}
        for spec in catalogue(tables):
            reasons = Counter()
            for day in axis:
                if not spec.applicable(role, day):
                    continue
                fact = facts.get((spec.key, role, day))
                if not fact:
                    reasons['no_record'] += 1
                    continue
                value, status, issue, evidence = fact
                reasons[status] += 1
                traces.append((spec.key, role, day.isoformat(), issue, evidence, status,
                               str(value) if value is not None else ''))
            total = sum(reasons.values())
            coverage[role][spec.key] = dict(required=total, satisfied=reasons['reported'],
                                            missing=total-reasons['reported'], statuses=dict(reasons))
    if (len(traces) != len(facts) or totals['input'] !=
            len(facts) + totals['outside'] + totals['structural'] + totals['superseded']):
        raise ValueError('Unaccounted national observation.')
    return facts, dict(coverage=coverage, totals=dict(totals), revisions=tuple(revisions), evidence=tuple(traces))


_INTERVAL = {
    'monthly': 'За месяц',
    'quarterly': 'За квартал',
    'annual': 'За календарный год',
}


def rows(role, axes, facts, indicators):
    if role:
        axis = axes[role]
        yield _Row(('ГЛАВНАЯ', TABS[role] + ' данные'), ('back', 'title'), 33, link=_target(TOC), merge_to=5)
        yield _Row((None,), ('space',), 6, merge_to=5)
        yield _Row(('Период наблюдения', _INTERVAL[role]), ('tag', 'text'), 24, merge_to=5)
        if any(s.publisher == 'Минфин России' for s in indicators):
            yield _Row(('Государственные финансы', 'С начала года по конец отчётного периода'),
                       ('tag', 'text'), 24, merge_to=5)
        else:
            yield _Row((None,), ('space',), 6, merge_to=5)
        yield _Row((None,), ('space',), 6, merge_to=5)
        yield _Row(('Показатель', 'Ведомство', 'Единица измерения', *axis),
                   ('head', 'head', 'head') + (role,) * len(axis), 30)
    else:
        yield _Row(('Макроэкономическая витрина',), ('title',), 34, merge_to=3)
        yield _Row(('Показатель', *TABS.values()), ('head',) * 4, 30)
    previous = None
    for ordinal, spec in enumerate(indicators):
        first = previous != spec.group
        previous = spec.group
        style = 'odd' if ordinal % 2 else 'even'
        height = 60 if len(spec.title) > 95 else 48
        if not role:
            if first:
                yield _Row((spec.group,), ('group',), 25, merge_to=3)
            jumps = tuple((n, f"'{tab}'!A{ordinal + 7}") for n, tab in enumerate(TABS.values(), 1))
            yield _Row((spec.title, *TABS.values()), ('subtitle', 'link', 'link', 'link'), height, jumps=jumps)
        else:
            values = tuple(facts.get((spec.key, role, day), (None,))[0] for day in axis)
            yield _Row((spec.title, spec.publisher, spec.unit, *values),
                       ('section_start' if first else 'subtitle', style + '_label', style + '_label'),
                       height, number=style + '_decimal')


def render(tables, through, checkpoint):
    import xlsxwriter
    from xlsxwriter.utility import xl_col_to_name
    axes = calendar(through)
    facts, diagnostics = project(tables, axes, checkpoint)
    indicators = catalogue(tables)
    target = BytesIO()
    tabs = {None: TOC, **TABS}
    with xlsxwriter.Workbook(target, {'constant_memory': True, 'strings_to_formulas': False,
                                      'strings_to_urls': False}) as book:
        book.set_properties({'title': 'Макроэкономическая витрина', 'created': datetime(2000, 1, 1)})
        formats = _styles(book)
        for role, name in tabs.items():
            _write(book.add_worksheet(name), rows(role, axes, facts, indicators), formats, axes.get(role, ()),
                   role is None, checkpoint, national=True)
    data = target.getvalue()
    columns = tuple(xl_col_to_name(i) for i in range(len(axes['monthly']) + 4))
    with ZipFile(BytesIO(data)) as archive:
        for i, (role, name) in enumerate(tabs.items(), 1):
            styles = inspect_layout(archive, list(tabs.values()), date_format=DATES.get(role, 'dd.mm.yyyy'))
            with archive.open(f'xl/worksheets/sheet{i}.xml') as part:
                _verify_sheet(part, name, rows(role, axes, facts, indicators), columns, styles, checkpoint,
                              {}, 'D7' if role else 'A3')
    return {BOOK: data}, diagnostics
