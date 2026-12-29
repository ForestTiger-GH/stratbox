"""One reversible native table per qualified source sheet, before harmonisation."""
from collections import defaultdict
from dataclasses import replace
from datetime import date

from stratbox.domains.russia.cbr.common.workbooks import BOOKS
from stratbox.shared.data.codecs.identity import fingerprint
from stratbox.shared.data.datasets.statistical import RecordProfile, StatisticalCoverage, StatisticalTable
from stratbox.shared.data.space.statistical_csv import validate_table


_COLUMNS = tuple("""
    coordinate period period_kind period_start period_end reporting_date reference_period
    subject_namespace subject subject_label subject_kind subject_order subject_parent
    metric metric_label metric_order measure_kind perimeter value unit scale value_status
    principal source_status raw_token evidence_ref dimensions annotations source_sheet_title
    industry_source_name region_source_name
""".split())
PROFILE = RecordProfile('cbr.sheet.native', 'native', 'cbr.sheet.v1', _COLUMNS, ('coordinate',), (),
                        'value_status', ('origin', 'method', 'definition'), 'statistical_csv',
                        'statistical_csv', 'exact', ('source', 'regional', 'model_candidate'))


def _coordinate(row):
    if row['subject_namespace'] == 'cbr.source_row':
        from stratbox.domains.russia.cbr.methods.tables.statistics.matching import keys
        dims = dict(row['dimensions'])
        if 'source_hierarchy' in dims:
            return fingerprint((row['subject_namespace'], keys(dims['source_hierarchy'])[0],
                                dims.get('source_activity'), row['period'], row['perimeter']))
    return fingerprint((row['subject_namespace'], row['subject'], row['metric'], row['period'],
                        row['perimeter'], row['dimensions']))


def _coverage(rows, scope, controls, pending):
    states = defaultdict(list)
    for row in rows:
        states[row['value_status']].append(row['coordinate'])
    return StatisticalCoverage(scope, tuple(r['coordinate'] for r in rows),
        observed=tuple(states['reported']), missing=tuple(states['missing']),
        withheld=tuple(states['withheld']), disputed=tuple(states['disputed']),
        unavailable=tuple(states['unavailable']), controls=controls, pending_controls=pending,
        eligible_uses=('source',) if pending else PROFILE.eligible_uses)


def _industry(dims):
    measure = {'overdue_debt': 'overdue', 'debt': 'debt', 'new_loans': 'issued'}[dims['measure']]
    currency = {'total': 'total', 'rubles': 'rub',
                'foreign_currency_and_precious_metals': 'source_fx'}[dims['currency_scope']]
    return measure + '.' + currency


def _validate_time(book, role, row):
    window = row['period']
    for value in window if isinstance(window, tuple) else (window,):
        date.fromisoformat(str(value))
    if book.code == 'C16':
        header = row.get('annotations', {}).get('source_measurement_header', '').casefold().replace('ё', 'е')
        if ('задолжен' in header or not any(w in header for w in ('выда', 'предостав', 'объем кредит'))
                or row['measure_kind'] != 'flow' or not isinstance(window, tuple)):
            raise ValueError('cbr.sheet.flow_evidence_required')
    if role.startswith(('debt.', 'overdue.', 'balance.', 'acquired.', 'including_rights.')):
        if row.get('measure_kind') == 'flow':
            raise ValueError('cbr.sheet.balance_mismatch')


def _settings(book):
    from stratbox.domains.russia.cbr.series.corporate_lending._manifest import SERIES as corporate
    from stratbox.domains.russia.cbr.series.household_lending._manifest import SERIES as household
    from stratbox.domains.russia.cbr.series.funding._manifest import SERIES as funding
    record = next(s for s in (*corporate, *household, *funding) if s.id == book.series)
    return record.commands['command.table.interpret'].settings


def native_tables(dataset, *, failures=None):
    """Use one admitted interpretation. A bad block cannot certify its siblings."""
    book = BOOKS[dataset.source_id]
    identity = dataset.lineage[0]
    meta = dataset.semantics
    industry = book.layout == 'X'
    if industry and 'layout' in meta:
        meta = {**meta, **meta['layout']}
    roster = meta.get('sheet_roles')
    if meta.get('sheet_failures'):
        if failures is None:
            raise ValueError(next(iter(meta['sheet_failures'].values())))
        failures.update(meta['sheet_failures'])
    if not industry and not roster:
        from stratbox.domains.russia.cbr.methods.tables.statistics.matching import role
        settings = _settings(book)
        captions = {dict(row['dimensions'])['source_sheet'] for row in dataset.rows}
        roster = {name: role(settings, name) for name in captions}
        if len(set(roster.values())) != len(roster):
            raise ValueError('cbr.sheet.alias_collision')
    by_role, captions, blocked = defaultdict(list), defaultdict(set), defaultdict(set)
    for item in dataset.rows:
        row = dict(item)
        dimensions = dict(row['dimensions'])
        if industry:
            key = _industry(dimensions)
            sheet = row['evidence_ref'].split('#', 1)[1].rsplit('!', 1)[0]
        else:
            sheet = dimensions['source_sheet']
            key = roster.get(sheet)
        if key not in book.roles:
            continue
        captions[key].add(sheet)
        if row.get('scale') is None or row['unit'].startswith('source_'):
            blocked[key].add('unresolved_unit')
            continue
        try:
            _validate_time(book, key, row)
        except ValueError as exc:
            if failures is None:
                raise
            failures[key] = str(exc) if str(exc).startswith('cbr.sheet.') else 'cbr.sheet.invalid_time'
            continue
        row['coordinate'] = _coordinate(row)
        row.setdefault('source_status', row['value_status'])
        if row['value_status'] in ('dash', 'blank', 'unparsed'):
            row['value_status'] = 'missing'
        by_role[key].append(row)
    result = []
    for key in book.roles:
        rows = tuple(by_role[key])
        if failures is not None and key in failures:
            continue
        if not rows or len(captions[key]) != 1:
            if failures is not None and captions[key]:
                failures[key] = ('cbr.sheet.alias_collision' if len(captions[key]) != 1
                                 else 'cbr.sheet.unresolved_unit')
            continue
        if len({r['coordinate'] for r in rows}) != len(rows):
            if failures is None:
                raise ValueError('records.coordinate_mismatch')
            failures[key] = 'records.coordinate_mismatch'
            continue
        name, = captions[key]
        problems = blocked[key]
        problems.update(code for sheet, code in meta.get('sheet_findings', ()) if sheet == name)
        if industry or 'sheet_findings' not in meta:
            problems.update(map(str, dataset.assessment.findings))
        if industry:
            # Missing tokens and component disputes are qualified per operand below the book level.
            problems.difference_update(('missing_values', 'industry_subcomponent_exceeds_parent',
                                        'overdue_exceeds_debt', 'currency_components_do_not_match_total'))
        selected = meta.get('industry_selection')
        scope = fingerprint(selected) if selected else 'full'
        controls = ('sheet',) if not problems else ()
        if industry and not problems:
            controls += ('workbook',)
        coverage = _coverage(rows, scope, controls, tuple(problems))
        semantics = dict(meta, workbook_findings=tuple(map(str, dataset.assessment.findings)) if industry else (),
                         source_size=identity.size, source_sha256=identity.sha256,
                         sheet=name, sheet_names=meta.get('sheet_names') or (name,),
                         filename=meta.get('filename') or getattr(dataset.native, 'source_name', ''),
                         source_validation_scope=meta.get('source_validation_scope', scope),
                         industry_selection=selected)
        semantics.pop('sheet_failures', None)
        semantics.pop('sheet_roles', None)
        semantics.pop('sheet_findings', None)
        table = StatisticalTable('native', book.series, dataset.issue_id or 'rolling', identity.sha256,
            key, rows, PROFILE.key, coverage, origin='sha256:' + identity.sha256,
            method='cbr.sheet.' + book.layout, definition=fingerprint((PROFILE.schema, book.series, key)),
            semantics=semantics)
        validate_table(table)
        result.append(table)
    return tuple(result) if meta.get('source') == 'corporate_model_slice' else _controls(result)


def _controls(tables):
    from stratbox.domains.russia.cbr.calculations.arrears import compare
    indexed = {t.table: t for t in tables}
    for table in tables:
        if not table.table.startswith(('overdue.', 'district.overdue.')):
            continue
        principal = indexed.get(table.table.replace('overdue.', 'debt.'))
        problems = set(table.coverage.pending_controls)
        checks = table.coverage.controls
        rows, meta = [], dict(table.semantics)
        if principal is None or principal.coverage.pending_controls:
            problems.add('principal')
        else:
            meta['principal_identity'] = principal.identity
            for row, control in compare(principal, table):
                rows.append(dict(row, principal=control))
                if control is None:
                    problems.add('principal')
                elif (BOOKS[table.series].layout != 'X' and row['value'] is not None
                      and (control[0] is None or not 0 <= row['value'] <= control[0])):
                    problems.add('arrears_exceed_principal')
            if 'principal' not in problems:
                checks += ('principal',)
        values = tuple(rows) or table.rows
        cov = _coverage(values, table.coverage.scope, checks, tuple(problems))
        indexed[table.table] = replace(table, rows=values, coverage=cov, semantics=meta)
    return tuple(indexed.values())


def verify(table):
    import re
    book = BOOKS[table.series]
    if not re.fullmatch('[a-f0-9]{64}', table.edition) or book.rolling != (table.issue == 'rolling'):
        raise ValueError('cbr.sheet.identity_mismatch')
    if not book.rolling:
        date.fromisoformat(table.issue)
    if table.kind == 'derived':
        if table.table.startswith('overdue_share.'):
            from stratbox.domains.russia.cbr.calculations.arrears import verify_share
            verify_share(table)
            return validate_table(table)
        from stratbox.domains.russia.cbr.calculations.industry.records import verify as check, PROFILE as derived
        check(table, derived)
        return validate_table(table)
    if (table.table not in book.roles or not table.rows or table.key != PROFILE.key
            or table.edition != table.semantics.get('source_sha256')
            or table.origin != 'sha256:' + table.edition
            or table.definition != fingerprint((PROFILE.schema, table.series, table.table))
            or table.method != 'cbr.sheet.' + book.layout):
        raise ValueError('cbr.sheet.identity_mismatch')
    if book.layout != 'X':
        from stratbox.domains.russia.cbr.methods.tables.statistics.matching import role
        settings = _settings(book)
        heading = (table.rows[0].get('source_sheet_title')
                   or table.rows[0].get('annotations', {}).get('source_measurement_header', ''))
        if role(settings, table.semantics['sheet'], heading) != table.table:
            raise ValueError('cbr.sheet.role_mismatch')
    if book.layout == 'F' and table.semantics.get('source') != 'corporate_model_slice':
        from stratbox.domains.russia.cbr.methods.tables.statistics.districts import roster_reason
        if table.coverage.scope == 'full':
            reason = roster_reason(book, heading, table.rows)
            if reason == 'district_duplicate' or reason and reason not in table.coverage.pending_controls:
                raise ValueError('cbr.sheet.district_roster')
    if 'principal' in table.coverage.controls and not table.semantics.get('principal_identity'):
        raise ValueError('cbr.sheet.principal_required')
    for row in table.rows:
        dims = dict(row['dimensions'])
        if 'principal' in table.coverage.controls:
            evidence = row.get('principal')
            if not evidence or len(evidence) != 3 or table.edition not in evidence[2]:
                raise ValueError('cbr.sheet.principal_required')
        if (_coordinate(row) != row['coordinate'] or table.edition not in row['evidence_ref']
                or book.layout == 'X' and _industry(dims) != table.table
                or book.layout != 'X' and dims['source_sheet'] != table.semantics['sheet']):
            raise ValueError('cbr.sheet.row_mismatch')
        _validate_time(book, table.table, row)
    return validate_table(table)


def validate(inputs, settings, context):
    table = inputs['dataset']
    if table.series != settings.series_id:
        raise ValueError('cbr.sheet.series_mismatch')
    return {'dataset': table, 'assessment': verify(table)}


def project(table, periods, regions):
    """Periods address the actual point or inclusive end of the source interval."""
    if not periods and not regions:
        return table
    def endpoint(row):
        value = row['period']
        return str(value[-1] if isinstance(value, tuple) else value)

    def label(row):
        return dict(row['dimensions']).get('source_hierarchy', row['subject'])

    rows = tuple(row for row in table.rows if (not periods or endpoint(row) in periods)
                 and (not regions or row['subject'] in regions or label(row) in regions))
    if (not rows or set(periods) - {endpoint(r) for r in rows}
            or set(regions) - {name for row in rows for name in (row['subject'], label(row))}):
        raise ValueError('cbr.sheet.selection_missing')
    if table.kind != 'native' or table.coverage.scope != 'full':
        raise ValueError('cbr.sheet.full_parent_required')
    cov = _coverage(rows, fingerprint((periods, regions)), table.coverage.controls,
                    table.coverage.pending_controls)
    return replace(table, rows=rows, coverage=cov)
