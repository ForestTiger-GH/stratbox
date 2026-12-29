"""Typed CBR industry products. Keep native sectors and analytical aggregates distinct."""
from collections import defaultdict

from stratbox.domains.russia.cbr.calculations.industry.records import (
    DEBT, GEOGRAPHY, MEASURES, SCOPES, SHEETS, _fixed, _full_geography, verify,
)
from stratbox.domains.russia.cbr.methods.rendering.industries import _ORDER
from stratbox.domains.russia.cbr.methods.tables.corporate_lending.industry.schema import (
    CBR_0105A_DEBT_CORP_INDUSTRY_SPECS as SECTORS,
)
from stratbox.domains.russia.cbr.methods.views.industries import prepare


MEMBERS = {'apk': 'АПК', 'lpk': 'ЛПК'}
_ROLES = {spec.code: spec for spec in SECTORS}
_NAMES = {(measure, currency): title for measure, currency, title in _ORDER}


def _require(test):
    if not test:
        raise ValueError('cbr.product_industry_sheet_set_incomplete')


def check_native(table):
    from stratbox.domains.russia.cbr.methods.records.workbooks import verify as verify_native
    verify_native(table)
    _require(table.kind == 'native' and table.series in SHEETS and table.rows)
    _require(not table.coverage.pending_controls and 'workbook' in table.coverage.controls)
    _require(table.semantics.get('source_sha256') == table.edition and
             table.semantics.get('source') == ('industry_debt' if table.series == DEBT else 'industry_issuance'))
    fixed = _fixed(table.series, table.issue, table.table)
    for row in table.rows:
        spec = _ROLES.get(row['metric'])
        _require(spec is not None and row['metric_order'] == spec.order and
                 row['metric_label'] == spec.canonical_name_ru and
                 all(row[name] == value for name, value in fixed.items()))


def check_derived(table):
    verify(table)
    _require(table.semantics['use'] == 'regional' and 'wiki' in table.coverage.eligible_uses)


def history(tables, *, member=None, geography_policy='strict', geography_date=None, include_metadata=False):
    """One homogeneous role across complete sets of sheets, optionally across issues."""
    tables = tuple(tables)
    _require(bool(tables))
    series = tables[0].series
    member = member or tables[0].semantics.get('member')
    _require(member in MEMBERS or member in _ROLES)
    rows, editions, by_issue, geography = [], {}, defaultdict(set), {}
    for table in tables:
        _require(series == table.series and editions.setdefault(table.issue, table.edition) == table.edition)
        if member in MEMBERS:
            check_derived(table)
            _require(member == table.semantics['member'])
            sheet = table.semantics['parent_table']
            selected = [dict(row, metric_label=MEMBERS[member]) for row in table.rows]
        else:
            check_native(table)
            sheet = table.table
            selected = [row for row in table.rows if row['metric'] == member]
        _require(selected and sheet not in by_issue[table.issue])
        subjects = frozenset(row['subject'] for row in selected)
        _require(len(subjects) == len(selected) and geography.setdefault(table.issue, subjects) == subjects)
        by_issue[table.issue].add(sheet)
        rows.extend(selected)
    _require(all(sheets == set(SHEETS[series]) for sheets in by_issue.values()))
    return prepare(rows, dict(geography_policy=geography_policy, geography_date=geography_date,
                              include_metadata=include_metadata))


def issue(native_tables, derived_tables):
    """A complete publication-shaped view requires the matching 26 published columns."""
    native, derived = tuple(native_tables), tuple(derived_tables)
    _require(native and derived)
    first = native[0]
    _require(first.series in SHEETS)
    sheets = SHEETS[first.series]
    _require(len(native) == len(sheets) and set(t.table for t in native) == set(sheets))
    parents = {table.table: table for table in native}
    for table in native:
        check_native(table)
        _require((table.series, table.issue, table.edition, table.coverage.scope) ==
                 (first.series, first.issue, first.edition, 'full'))
    columns = {}
    for table in derived:
        check_derived(table)
        key = table.semantics['parent_table'], table.semantics['member']
        _require(key not in columns and key[0] in parents and table.parents[0] == parents[key[0]].identity
                 and (table.series, table.issue, table.edition) == (first.series, first.issue, first.edition))
        if key[0].startswith('overdue.'):
            _require(table.parents[1] == parents[key[0].replace('overdue.', 'debt.')].identity)
        columns[key] = table
    members = ('apk', 'lpk') if any(m == 'lpk' for _, m in columns) else ('apk',)
    _require(set(columns) == {(sheet, member) for sheet in sheets for member in members})
    roster = _full_geography()
    sectors = (*_ROLES, *members)
    headers = tuple(spec.canonical_name_ru for spec in SECTORS) + tuple(MEMBERS[m] for m in members)
    result = []
    for sheet in sheets:
        table = parents[sheet]
        matrix = {}
        for source in (table, *(columns[sheet, name] for name in members)):
            for row in source.rows:
                code = row['subject']
                _require(tuple(row[k] for k in GEOGRAPHY) == roster.get(code))
                key = code, row['metric']
                _require(key not in matrix)
                matrix[key] = row['value'], row['value_status']
        _require(len(matrix) == len(roster) * len(sectors))
        rows = tuple((name, kind, tuple(matrix[code, role] for role in sectors))
                     for code, name, kind, _, _ in roster.values())
        measure, currency = sheet.split('.')
        title = _NAMES[MEASURES[measure], SCOPES[currency]]
        label = {'debt': 'Задолженность', 'overdue': 'Просроченная задолженность',
                 'issued': 'Выдачи'}[measure]
        caption = f"{label} • {title} • {table.rows[0]['reference_period']} • млн руб."
        result.append((title, caption, rows))
    return dict(kind='prepared_industry_issue', issue=first.issue, edition=first.edition,
                headers=headers, native=len(SECTORS), members=members, sheets=tuple(result))
