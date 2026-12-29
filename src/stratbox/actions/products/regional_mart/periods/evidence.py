"""Sparse, temporary ledger. Keep dates, source coordinates and exact decimals until export."""
from __future__ import annotations

import gzip
import json
import sqlite3
from collections import Counter
from contextlib import contextmanager
from dataclasses import dataclass, field, replace
from datetime import date, timedelta
from decimal import Decimal
from functools import lru_cache
from pathlib import Path
from typing import Callable

from stratbox.domains.russia.cbr.common.escrow import escrow_comparable
from stratbox.domains.russia.fns.methods.products.requirements import LEGAL_METRICS, applicable
from stratbox.domains.russia.rosstat.common.population.editions import LAYOUTS as POPULATION_LAYOUTS
from stratbox.domains.russia.rosstat.methods.interpretation.regional_industry import INDUSTRY_EDITIONS
from stratbox.shared.errors import StratboxValueError
from stratbox.shared.reference.geography import ROWS, resolve_region
from stratbox.shared.time.aggregation import PeriodRule
from .catalog import INDUSTRY, OPENING, POPULATION, calendar, sheets_for


@dataclass(frozen=True)
class Source:
    target: str
    schema: str
    role: str
    name: str
    issue: str
    path: Path
    day: date | None = None
    basis: str = ''
    key: str = ''
    sha256: str = ''
    findings: tuple[str, ...] = ()
    source_sha256: str = ''
    table: object = None
    open_table: Callable[[], object] | None = field(default=None, compare=False, repr=False)
    siblings: tuple[Source, ...] = ()

    def loaded(self):
        if self.open_table is None:
            return self
        if self.table is not None or self.role != 'records':
            raise ValueError('regional.conflicting_table_input')
        return replace(self, table=self.open_table(), open_table=None, siblings=())

    def data(self):
        from hashlib import sha256
        payload = self.path.read_bytes()
        if self.sha256 and sha256(payload).hexdigest() != self.sha256:
            raise ValueError(f'Input changed during regional extraction: {self.name}')
        return payload


@lru_cache(maxsize=16384)
def _match(label, source, code, day, role):
    return resolve_region(label, source=source, code=code, as_of=day, role=role)


class Sink:
    def __init__(self, matrix, source, ordinal):
        self.matrix, self.source, self.ordinal = matrix, source, ordinal
        self.checkpoint = matrix.checkpoint
        self.months = matrix.axes['monthly']
        self.warn = matrix.warn
        self.registers = matrix.registers

    def sibling(self, source):
        if (source.target, source.issue, source.source_sha256, source.role) != (
                self.source.target, self.source.issue, self.source.source_sha256, 'records'):
            raise ValueError('regional.conflicting_sheet_edition')
        self.matrix.sources.append(source)
        return Sink(self.matrix, source, len(self.matrix.sources) - 1)

    def unresolved(self, label, code, role, day, reason):
        self.matrix.unresolved[(self.source.target, str(label), str(code), role, day, reason)] += 1

    def qualify(self, **details):
        self.matrix.qualifications.append(dict(target=self.source.target, issue=self.source.issue,
                                               key=self.source.key, **details))

    def row(self, label, *, code='', as_of=None, role=''):
        result = _match(label, self.source.target, code, as_of, role)
        if not result.row_id:
            when = as_of.isoformat() if as_of else self.source.issue
            self.unresolved(label, code, role, when, result.status)
        return result.row_id

    def emit(self, metric_id, row_id, period, value, *, coordinate, source_date=None,
             status='observed', method='direct', raw=''):
        matrix = self.matrix
        if self.source.target not in matrix.bindings.get(metric_id, ()):
            raise ValueError(f'Unbound measure for {self.source.target}: {metric_id}')
        if period.year < 2019 or period > self.months[-1]:
            return
        if period not in matrix.support:
            raise ValueError('Regional facts must refer to the end of a calendar month.')
        if not coordinate:
            raise ValueError('Missing source coordinate.')
        matrix.put(metric_id, row_id, period, value, status, self.ordinal, coordinate,
                   source_date or period, method, raw)


_KEYS = ('metric_id', 'row_id', 'period', 'value', 'status', 'source_index',
         'coordinate', 'source_date', 'method', 'raw')
_NUMERIC = {'observed', 'calculated', 'structural_zero'}
_BLANK = {'suppressed', 'unavailable', 'parse_error', 'not_applicable', 'unresolved_geography'}


class UnsupportedLayout(StratboxValueError):
    """Reviewed regional geometry was absent from an otherwise admitted original."""

    def __init__(self, reason):
        super().__init__('regional_mart.input_invalid', context={'reason': reason})


# Only explicitly reviewed publication-level layout failures can become a gap.
# Identity, unit, date and duplicate conflicts remain fatal, as do unknown codes.
_LAYOUT_CODES = frozenset({
    'cbr.escrow_table_unresolved', 'cbr.escrow_no_observations',
    'fns.source.part_i_workbook_unresolved', 'fns.source.source_only_part_ii_present',
    'fns.source.indicator_number_row_unresolved', 'fns.source.source_section_one_not_published',
    'fns.source.source_indicator_code_missing', 'fns.source.source_bankruptcy_columns_not_published',
    'fns.source.legal_kind_sheets_unexpected', 'fns.source.unreviewed_source_indicator',
    'fns.sme.record_not_object', 'fns.sme.source_date_format_changed',
    'rosstat.population_title_missing', 'rosstat.population_layout_unsupported',
    'rosstat.population_table_missing', 'rosstat.population_columns_unreviewed',
    'rosstat.population_code_system_unreviewed', 'rosstat.regional_index_edition_unsupported',
    'rosstat.regional_index_sheets_unreviewed', 'rosstat.regional_index_title_unreviewed',
    'rosstat.regional_index_basis_unreviewed', 'rosstat.regional_index_year_unreviewed',
    'rosstat.regional_index_period_unreviewed', 'rosstat.regional_index_row_unreviewed',
})
_LAYOUT_CONDITIONS = {
    'cbr.escrow_source_invalid': frozenset({
        'header_unresolved', 'sheet_unresolved', 'columns_short', 'headers_unknown',
        'indicators_insufficient', 'region_before_district', 'unexpected_row', 'rows_missing', 'total_missing',
    }),
    'cbr.corporate_table_invalid': frozenset({'sheets_empty', 'sheet_short', 'sheet_set'}),
}


def _layout_failure(source, error):
    if error.outcome != 'failed':
        return False
    if source.role == 'records':
        return (source.schema == 'source-observations.v1' and source.day is None
                and source.target.startswith('cbr.') and isinstance(error, UnsupportedLayout)
                and error.context.get('reason') in {'regional_flow_header_missing', 'regional_stock_evidence_missing'})
    if source.role != 'originals':
        return False
    if isinstance(error, UnsupportedLayout):
        return True
    if error.code.partition('.')[0] != source.target.partition('.')[0]:
        return False
    return (error.code in _LAYOUT_CODES
            or error.context.get('condition') in _LAYOUT_CONDITIONS.get(error.code, ()))


class Matrix:
    territories = ROWS
    row_ids = frozenset(r.row_id for r in ROWS)

    def __init__(self, directory, profile, end, snapshot_id, checkpoint, *, as_of=None, registers=None):
        self.as_of = as_of
        self.registers = registers
        self.profile, self.snapshot_id, self.checkpoint = profile, snapshot_id, checkpoint
        self.axes, self.sheets = calendar(end), sheets_for(profile)
        self.plans = {role: sheets_for(profile, role) for role in self.axes}
        self.flows = {s.metric_id for s in self.sheets if s.rule == PeriodRule.SUM}
        self.support = set(self.axes['monthly'])
        self.support.update(date(2019, i, 1) - timedelta(days=1) for i in range(2, 13))
        self.bindings = {s.metric_id: s.targets for s in self.sheets}
        self.unresolved, self.messages = Counter(), Counter()
        self.coverage = {}
        self.db = sqlite3.connect(Path(directory) / 'matrix.sqlite')
        self.db.execute('''CREATE TABLE cells (
            metric TEXT, territory TEXT, day TEXT, number TEXT, status TEXT, origin INTEGER,
            coordinate TEXT, asof TEXT, method TEXT, raw TEXT,
            PRIMARY KEY(metric,territory,day)) WITHOUT ROWID''')
        self.db.execute('''CREATE TABLE periods (
            frequency TEXT, metric TEXT, territory TEXT, start TEXT, day TEXT, number TEXT,
            status TEXT, method TEXT, inputs TEXT, missing TEXT,
            PRIMARY KEY(frequency,metric,territory,day)) WITHOUT ROWID''')
        self.sources = []
        self.rejected = []
        self.qualifications = []

    def close(self):
        self.db.close()

    def warn(self, message):
        self.messages[str(message)] += 1

    @property
    def warnings(self):
        # Put rejected issues first, including in clients with bounded warning previews.
        skipped = (f"Skipped {r['target']} {r['issue']} [{r['code']}] {r['name']}"
                   + (f" ({r['condition']})" if r['condition'] else '') for r in self.rejected)
        return (*skipped, *self.messages)

    @contextmanager
    def _publication(self, source):
        """A rejected issue cannot leave new facts, supersede old ones or leak diagnostics."""
        self.db.execute('SAVEPOINT publication')
        unresolved, messages = self.unresolved, self.messages
        self.unresolved, self.messages = Counter(), Counter()
        mark = len(self.qualifications)
        origin = len(self.sources)
        self.sources.append(source)
        try:
            yield Sink(self, source, origin)
            self.db.execute('RELEASE publication')
        except BaseException:
            del self.qualifications[mark:]
            del self.sources[origin:]
            if self.db.in_transaction:
                self.db.execute('ROLLBACK TO publication')
                self.db.execute('RELEASE publication')
            raise
        else:
            unresolved.update(self.unresolved)
            messages.update(self.messages)
        finally:
            self.unresolved, self.messages = unresolved, messages

    def ingest(self, sources, extract, *, isolate_layouts=False):
        if not self.db.in_transaction:
            self.db.execute('BEGIN')
        for source in sources:
            self.checkpoint()
            try:
                with self._publication(source) as sink:
                    extract(source, sink)
            except StratboxValueError as error:
                if not isolate_layouts or not _layout_failure(source, error):
                    raise
                condition = error.context.get('condition', error.context.get('reason', ''))
                self.rejected.append(dict(target=source.target, issue=source.issue, name=source.name,
                                          key=source.key, sha256=source.sha256, code=error.code,
                                          condition=condition))
        if self.unresolved:
            self.warn(f'Требуют проверки названия или состав территорий ({len(self.unresolved)}). См. coverage.json.')
        self.db.commit()

    def put(self, metric, row, period, value, status, origin, coordinate, asof, method, raw):
        if metric not in self.bindings or period not in self.support:
            raise ValueError(f'Unexpected regional measure or month: {metric} {period}.')
        if status == 'structural_zero' and value != 0:
            raise ValueError('Expected a numeric structural zero.')
        if row not in self.row_ids or status not in _NUMERIC | _BLANK or (value is None) != (status in _BLANK):
            raise ValueError(f'Invalid regional cell: {metric} {row} {period} {status}.')
        if value is not None:
            value = Decimal(str(value))
            if not value.is_finite():
                raise ValueError('Non-finite regional observation.')
            if metric in self.flows and value < 0:
                self.warn(f'Отрицательный поток исключён из расчёта · {metric} · {row} · {period}.')
                raw, value, status = str(value), None, 'parse_error'
        key = (metric, row, period.isoformat())
        fields = (*key, str(value) if value is not None else None, status, origin,
                  coordinate, asof.isoformat(), method, str(raw))
        try:
            self.db.execute('INSERT INTO cells VALUES (?,?,?,?,?,?,?,?,?,?)', fields)
        except sqlite3.IntegrityError:
            previous = self.db.execute(
                'SELECT * FROM cells WHERE metric=? AND territory=? AND day=?', key).fetchone()
            if previous == fields:
                return
            old = previous[5]
            if (old is None or origin is None or self.sources[old].target != self.sources[origin].target
                    or self.sources[old].issue >= self.sources[origin].issue):
                raise ValueError(f'Conflicting regional observations: {key}')
            if previous[3:5] != fields[3:5]:
                self.warn('Использованы уточнённые значения из более поздних публикаций.')
            self.db.execute('INSERT OR REPLACE INTO cells VALUES (?,?,?,?,?,?,?,?,?,?)', fields)

    def facts(self, metric_id, row_id, role='monthly'):
        if role not in self.axes:
            raise ValueError('Unknown regional frequency.')
        if role == 'monthly':
            records = self.db.execute(
                'SELECT day,number FROM cells WHERE metric=? AND territory=?', (metric_id, row_id))
        else:
            records = self.db.execute(
                'SELECT day,number FROM periods WHERE frequency=? AND metric=? AND territory=?',
                (role, metric_id, row_id))
        return {date.fromisoformat(d): Decimal(n) if n is not None else None for d, n in records}

    def values(self, metric_id, row_id, dates, role):
        series = self.facts(metric_id, row_id, role)
        return tuple(series.get(d) for d in dates)

    def measure(self):
        self.db.commit()
        self.coverage = {}
        self.source_dates = dict(self.db.execute('SELECT metric,MAX(asof) FROM cells GROUP BY metric'))
        for role, sheets in self.plans.items():
            visible = {day.isoformat() for day in self.axes[role]}
            self.coverage[role] = {s.metric_id: self._counts(s, role, visible) for s in sheets}

    def _counts(self, sheet, role, visible):
        self.checkpoint()
        metric = sheet.metric_id
        rows = {r.row_id: _scope_key(sheet, r) for r in ROWS if _applicable(sheet, r)}
        days = {d.isoformat() for d in self.axes[role] if _period(sheet, d, role, as_of=self.as_of)}
        required = len(set(rows.values())) * len(days)
        stats, latest, observed_through, satisfied = Counter(), '', '', set()
        latest_in_scope = ''
        if role == 'monthly':
            records = self.db.execute(
                'SELECT territory,day,status FROM cells WHERE metric=? AND day>=?',
                (metric, OPENING.isoformat()))
        else:
            records = self.db.execute(
                'SELECT territory,day,status FROM periods WHERE frequency=? AND metric=?',
                (role, metric))
        for row, day, status in records:
            if day not in visible:
                continue
            stats[status] += 1
            if status in _NUMERIC:
                latest = max(latest, day)
                if status in {'observed', 'structural_zero'}:
                    observed_through = max(observed_through, day)
                if row in rows and day in days:
                    satisfied.add((rows[row], day))
                    latest_in_scope = max(latest_in_scope, day)
        # Multiple reported perimeters can fulfil the same planned slot only once.
        supplemental = sum(stats[key] for key in _NUMERIC) - len(satisfied)
        return dict(required=required, satisfied=len(satisfied), missing=required-len(satisfied),
                    observed=stats['observed'] + stats['structural_zero'], calculated=stats['calculated'],
                    latest_in_scope=latest_in_scope, supplementary=supplemental,
                    native_unit=sheet.native_unit, native_scale=sheet.native_scale,
                    output_scale=sheet.output_scale, display_unit=sheet.unit,
                    latest=latest, last_direct=observed_through, source_date=self.source_dates.get(metric, ''),
                    statuses=dict(stats))

    def export(self, path):
        with path.open('wb') as stream, gzip.GzipFile(filename='', fileobj=stream, mode='wb',
                                                     compresslevel=5, mtime=0) as writer:
            for n, record in enumerate(self.db.execute('SELECT * FROM cells ORDER BY metric,territory,day')):
                if n % 2048 == 0:
                    self.checkpoint()
                entry = dict(zip(_KEYS, record))
                stamp = entry['period']
                entry['frequency'] = 'monthly'
                if entry['metric_id'] == 'industrial_production.ytd':
                    entry['period_start'] = stamp[:4] + '-01-01'
                    entry['frequency'] = 'year_to_date'
                else:
                    entry['period_start'] = stamp[:8] + '01'
                _line(writer, entry)
            query = 'SELECT * FROM periods ORDER BY frequency,metric,territory,day'
            for n, record in enumerate(self.db.execute(query)):
                if n % 2048 == 0:
                    self.checkpoint()
                role, metric, row, start, end, number, status, method, inputs, missing = record
                _line(writer, dict(frequency=role, metric_id=metric, row_id=row, period_start=start,
                                   period=end, value=number, status=status, method=method,
                                   inputs=json.loads(inputs), missing=json.loads(missing)))


def _line(writer, entry):
    writer.write((json.dumps(entry, ensure_ascii=False, separators=(',', ':')) + '\n').encode())


def _period(sheet, day, role='monthly', *, as_of=None):
    if sheet.metric_id.startswith('project_finance.'):
        issue = day + timedelta(days=1)
        if sheet.rule == PeriodRule.SUM and role != 'monthly':
            # Every contributing month must have a comparable flow definition.
            start = day.replace(month=1 if role == 'annual' else day.month - 2, day=1)
            issue = (start + timedelta(days=31)).replace(day=1)
        return escrow_comparable(sheet.metric_id.partition('.')[2], issue)
    if POPULATION in sheet.targets:
        # The axis is independent of receipt. Later unfilled years remain visible gaps.
        return day.month == 12 and day.year + 1 >= min(int(issue) for _, issue in POPULATION_LAYOUTS)
    if INDUSTRY in sheet.targets:
        return any(day.isoformat()[:7] <= issue and (as_of is None or issue < as_of.isoformat()[:7])
                   for issue in INDUSTRY_EDITIONS)
    if sheet.metric_id in LEGAL_METRICS:
        return applicable(sheet.metric_id, day + timedelta(days=1))
    return True


def _scope_key(sheet, row):
    # A single territorial slot may be reported at one of two explicit perimeters.
    # This affects completeness only. Values always retain their own display row.
    if sheet.metric_id.startswith(('fns.', 'project_finance.')):
        if row.perimeter_id in {'with-nao', 'without-nao'}:
            return 'arkhangelsk'
        if row.perimeter_id in {'with-khmao-yanao', 'without-khmao-yanao'}:
            return 'tyumen'
    return row.row_id


def _applicable(sheet, row):
    # Use a fixed common panel. Extra reporting territories stay visible as supplementary data.
    if row.display_order > 96:
        return False
    if 'rate_federal_district' in sheet.metric_id:
        return row.kind == 'federal_district'
    if (POPULATION in sheet.targets or sheet.metric_id.startswith('fns.sme.')) and row.kind != 'subject':
        return False
    return True
