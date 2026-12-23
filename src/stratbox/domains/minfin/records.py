"""Fiscal matrix entry points shared by retained and in-memory consumers."""
from __future__ import annotations

import csv
from dataclasses import replace
from datetime import date, datetime
from hashlib import sha256
from io import StringIO
from pathlib import PurePosixPath
import re
from types import SimpleNamespace

from stratbox.domains.minfin.common.numbers import numeric_value
from stratbox.domains.minfin.common.periods import normalize_period
from stratbox.domains.minfin.methods.alignment.budget import align as _align
from stratbox.domains.minfin.methods.interpretation.budget import (
    interpret, line_metadata, observation, period_details, semantics,
)
from stratbox.domains.minfin.methods.tables.budget import extract as _extract
from stratbox.domains.minfin.methods.validation.budget import validate
from stratbox.domains.minfin.statistics.catalog import BINDINGS, MEMBERS, TABLES
from stratbox.domains.minfin.statistics.layouts import applicable, normalized
from stratbox.shared.data.assessment import Assessment
from stratbox.shared.data.datasets.models import SourceDataset

COMPACT = 'matrix'
_STEMS = {'minfin.fedbud': 'ANNEX3', 'minfin.conbud': 'ANNEX8',
          'minfin.subbud': 'ANNEX6', 'minfin.nwf': 'NWF'}
_FREQUENCIES = {'monthly': 'M', 'quarterly': 'Q', 'annual': 'Y'}


def table_roles(target):
    return ('fund',) if TABLES[target].family_id == 'minfin.nwf' else ('budget',)


def default_profile(target):
    return 'minfin.' + table_roles(target)[0]


def profiles(target):
    return (default_profile(target),)


def codes(target):
    return {binding.native_role: member for binding, member in zip(BINDINGS, MEMBERS)
            if binding.series == target}


def synonym(key):
    return None


def plan_fields(target, issue, members, profile=None):
    """Report the source lines needed for a measurement, independently of release."""
    selected = tuple(dict.fromkeys(members))
    known = {rule.code: rule for rule in TABLES[target].rows}
    fields = tuple(code for code in selected if code in known and applicable(known[code], issue.year))
    controls = ('1', '2', '5') if target == 'minfin.nwf.flows' else ('1', '2', '3')
    return dict(fields=fields, controls=tuple(code for code in controls if code not in fields),
                parser_controls=('line', 'period'), checks=('layout', 'balance'),
                profiles=profiles(target), gaps=tuple(code for code in selected if code not in fields))


def default_issue(target):
    if target not in TABLES:
        raise ValueError('minfin.table.source_mismatch')
    return 'rolling'


def candidate(target, day):
    # A measurement date cannot identify the release of a rolling matrix.
    return None


def check_issue(target, issue):
    if issue != default_issue(target):
        _stamp(issue)


def _stamp(issue):
    value = str(issue)
    if re.fullmatch(r'CAP-\d{8}T\d{6}Z', value):
        datetime.strptime(value, 'CAP-%Y%m%dT%H%M%SZ')
    elif date.fromisoformat(value).isoformat() != value:
        raise ValueError('minfin.issue_context_conflict')
    return value


def supplied_filename(target, issue):
    return TABLES[target].source_id + '.xlsx'


def filename(target, issue):
    settings = TABLES[target]
    stem = _STEMS[settings.family_id]
    return f'{_stamp(issue)}_{stem}-{_FREQUENCIES[settings.frequency]}.csv'


def recognize(path):
    item = PurePosixPath(str(path).replace('\\', '/'))
    try:
        stamp, _ = item.name.split('_', 1)
        for target, settings in TABLES.items():
            if item.name != filename(target, stamp):
                continue
            prefix = ('records', 'russia', 'authorities', 'minfin', settings.family_id.split('.')[1])
            parts = item.parts[:-1]
            if parts and tuple(parts[-len(prefix):]) != prefix[-len(parts):]:
                return None
            return target, stamp
    except (ValueError, TypeError):
        return None
    return None


def _context():
    return SimpleNamespace(parameters={}, checkpoint=lambda: None)


def extract(target, physical, *, issue='', context=None):
    """Use the same checked methods as the standard workbook operation."""
    settings = TABLES[target]
    ctx = context or _context()
    tables = _extract({'physical': physical}, settings, ctx)['tables']
    inputs = {'tables': tables}
    if issue and issue != 'rolling':
        inputs['issue'] = {'issue_id': issue}
    result = interpret(inputs, settings, ctx)
    return validate(result, settings, ctx)['dataset']


def align(dataset):
    return _align({'dataset': dataset}, TABLES[dataset.source_id], _context())['dataset']


def select(dataset, metrics=(), periods=()):
    """Restrict the returned observations without changing source chronology."""
    wanted = set(metrics or ())
    dates = set(map(str, periods or ()))
    if not wanted and not dates:
        return dataset
    rows = []
    observed, found = set(), set()
    for row in dataset.rows:
        aliases = {row['metric'], row['source_code']}
        when = {row['period_id'], row.get('period_end', row['period'])}
        if (wanted and not wanted & aliases) or (dates and not dates & when):
            continue
        rows.append(row)
        observed.update(aliases)
        found.update(when)
    if not rows or wanted - observed or dates - found:
        raise ValueError('minfin.table.reviewed_layout_mismatch')
    if len(rows) == len(dataset.rows):
        return dataset
    return replace(dataset, rows=tuple(rows), validation_certificates=(), history_membership=None,
                   semantics={**dataset.semantics, 'matrix_complete': False, 'filtered': True})


def _unit(rule):
    return ('bn ' if rule.scale != 1 else '') + rule.unit


def _token(row):
    status = row['value_status']
    if status == 'reported' and row['value'] is not None:
        return str(row['value'])
    if row['value'] is None:
        if status == 'dash':
            return '-'
        if status in ('not_applicable', 'missing', 'blank'):
            return ''
    raise ValueError('minfin.integration.numeric_value_invalid')


def _prefix(target):
    return ('line', 'indicator', 'unit') if table_roles(target) == ('fund',) else ('line', 'indicator')


def encode(dataset):
    """Write the full validated matrix. Refuse filtered and unresolved releases."""
    target = dataset.source_id
    settings = TABLES[target]
    if (type(dataset) is not SourceDataset or not dataset.rows or dataset.semantics.get('filtered')
            or dataset.semantics.get('omitted_source_codes')):
        raise ValueError('minfin.table.reviewed_layout_mismatch')
    rules = {rule.code: rule for rule in settings.rows}
    matrix = {}
    headings = {}
    for row in dataset.rows:
        code = row['source_code']
        key = row['period_id']
        rule = rules.get(code)
        if (rule is None or rule.metric != row['metric'] or rule.scale != row['scale']
                or rule.unit != row['unit'] or normalized(row['source_label']) != normalized(rule.label)):
            raise ValueError('minfin.dataset.reviewed_unit_mismatch')
        by_date = matrix.setdefault(code, {})
        if key in by_date:
            raise ValueError('minfin.dataset.duplicate_semantic_grain')
        by_date[key] = _token(row)
        if row['value_basis'] == 'stock' and settings.frequency == 'monthly':
            # Preserve a specific as-of day if the header provided one.
            if row['period'] != period_details(key, 'monthly', 'stock')['period']:
                if headings.setdefault(key, row['period']) != row['period']:
                    raise ValueError('minfin.dataset.period_basis_mismatch')
    dates = tuple(sorted({key for values in matrix.values() for key in values}))
    if not dates or any(set(by_date) != set(dates) for by_date in matrix.values()):
        raise ValueError('minfin.table.periods_ambiguous')
    output = StringIO(newline='')
    writer = csv.writer(output, lineterminator='\n')
    prefix = _prefix(target)
    writer.writerow([*prefix, *(headings.get(key, key) for key in dates)])
    for code, rule in rules.items():
        if code in matrix:
            unit = (_unit(rule),) if len(prefix) == 3 else ()
            writer.writerow([code, rule.label, *unit, *(matrix[code][key] for key in dates)])
    return output.getvalue().encode('utf-8')


def decode(target, data, *, issue=''):
    """Reconstruct statistical identity from the file alone, without origin claims."""
    settings = TABLES[target]
    if not isinstance(data, bytes) or len(data) > 16 * 1024 * 1024 or b'\x00' in data:
        raise ValueError('minfin.table.geometry_unsupported')
    reader = csv.reader(StringIO(data.decode('utf-8'), newline=''), strict=True)
    prefix = _prefix(target)
    offset = len(prefix)
    header = next(reader, ())
    if tuple(header[:offset]) != prefix or not 1 <= len(header) - offset <= 3000:
        raise ValueError('minfin.table.reviewed_layout_mismatch')
    headings = header[offset:]
    keys = tuple(normalize_period(value, settings.frequency) for value in headings)
    if keys != tuple(sorted(set(keys))):
        raise ValueError('minfin.table.periods_ambiguous')
    rules = {rule.code: rule for rule in settings.rows}
    digest = sha256(data).hexdigest()
    active, rows = {}, []
    for line, fields in enumerate(reader, 2):
        if len(fields) != len(header) or fields[0] not in rules or fields[0] in active:
            raise ValueError('minfin.table.reviewed_layout_mismatch')
        rule = rules[fields[0]]
        if fields[1] != rule.label or (offset == 3 and fields[2] != _unit(rule)):
            raise ValueError('minfin.table.reviewed_layout_mismatch')
        active[rule.code] = rule
        meta = line_metadata(settings, rule, rule.label, settings.rows)
        for index, key in enumerate(keys):
            token = fields[offset + index]
            number, status = numeric_value(token)
            if not applicable(rule, int(key[:4])):
                if token:
                    raise ValueError('minfin.table.reviewed_layout_mismatch')
                status = 'not_applicable'
            evidence = f'sha256:{digest}#line={line}&column={offset + index + 1}'
            rows.append(observation(meta, key, headings[index], number, status, token, evidence))
    required = {'2', '5'} if offset == 3 else {'1', '2', '3'}
    if not required.issubset(active):
        raise ValueError('minfin.table.reviewed_layout_mismatch')
    assessment = Assessment('complete', expected=tuple(active), observed=tuple(active),
                            qualifications=frozenset({'source.detached_csv'}))
    dataset = SourceDataset(target, tuple(rows), semantics(settings, tuple(active.values()), periods=keys),
                            issue_id=issue, assessment=assessment)
    if encode(dataset) != data:
        raise ValueError('minfin.table.reviewed_layout_mismatch')
    return validate({'dataset': dataset}, settings, _context())['dataset']
