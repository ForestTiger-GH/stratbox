"""Independent, reversible records for native non-lending survey sheets."""
from collections import defaultdict
from dataclasses import replace
import re

from stratbox.domains.russia.cbr.common.survey_roles import settings
from stratbox.domains.russia.cbr.methods.tables.statistics.matching import role
from stratbox.shared.data.codecs.identity import fingerprint
from stratbox.shared.data.datasets.statistical import RecordProfile, StatisticalTable
from stratbox.shared.data.space.statistical_csv import validate_table
from .survey_checks import pending, qualifiers
from .workbooks import _coverage, _coordinate


PROFILE = RecordProfile('cbr.survey.native', 'native', 'cbr.survey.v1', tuple("""
    coordinate period period_kind period_start period_end subject_namespace subject
    metric measure_kind perimeter value unit scale value_status source_status
    raw_token evidence_ref dimensions annotations
""".split()), ('coordinate',), (), 'value_status', ('origin', 'method', 'definition'),
    'statistical_csv', 'statistical_csv', 'exact', ('source',))


def _normalize(series, key, row):
    dims = dict(row['dimensions'])
    dims.update(qualifiers(series, key, row))
    status = row.get('source_status', row['value_status'])
    return dict(row, coordinate=_coordinate(row), dimensions=tuple(sorted(dims.items())),
                source_status=status, value_status='missing' if status in ('blank', 'dash') else status)


def _proof(series, key, rows, scope):
    return _coverage(rows, scope, ('sheet', 'period', 'unit'), pending(series, key, rows))


def verify(table):
    meta = table.semantics
    name = meta['sheet']
    if (table.kind != 'native' or not table.rows or table.key != PROFILE.key
            or table.issue != 'rolling' or table.edition != meta.get('source_sha256')
            or not re.fullmatch('[a-f0-9]{64}', table.edition)
            or table.origin != 'sha256:' + table.edition or table.method != PROFILE.schema
            or table.definition != fingerprint((PROFILE.schema, table.series, table.table))
            or role(settings()[table.series], name) != table.table
            or name not in meta['sheet_names']):
        raise ValueError('cbr.survey.identity_mismatch')
    for row in table.rows:
        if (dict(row['dimensions'])['source_sheet'] != name
                or not row['evidence_ref'].startswith(table.edition + ':' + name + '!')
                or _normalize(table.series, table.table, row) != dict(row)):
            raise ValueError('cbr.survey.row_mismatch')
    if (table.coverage.scope != 'full'
            and table.coverage.scope != fingerprint((tuple(sorted({r['period_end'] or r['period']
                                                                   for r in table.rows})), ()))):
        raise ValueError('cbr.survey.selection_mismatch')
    if table.coverage != _proof(table.series, table.table, table.rows, table.coverage.scope):
        raise ValueError('cbr.survey.coverage_mismatch')
    return validate_table(table)


def validate(inputs, settings, context):
    table = inputs['dataset']
    if table.series != settings.series_id:
        raise ValueError('cbr.survey.series_mismatch')
    return {'dataset': table, 'assessment': verify(table)}


def native_tables(dataset, *, failures=None):
    """Quarantine the whole affected worksheet, preserving valid independent siblings."""
    series = dataset.source_id
    identity = dataset.lineage[0]
    meta = dataset.semantics
    if (meta.get('source_identity') != identity.sha256 or dataset.issue_id not in ('', 'rolling')
            or series not in settings()):
        raise ValueError('cbr.survey.identity_mismatch')
    blocked = dict(meta.get('sheet_failures', {}))
    roster = meta['sheet_roles']
    for name, code in meta.get('sheet_findings', ()):
        if name in roster:
            blocked.setdefault(roster[name], code)
    groups = defaultdict(list)
    for row in dataset.rows:
        groups[dict(row['dimensions'])['source_sheet']].append(row)
    result = []
    for name, key in roster.items():
        if key in blocked:
            continue
        try:
            rows = tuple(_normalize(series, key, r) for r in groups[name])
            if ((name, key, 'candidate') not in meta['sheet_inventory']
                    or not rows or len({r['coordinate'] for r in rows}) != len(rows)):
                raise ValueError('cbr.survey.missing_or_duplicate')
            semantics = dict(source_size=identity.size, source_sha256=identity.sha256, sheet=name,
                             filename=meta.get('filename', ''),
                             sheet_names=tuple(item[0] for item in meta['sheet_inventory']))
            table = StatisticalTable('native', series, 'rolling', identity.sha256, key, rows,
                PROFILE.key, _proof(series, key, rows, 'full'), origin='sha256:' + identity.sha256,
                method=PROFILE.schema, definition=fingerprint((PROFILE.schema, series, key)),
                semantics=semantics)
            verify(table)
        except ValueError as exc:
            if failures is None:
                raise
            blocked[key] = str(exc) if str(exc).startswith('cbr.survey.') else 'cbr.survey.invalid_sheet'
            continue
        result.append(table)
    if failures is not None:
        failures.update(blocked)
    elif blocked:
        raise ValueError(next(iter(blocked.values())))
    return tuple(result)


def project_table(source, demand):
    if isinstance(source, StatisticalTable):
        source = (source,)
    elif not isinstance(source, tuple):
        source = native_tables(source)
    found = [t for t in source if t.table == demand.table and t.series == demand.series
             and t.issue == demand.issue and (not demand.edition or t.edition == demand.edition)]
    if len(found) != 1 or demand.profile != PROFILE.id or demand.regions:
        raise ValueError('cbr.survey.missing_or_ambiguous')
    table, = found
    verify(table)
    scope = fingerprint((demand.periods, ())) if demand.periods else 'full'
    if table.coverage.scope == scope:
        if demand.periods and set(demand.periods) != {r['period_end'] or r['period'] for r in table.rows}:
            raise ValueError('cbr.survey.period_missing')
        return table
    if table.coverage.scope != 'full':
        raise ValueError('cbr.survey.full_parent_required')
    rows = tuple(row for row in table.rows if (row['period_end'] or row['period']) in demand.periods)
    if set(demand.periods) != {row['period_end'] or row['period'] for row in rows}:
        raise ValueError('cbr.survey.period_missing')
    return replace(table, rows=rows, coverage=_proof(table.series, table.table, rows, scope))
