"""One dated binding set feeds lookup, the parser plan and both CSV directions."""
from datetime import date

from stratbox.domains.russia.fns.common.calendars import day
from stratbox.domains.russia.fns.common.indicators import COUNTERS, LEGAL, SME, MEMBERS, SYNONYMS
from stratbox.domains.russia.fns.common.mappings import CATEGORY, PARTITIONS, PREFIXES, MEASURE_ORDER, epoch, mapping
from stratbox.shared.data.harmonisation.specs import ExtractionSpec, FieldBinding
from stratbox.shared.errors import StratboxValueError


SPANS = {
    'A': ('2012-01-01', '2013-04-01'), 'B': ('2013-05-01', '2019-02-01'),
    'C1': ('2019-03-01', '2021-01-01'), 'C2': ('2021-02-01', '2023-01-01'),
    'C3': ('2023-02-01', '2026-12-01'),
}
CHECKS = {'Q1': ('M02', 'M04', 'M05', 'M06'), 'Q2': ('M03', 'M07', 'M08', 'M09'),
          'Q3': ('M01', 'M02', 'M03'), 'Q4': ('M01', 'M04', 'M05', 'M06', 'M07', 'M08', 'M09')}
OPERANDS = {'M02': CHECKS['Q1'][1:], 'M03': CHECKS['Q2'][1:],
            'M10': ('M04', 'M07'), 'M11': ('M05', 'M08'), 'M12': ('M06', 'M09')}


def _columns():
    for layout, (start, _) in SPANS.items():
        for prefix, measure in PREFIXES[layout].items():
            for physical, kind in CATEGORY[layout].items():
                role = prefix + '_' + physical
                code = 'Y' + str(MEASURE_ORDER.index(measure) + 1)
                yield layout, role, (code if kind == '1000' else code + '.' + kind), mapping(start, role)[0]
    for i, (role, alias, _, _) in enumerate(COUNTERS, 1):
        yield 'register', role, f'M{i:02}', alias


COLUMNS = tuple(_columns())


def _binding(layout, role, code):
    legal = layout != 'register'
    item = MEMBERS[code]
    return FieldBinding(LEGAL if legal else SME, 'main' if legal else 'statistics',
        'legal-entities' if legal else 'counters', layout, role, 'count', 1, item.indicator_id,
        item.indicator_id + '.v1',
        tuple(map(day, SPANS[layout])) if legal else (date(2016, 8, 1), None),
        dimension_values=item.dimension_values, calendar_rule='first' if legal else 'following_first',
        territory_rule='published_perimeter',
        restrictions=('unknown_accumulation_interval',) if code.startswith('Y3') else ())


BINDINGS = tuple(_binding(layout, role, code) for layout, role, code, _ in COLUMNS)
EXTRACTIONS = tuple(ExtractionSpec(layout,
    {alias: role for name, role, _, alias in COLUMNS if layout == name},
    sheets=tuple(CATEGORY.get(layout, ())), sections=('I',) if layout in SPANS else (),
    layout_guards=('printed_codes', 'entity_counts') if layout in SPANS else ('integer_counters',),
    native_dates=('source_date',) if layout in SPANS else ('stat_date',),
    controls=tuple(CHECKS) if layout == 'register' else ('country',))
    for layout in (*SPANS, 'register'))


def profiles(series):
    if series == LEGAL:
        return ('R1', 'R2')
    if series == SME:
        return ('R3', 'R4', 'R5')
    raise StratboxValueError('statistics.unknown_source')


def default_profile(series):
    return profiles(series)[-1]


def columns(series, issue, profile=None):
    actual = day(issue)
    profile = profile or default_profile(series)
    if profile not in profiles(series):
        raise StratboxValueError('statistics.profile_invalid')
    if series == LEGAL:
        if actual.day != 1 or not date(2012, 1, 1) <= actual <= date(2026, 12, 1):
            return {}
        layout = epoch(actual)
    else:
        if actual != date(2016, 8, 1) and (actual.day != 10 or actual < date(2016, 9, 10)):
            return {}
        layout = 'register'
    return {role: (code, alias) for tag, role, code, alias in COLUMNS if tag == layout
            and (profile != 'R1' and actual != date(2019, 6, 1) or '.' not in code)
            and (profile != 'R3' or code in CHECKS['Q1'])
            and (profile != 'R4' or code in CHECKS['Q4'])}


def plan_fields(series, issue, members=(), profile=None):
    available = columns(series, issue, profile)
    names = {name: raw for raw, pair in available.items() for name in (raw, *pair)}
    selected, gaps = set(), []
    if not available:
        gaps.append('unreviewed_issue')
    for item in members or tuple(available):
        name = SYNONYMS.get(item.casefold(), item)
        for key in OPERANDS[name] if name in ('M10', 'M11', 'M12') else (name,):
            if key in names:
                selected.add(names[key])
            else:
                gaps.append(key)
    requested = {available[key][0] for key in selected}
    controls, checks, parser_controls = set(), [], set()
    if series == SME:
        for check, group in CHECKS.items():
            if set(group) <= names.keys() and (set(group) <= requested or
                    check in ('Q1', 'Q2') and requested.intersection(group)
                    or check == 'Q4' and ('M01' in requested or profile == 'R4' and requested)):
                checks.append(check)
                controls.update(names[key] for key in group)
    elif selected:
        checks.extend(('country', 'orientation'))
        # These auxiliary sheets are needed only at the physical workbook entrance.
        # A compact R1 replay can reuse the resulting evidence without the sheets.
        partition = PARTITIONS[epoch(day(issue))]
        for role in selected:
            prefix, kind = role.split('_')
            if kind in partition and day(issue) != date(2019, 6, 1):
                parser_controls.update(prefix + '_' + item for item in partition)
        if parser_controls:
            checks.append('partition')
    return dict(fields=tuple(key for key in available if key in selected),
                controls=tuple(key for key in available if key in controls - selected),
                parser_controls=tuple(sorted(parser_controls - selected)),
                gaps=tuple(dict.fromkeys(gaps)), checks=tuple(checks),
                profiles=tuple(p for p in profiles(series) if not gaps and
                               selected | controls <= columns(series, issue, p).keys()))
