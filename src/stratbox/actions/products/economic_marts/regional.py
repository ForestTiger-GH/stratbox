"""Isolated regional projection with an independent, cell-addressable gap ledger."""
from __future__ import annotations

from collections import Counter
from contextlib import closing
from datetime import date
import gzip
import json
from pathlib import Path, PurePosixPath
from tempfile import TemporaryDirectory

from stratbox.domains.rosstat.common.national_display import TARGET
from ..regional_mart.contracts import BOOK_NAMES, DEFAULT_PROFILE
from ..regional_mart.periods.assembly import assemble
from ..regional_mart.periods.catalog import INDUSTRY, POPULATION
from ..regional_mart.periods.evidence import Matrix, Source, _NUMERIC, _applicable, _period, _scope_key
from ..regional_mart.periods.workbooks import render as workbook
from .snapshot import _day


def _sources(tables, directory):
    for i, item in enumerate(sorted(tables, key=lambda x: (x['target'], x['issue']))):
        target, issue = item['target'], item['issue']
        if target == TARGET:
            continue
        path = directory / f'{i}.csv'
        path.write_bytes(item['data'])
        day = None if target in (INDUSTRY, POPULATION) else _day(target, issue)
        yield Source(target, item['schema'], 'records', PurePosixPath(item['path']).name,
                     issue, path, day=day, key=item['path'], sha256=item['sha256'],
                     source_sha256=item.get('source_sha256', ''))


def _gaps(matrix, out):
    present = {source.target for source in matrix.sources}
    for role, sheets in matrix.plans.items():
        for spec in sheets:
            matrix.checkpoint()
            metric = spec.metric_id
            groups = {}
            for row in matrix.territories:
                if _applicable(spec, row):
                    groups.setdefault(_scope_key(spec, row), []).append(row.row_id)
            if role == 'monthly':
                cells = matrix.db.execute('SELECT territory, day, status, coordinate FROM cells WHERE metric=?',
                                          (metric,))
            else:
                cells = matrix.db.execute(
                    'SELECT territory, day, status, missing FROM periods WHERE frequency=? AND metric=?',
                    (role, metric))
            states = {(row, day): (status, ref) for row, day, status, ref in cells}
            counts = Counter()
            planned = 0
            for day in matrix.axes[role]:
                if not _period(spec, day, role, as_of=matrix.as_of):
                    continue
                stamp = day.isoformat()
                planned += len(groups)
                for group, rows in groups.items():
                    seen = [states[r, stamp] for r in rows if (r, stamp) in states]
                    if any(s in _NUMERIC for s, _ in seen):
                        continue
                    reason = ('missing_source' if not present.intersection(spec.targets) else
                              'no_record' if not seen else '+'.join(sorted({s for s, _ in seen})))
                    counts[reason] += 1
                    line = [role, spec.name, metric, group, rows, stamp, reason, seen]
                    out.write((json.dumps(line, ensure_ascii=False, separators=(',', ':')) + '\n').encode())
            control = matrix.coverage[role][metric]
            if planned != control['required'] or sum(counts.values()) != control['missing']:
                raise ValueError(f'Gap reconciliation failed for {role}/{metric}.')
            control.update(reasons=dict(counts), sheet=spec.name, targets=spec.targets)


def render(tables, through, as_of, identity, checkpoint):
    with TemporaryDirectory(prefix='regional-') as tmp:
        folder = Path(tmp)
        with closing(Matrix(folder, DEFAULT_PROFILE, through, identity, checkpoint, as_of=as_of)) as matrix:
            totals = assemble(matrix, _sources(tables, folder))
            if not totals['values']:
                raise ValueError('No usable regional records in the selected horizon.')
            gaps = folder / 'gaps.jsonl.gz'
            with gaps.open('wb') as stream, gzip.GzipFile(filename='', fileobj=stream, mode='wb',
                                                          compresslevel=4, mtime=0) as writer:
                _gaps(matrix, writer)
            evidence = folder / 'observations.jsonl.gz'
            matrix.export(evidence)
            books = {name: workbook(matrix, role, checkpoint=checkpoint) for role, name in BOOK_NAMES.items()}
            audit = dict(coverage=matrix.coverage, totals=totals,
                         sources=[(s.key, s.issue, s.sha256) for s in matrix.sources],
                         unresolved=[(tuple(map(str, k)), n) for k, n in matrix.unresolved.items()],
                         warnings=matrix.warnings, rejected=matrix.rejected,
                         qualifications=matrix.qualifications)
            return books, audit, {'gaps.jsonl.gz': gaps.read_bytes(), 'observations.jsonl.gz': evidence.read_bytes()}
