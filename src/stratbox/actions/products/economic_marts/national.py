"""Combine native national series and already resolved country observations."""
from __future__ import annotations

from calendar import monthrange
from collections import Counter
import csv
from datetime import date, datetime
from decimal import Decimal
from io import BytesIO, StringIO
from zipfile import ZipFile

from stratbox.domains.russia.rosstat.common.national_display import BY_KEY, TARGET
from stratbox.shared.data.harmonisation.evaluate import convert

from .catalogue import catalogue, layout_digest
from .snapshot import fiscal, payload
from ..regional_mart.contracts import TOC
from ..regional_mart.periods.catalog import calendar
from ..excel_layout import HEADER_HEIGHT, Row, as_date, navigation, number_style, spacer, styles, target, write
from ..excel_checks import inspect_layout, verify_sheet

BOOK = 'Макроэкономические_данные.xlsx'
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
        number = convert(Decimal(row['value']), row['unit'], scale, spec.source_unit, spec.divisor)
        if not spec.applicable(role, end) or end.isoformat()[:7] > issue:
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
    if catalogue(tables) and not any(fact[0] is not None for fact in facts.values()):
        raise ValueError('No national records in scope.')
    coverage, traces = {}, []
    for role, axis in axes.items():
        coverage[role] = {}
        for spec in catalogue(tables):
            reasons = Counter()
            latest = ''
            for day in axis:
                if not spec.applicable(role, day):
                    continue
                fact = facts.get((spec.key, role, day))
                if not fact:
                    reasons['no_record'] += 1
                    continue
                value, status, issue, evidence = fact
                if value is not None:
                    latest = max(latest, day.isoformat())
                reasons[status] += 1
                traces.append((spec.key, role, day.isoformat(), issue, evidence, status,
                               str(value) if value is not None else ''))
            total = sum(reasons.values())
            coverage[role][spec.key] = dict(required=total, satisfied=reasons['reported'],
                                            missing=total-reasons['reported'], statuses=dict(reasons),
                                            latest=latest, native_unit=spec.source_unit,
                                            output_scale=spec.divisor, display_unit=spec.unit)
    if (len(traces) != len(facts) or totals['input'] !=
            len(facts) + totals['outside'] + totals['structural'] + totals['superseded']):
        raise ValueError('Unaccounted national observation.')
    return facts, dict(coverage=coverage, totals=dict(totals), revisions=tuple(revisions), evidence=tuple(traces))


_INTERVAL = {
    'monthly': 'За месяц и на конец месяца',
    'quarterly': 'За квартал и на конец квартала',
    'annual': 'За год и на конец года',
}


def plan(indicators):
    """One physical row map for the index, frequency tabs and all jump destinations."""
    current, line = None, 6
    for spec in indicators:
        if current != spec.group:
            current = spec.group
            line += 1
            yield line, current, None
        line += 1
        yield line, current, spec


def rows(role, axes, facts, layout, coverage):
    if role:
        axis = axes[role]
        yield navigation()
        yield spacer()
        yield Row(('Макроэкономические данные · ' + TABS[role].lower(),), ('heading',), HEADER_HEIGHT, span=(0, 2))
        yield Row(('Потоки и остатки', _INTERVAL[role]), ('tag', 'text'), HEADER_HEIGHT, span=(1, 2))
        if any(spec and spec.publisher == 'Минфин России' for _, _, spec in layout):
            yield Row(('Государственные финансы', 'С начала года по конец отчётного периода'),
                      ('tag', 'text'), HEADER_HEIGHT, span=(1, 2))
        else:
            yield spacer()
        yield Row(('Показатель', 'Ведомство', 'Единица измерения', *axis),
                  ('head', 'head', 'head') + (role,) * len(axis), HEADER_HEIGHT)
    else:
        yield Row(('Макроэкономические данные',), ('title',), 34, span=(0, 4))
        yield Row(('Лист данных', None, None, None, 'Последняя дата'), ('head',) * 5, HEADER_HEIGHT, span=(1, 3))
        notes = ('Дата отражает последний заполненный период на листе.',
                 'У показателей справа указана самая поздняя дата среди трёх периодичностей.',
                 'Суммы меньше 0,5 млрд руб. могут отображаться как 0. Пропуски оставлены пустыми.')
        for (freq, tab), note in zip(TABS.items(), notes, strict=True):
            latest = max((item['latest'] for item in coverage[freq].values()), default='')
            yield Row((tab, note, None, None, as_date(latest)),
                      ('link', 'text', 'space', 'space', 'date'), HEADER_HEIGHT, link=target(tab), span=(1, 3))
        yield Row(('Показатель', *TABS.values(), 'Последняя дата'), ('head',) * 5, HEADER_HEIGHT)
    for line, group, spec in layout:
        if spec is None:
            yield Row((group,), ('group',), HEADER_HEIGHT, span=(0, 2 if role else 4), band=True)
            continue
        if not role:
            latest = tuple(coverage[freq][spec.key]['latest'] for freq in TABS)
            jumps = tuple((n, target(tab, f'B{line}')) for n, tab in enumerate(TABS.values(), 1))
            links = tuple(as_date(x) if x else 'Нет данных' for x in latest)
            yield Row((spec.title, *links, as_date(max(latest))),
                      ('subtitle', 'date_link', 'date_link', 'date_link', 'date'),
                      jumps=jumps, detail=True)
        else:
            style = 'odd' if line % 2 else 'even'
            values = tuple(facts.get((spec.key, role, day), (None,))[0] for day in axis)
            yield Row((spec.title, spec.publisher, spec.unit, *values),
                      ('subtitle', style + '_label', style + '_label'),
                      number=number_style(style, spec.source_unit), detail=True)


def _merge(tables, axes, checkpoint, country):
    if country is None and any(t['target'] != TARGET and t['target'] not in fiscal.TARGETS for t in tables):
        raise ValueError('Missing country projection for regional records.')
    facts, diagnostics = project(tables, axes, checkpoint)
    selected = ()
    if country is not None:
        additions, coverage, trace = country
        selected = tuple(coverage['monthly'])
        if facts.keys() & additions.keys():
            raise ValueError('Country series overlaps a native national observation.')
        facts.update(additions)
        for role in axes:
            diagnostics['coverage'][role].update(coverage[role])
        diagnostics['country'] = trace
    indicators = catalogue(tables, selected)
    if not indicators or not any(data[0] is not None for data in facts.values()):
        raise ValueError('No national records in scope.')
    layout = tuple(plan(indicators))
    entries = [dict(row=row, key=s.key, group=group, title=s.title, publisher=s.publisher,
                    unit=s.unit, roles=getattr(s, 'roles', tuple(TABS)),
                    source_unit=s.source_unit, source_scale=getattr(s, 'native_scale', s.divisor),
                    output_scale=s.divisor, admission='country_value' if s.key in selected else 'selected_source',
                    origin='country' if s.key in selected else 'native')
               for row, group, s in layout if s is not None]
    diagnostics.update(layout=entries, layout_sha256=layout_digest(entries))
    return facts, diagnostics, layout


def render(tables, through, checkpoint, country=None):
    import xlsxwriter
    from xlsxwriter.utility import xl_col_to_name
    axes = calendar(through)
    facts, diagnostics, layout = _merge(tables, axes, checkpoint, country)
    target = BytesIO()
    tabs = {None: TOC, **TABS}
    with xlsxwriter.Workbook(target, {'constant_memory': True, 'strings_to_formulas': False,
                                      'strings_to_urls': False}) as book:
        book.set_properties({'title': 'Макроэкономические данные', 'created': datetime(2000, 1, 1)})
        formats = styles(book)
        for role, name in tabs.items():
            content = rows(role, axes, facts, layout, diagnostics['coverage'])
            write(book.add_worksheet(name), content, formats, axes.get(role, ()),
                  role is None, checkpoint, national=True)
    data = target.getvalue()
    columns = tuple(xl_col_to_name(i) for i in range(max(9, len(axes['monthly']) + 4)))
    with ZipFile(BytesIO(data)) as archive:
        formats = inspect_layout(archive, list(tabs.values()))
        for i, (role, name) in enumerate(tabs.items(), 1):
            with archive.open(f'xl/worksheets/sheet{i}.xml') as part:
                expected = rows(role, axes, facts, layout, diagnostics['coverage'])
                verify_sheet(part, name, expected, columns, formats, checkpoint, {},
                             'E7' if role else 'A7', date_format=DATES.get(role, 'dd.mm.yyyy'))
    return {BOOK: data}, diagnostics
