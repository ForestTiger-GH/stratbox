"""Isolated regional projection with an independent, cell-addressable gap ledger."""
from __future__ import annotations

from collections import Counter
from contextlib import closing
from dataclasses import replace
from functools import partial
import gzip
import json
from pathlib import Path, PurePosixPath
from tempfile import TemporaryDirectory

from stratbox.domains.russia.rosstat.common.national_display import TARGET
from ..regional_mart.contracts import BOOK_NAMES, DEFAULT_PROFILE
from ..regional_mart.periods.assembly import assemble
from ..regional_mart.periods.catalog import INDUSTRY, POPULATION
from ..regional_mart.periods.evidence import Matrix, Source, _NUMERIC, _applicable, _period, _scope_key
from ..regional_mart.periods.workbooks import render as workbook
from .snapshot import GROUP, _day, fiscal, payload


def _restore(item):
    from stratbox.domains.russia.cbr.calculations.industry.records import PROFILE as industry
    from stratbox.domains.russia.cbr.methods.records.workbooks import PROFILE as sheet, verify as check_bank
    from stratbox.domains.russia.fns.common.record_profiles import PROFILES
    from stratbox.domains.russia.fns.methods.records.validate import verify as check_register
    from stratbox.shared.data.space.statistical_csv import verify_group
    descriptor = item['descriptor']
    profile = {sheet.id: sheet, industry.id: industry, **PROFILES}[descriptor['profile_id']]
    group = dict(data=payload(item), descriptor=descriptor, identity=item['group_identity'])
    table = verify_group(group, profile, 'full', purpose='regional')['dataset']
    if table.coverage.pending_controls:
        raise ValueError('Unresolved checks on a selected statistical table.')
    if table.series.startswith('cbr.'):
        check_bank(table)
    else:
        check_register(table)
    return table


def _sources(tables, directory):
    groups = {}
    for i, item in enumerate(sorted(tables, key=lambda x: (x['target'], x['issue'], x['path']))):
        target, issue = item['target'], item['issue']
        if target == TARGET or target in fiscal.TARGETS:
            continue
        path = directory / f'{i}.csv'
        loader = None
        if item['schema'] == GROUP:
            loader = partial(_restore, item)
        else:
            path.write_bytes(payload(item))
        day = None if target in (INDUSTRY, POPULATION) else _day(target, issue)
        source = Source(target, item['schema'], 'records', PurePosixPath(item['path']).name,
                        issue, path, day=day, key=item['path'], sha256=item['sha256'],
                        source_sha256=item.get('source_sha256', ''), open_table=loader)
        if loader and target.startswith('fns.'):
            source = source.loaded()
        if loader and target.startswith('cbr.') and day is None:
            groups.setdefault((target, issue), []).append(source)
        else:
            yield source
    for siblings in groups.values():
        yield replace(siblings[0], siblings=tuple(siblings[1:]))


def _gaps(matrix, out):
    present = {source.target for source in matrix.sources}
    failed = {item['target'] for item in matrix.rejected}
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
                    reason = ('rejected_source' if failed.intersection(spec.targets) and not seen else
                              'missing_source' if not present.intersection(spec.targets) else
                              'no_record' if not seen else '+'.join(sorted({s for s, _ in seen})))
                    counts[reason] += 1
                    line = [role, spec.name, metric, group, rows, stamp, reason, seen]
                    out.write((json.dumps(line, ensure_ascii=False, separators=(',', ':')) + '\n').encode())
            control = matrix.coverage[role][metric]
            if planned != control['required'] or sum(counts.values()) != control['missing']:
                raise ValueError(f'Gap reconciliation failed for {role}/{metric}.')
            control.update(reasons=dict(counts), sheet=spec.name, targets=spec.targets)


def render(tables, through, as_of, identity, checkpoint, *, include_books=True):
    with TemporaryDirectory(prefix='regional-') as tmp:
        folder = Path(tmp)
        with closing(Matrix(folder, DEFAULT_PROFILE, through, identity, checkpoint, as_of=as_of)) as matrix:
            totals = assemble(matrix, _sources(tables, folder))
            if include_books and not totals['values']:
                raise ValueError('No usable regional records in the selected horizon.')
            gaps = folder / 'gaps.jsonl.gz'
            with gaps.open('wb') as stream, gzip.GzipFile(filename='', fileobj=stream, mode='wb',
                                                          compresslevel=4, mtime=0) as writer:
                _gaps(matrix, writer)
            evidence = folder / 'observations.jsonl.gz'
            matrix.export(evidence)
            books = {}
            if include_books:
                books = {name: workbook(matrix, role, checkpoint=checkpoint) for role, name in BOOK_NAMES.items()}
            audit = dict(coverage=matrix.coverage, totals=totals,
                         sources=[(s.key, s.issue, s.sha256) for s in matrix.sources],
                         unresolved=[(tuple(map(str, k)), n) for k, n in matrix.unresolved.items()],
                         warnings=matrix.warnings, rejected=matrix.rejected,
                         qualifications=matrix.qualifications)
            return books, audit, {'gaps.jsonl.gz': gaps.read_bytes(), 'observations.jsonl.gz': evidence.read_bytes()}
