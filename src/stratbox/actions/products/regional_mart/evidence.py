"""Sparse, temporary ledger. Keep dates, source coordinates and exact decimals until export."""
from __future__ import annotations

import gzip
import json
import sqlite3
from collections import Counter
from dataclasses import dataclass
from datetime import date, timedelta
from decimal import Decimal
from functools import lru_cache
from pathlib import Path

from stratbox.shared.reference.geography import ROWS, resolve_row
from .catalog import BANK, OPENING, POPULATION, calendar, sheets_for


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

    def data(self):
        from hashlib import sha256
        payload = self.path.read_bytes()
        if self.sha256 and sha256(payload).hexdigest() != self.sha256:
            raise ValueError(f'Input changed during regional extraction: {self.name}')
        return payload


@lru_cache(maxsize=16384)
def _match(label, source, code, day, role):
    return resolve_row(label, source=source, code=code, as_of=day, role=role)


class Sink:
    def __init__(self, matrix, source, ordinal):
        self.matrix, self.source, self.ordinal = matrix, source, ordinal
        self.checkpoint = matrix.checkpoint
        self.months = matrix.axes['monthly']
        self.warn = matrix.warn

    def row(self, label, *, code='', as_of=None, role=''):
        result = _match(label, self.source.target, code, as_of, role)
        if result is None:
            self.matrix.unresolved[(self.source.target, str(label), str(code), role)] += 1
        return result

    def emit(self, metric_id, row_id, period, value, *, coordinate, source_date=None,
             status='observed', method='direct', raw=''):
        matrix = self.matrix
        if self.source.target not in matrix.bindings.get(metric_id, ()):
            raise ValueError(f'Unbound measure for {self.source.target}: {metric_id}')
        if period.year < 2019 or period > self.months[-1] and self.source.target != BANK:
            return
        if self.source.target != BANK and period not in matrix.support:
            raise ValueError('Regional facts must refer to the end of a calendar month.')
        if not coordinate:
            raise ValueError('Missing source coordinate.')
        matrix.put(metric_id, row_id, period, value, status, self.ordinal, coordinate,
                   source_date or period, method, raw)


_KEYS = ('metric_id', 'row_id', 'period', 'value', 'status', 'source_index',
         'coordinate', 'source_date', 'method', 'raw')
_NUMERIC = {'observed', 'calculated', 'structural_zero', 'estimated'}
_BLANK = {'suppressed', 'unavailable', 'parse_error', 'not_applicable', 'unresolved_geography'}


class Matrix:
    territories = ROWS
    row_ids = frozenset(r.row_id for r in ROWS)

    def __init__(self, directory, profile, end, snapshot_id, checkpoint):
        self.profile, self.snapshot_id, self.checkpoint = profile, snapshot_id, checkpoint
        self.axes, self.sheets = calendar(end), sheets_for(profile)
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
        self.sources = []

    def close(self):
        self.db.close()

    def warn(self, message):
        self.messages[str(message)] += 1

    @property
    def warnings(self):
        return tuple(self.messages)

    def ingest(self, sources, extract):
        for ordinal, source in enumerate(sources):
            self.checkpoint()
            self.sources.append(source)
            extract(source, Sink(self, source, ordinal))
        if self.unresolved:
            self.warn(f'Unresolved regional labels or perimeters: {len(self.unresolved)}. See coverage.json.')
        self.db.commit()

    def put(self, metric, row, period, value, status, origin, coordinate, asof, method, raw):
        if row not in self.row_ids or status not in _NUMERIC | _BLANK or (value is None) != (status in _BLANK):
            raise ValueError(f'Invalid regional cell: {metric} {row} {period} {status}.')
        if value is not None:
            value = Decimal(str(value))
            if not value.is_finite():
                raise ValueError('Non-finite regional observation.')
        key = (metric, row, period.isoformat())
        fields = (*key, str(value) if value is not None else None, status, origin,
                  coordinate, asof.isoformat(), method, str(raw))
        try:
            self.db.execute('INSERT INTO cells VALUES (?,?,?,?,?,?,?,?,?,?)', fields)
        except sqlite3.IntegrityError:
            old, previous = self.db.execute(
                'SELECT number,origin FROM cells WHERE metric=? AND territory=? AND day=?', key).fetchone()
            if old is not None and value is None:
                return
            if old is not None and value != Decimal(old):
                if (previous is None or origin is None or self.sources[previous].target != self.sources[origin].target
                        or self.sources[previous].issue >= self.sources[origin].issue):
                    raise ValueError(f'Conflicting regional observations: {key}')
                self.warn('Revised observations selected from later releases.')
            self.db.execute('INSERT OR REPLACE INTO cells VALUES (?,?,?,?,?,?,?,?,?,?)', fields)

    def calculate(self, metric_id, row_id, period, value, *, method, inputs):
        coordinate = json.dumps([(m, d.isoformat()) for m, d in inputs], separators=(',', ':'))
        self.put(metric_id, row_id, period, value, 'calculated' if value is not None else 'parse_error',
                 None, coordinate, period, method, '')

    def facts(self, metric_id, row_id):
        return {date.fromisoformat(d): Decimal(n) if n is not None else None for d, n in self.db.execute(
            'SELECT day,number FROM cells WHERE metric=? AND territory=?', (metric_id, row_id))}

    def values(self, metric_id, row_id, dates):
        series = self.facts(metric_id, row_id)
        return tuple(series.get(d) for d in dates)

    def estimate_offices(self):
        """A missing row in a newer snapshot interrupts the series. Never chain estimates."""
        from bisect import bisect_left
        days = sorted({s.day for s in self.sources if s.target == BANK and s.day})
        if not days:
            return
        for metric, targets in self.bindings.items():
            if BANK not in targets:
                continue
            self.checkpoint()
            for row in self.row_ids:
                history = self.facts(metric, row)
                if not history:
                    continue
                for d in self.axes['monthly']:
                    if d in history or d < days[0]:
                        continue
                    idx = bisect_left(days, d)
                    prior = days[idx-1] if idx else None
                    following = days[idx] if idx < len(days) else None
                    if prior and history.get(prior) is not None and d not in days:
                        observed = prior
                    elif (following and (following-d).days <= 7 and history.get(following) is not None
                          and prior not in history):
                        observed = following
                    else:
                        continue
                    self.put(metric, row, d, history[observed], 'estimated', None, observed.isoformat(),
                             observed, 'carry_forward' if observed < d else 'retrospective_7d', '')

    def measure(self):
        self.db.commit()
        for sheet in self.sheets:
            self.checkpoint()
            metric = sheet.metric_id
            rows = {r.row_id for r in ROWS if _applicable(sheet, r)}
            days = {d.isoformat() for d in self.axes['monthly'] if _period(sheet, d)}
            stats, latest, satisfied = Counter(), '', 0
            for row, day, status in self.db.execute(
                    'SELECT territory,day,status FROM cells WHERE metric=? AND day>=?',
                    (metric, OPENING.isoformat())):
                if day not in days:
                    continue
                stats[status] += 1
                if status in _NUMERIC:
                    if status in {'observed', 'structural_zero'}:
                        latest = max(latest, day)
                    if row in rows and status != 'estimated':
                        satisfied += 1
            self.coverage[metric] = dict(required=len(rows)*len(days), satisfied=satisfied,
                                         observed=stats['observed']+stats['structural_zero'],
                                         calculated=stats['calculated'], estimated=stats['estimated'],
                                         latest=latest, statuses=dict(stats))

    def export(self, path):
        with path.open('wb') as stream, gzip.GzipFile(filename='', fileobj=stream, mode='wb',
                                                     compresslevel=5, mtime=0) as writer:
            for n, record in enumerate(self.db.execute('SELECT * FROM cells ORDER BY metric,territory,day')):
                if n % 2048 == 0:
                    self.checkpoint()
                line = json.dumps(dict(zip(_KEYS, record)), ensure_ascii=False, separators=(',', ':'))
                writer.write((line+'\n').encode())


def _period(sheet, day):
    if POPULATION in sheet.targets:
        return day.month == 12
    return not (sheet.metric_id == 'fns.1yur.all.bankruptcy_proceedings' and day.year < 2021)


def _applicable(sheet, row):
    if row.display_order > 100:
        return False
    if 'rate_federal_district' in sheet.metric_id:
        return row.kind == 'federal_district'
    if BANK in sheet.targets and row.kind in {'country', 'federal_district'}:
        return False
    if sheet.metric_id.startswith('credit.apk.') and row.display_order > 96:
        return False
    return True
