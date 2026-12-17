"""Assemble all representations from one selected set of observations."""
from __future__ import annotations

import csv
from decimal import Decimal, InvalidOperation
from hashlib import sha256
from io import StringIO
import json

from stratbox.domains.cbr.common.escrow import escrow_comparable
from stratbox.shared.reference.geography import ROWS, registry_digest
from stratbox.shared.time.reporting_dates import reporting_date

from . import finance, real_economy
from .derived import derive
from .matrix import _ABSENT, _FIELDS, _PRESENT
from .profile import BOOK_NAMES, INDEX_NAME, PREPARED_SCHEMA, SHEETS
from .workbooks import render

_PREPARED = dict(escrow_balance='project_finance.escrow_balance_mln_rub',
                 sme_entities='fns.sme.cnt_total')


def _prepared(source, sink):
    """Only explicit geographic perimeters and qualified closing dates can enter the panel."""
    spec = next((s for s in SHEETS if s.series_id == source.target), None)
    if not spec or spec.metric_id not in _PREPARED or not source.day:
        raise ValueError('Unbound prepared regional series.')
    period = reporting_date(source.day, spec.date_basis)
    rows = csv.DictReader(StringIO(source.data().decode('utf-8-sig')), strict=True)
    if not rows.fieldnames or len(rows.fieldnames) != len(_FIELDS) or set(rows.fieldnames) != _FIELDS:
        raise ValueError('Invalid prepared regional columns.')
    for item in rows:
        if (None in item or None in item.values() or item['status'] not in _ABSENT | _PRESENT
                or len(item['source_coordinate']) > 1024 or not item['source_coordinate'].strip()
                or len(item['value']) > 80 or item['metric_id'] != spec.metric_id or item['unit'] != spec.unit
                or not item['geo_id'] or not item['source_coordinate']):
            raise ValueError('Prepared observation differs from its declared series.')
        row = next((r for r in ROWS if item['geo_id'] in (r.geo_id, r.existing_reference_id)
                    and r.perimeter_id == item['perimeter_id']), None)
        if not row:
            raise ValueError('Unverified prepared geography or perimeter.')
        try:
            value = Decimal(item['value']) if item['value'] else None
        except InvalidOperation:
            raise ValueError('Malformed prepared regional value.') from None
        if ((value is None) != (item['status'] in _ABSENT)
                or item['status'] == 'structural_zero' and value != 0
                or value is not None and (not value.is_finite() or value < 0 or value.adjusted() > 99
                    or value and value.adjusted() < -99
                    or spec.unit == 'count' and value != value.to_integral_value())):
            raise ValueError('Invalid prepared regional value.')
        if spec.metric_id == 'escrow_balance' and not escrow_comparable('escrow_balance_mln_rub', source.day):
            continue
        sink.emit(_PREPARED[spec.metric_id], row.row_id, period, value, coordinate=item['source_coordinate'],
                  status=item['status'], raw=item['value'], source_date=source.day)


def _extract(source, sink):
    if source.schema == PREPARED_SCHEMA:
        _prepared(source, sink)
    elif source.target in finance.TARGETS:
        finance.extract(source, sink)
    else:
        real_economy.extract(source, sink)


def _book(counts):
    return dict(values=sum(c['observed'] + c['calculated'] for c in counts),
                supplementary=sum(c['supplementary'] for c in counts),
                empty_sheets=sum(not (c['observed'] + c['calculated']) for c in counts),
                sheets_in_scope=sum(bool(c['satisfied']) for c in counts),
                required=sum(c['required'] for c in counts),
                satisfied=sum(c['satisfied'] for c in counts),
                sheets_with_data=sum(bool(c['observed'] + c['calculated']) for c in counts))


def assemble(matrix, sources):
    matrix.ingest(sources, _extract, isolate_layouts=True)
    derive(matrix)
    matrix.measure()
    books = {role: _book(data.values()) for role, data in matrix.coverage.items()}
    totals = {k: sum(book[k] for book in books.values()) for k in books['monthly']}
    return dict(**totals, books=books, rejected=len(matrix.rejected),
                sheets_per_book={role: len(plan) + 1 for role, plan in matrix.plans.items()})


def _json(obj):
    return json.dumps(obj, ensure_ascii=False, sort_keys=True, separators=(',', ':'), allow_nan=False).encode()


def _digest(data):
    if isinstance(data, bytes):
        return sha256(data).hexdigest()
    digest = sha256()
    with data.open('rb') as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b''):
            digest.update(chunk)
    return digest.hexdigest()


def delivery(matrix, folder, outcome, totals):
    members = {}
    for role, name in BOOK_NAMES.items():
        matrix.checkpoint()
        members[name] = render(matrix, role, checkpoint=matrix.checkpoint)
    evidence = folder / 'observations.jsonl.gz'
    matrix.export(evidence)
    members[evidence.name] = evidence
    members['coverage.json'] = _json(dict(
        coverage=matrix.coverage, totals=totals, qualifications=matrix.qualifications,
        warnings=dict(matrix.messages), rejected=matrix.rejected,
        unresolved=[dict(target=k[0], label=k[1], code=k[2], role=k[3],
                         as_of=k[4], reason=k[5], occurrences=n)
                    for k, n in sorted(matrix.unresolved.items())]))
    manifest = dict(schema='regional-period-edition', input_snapshot=matrix.snapshot_id,
                    registry_sha256=registry_digest(), profile=matrix.profile,
                    outcome=outcome, workbooks=BOOK_NAMES, rejected=matrix.rejected,
                    axes={k: [d.isoformat() for d in axis] for k, axis in matrix.axes.items()},
                    measures={role: [vars(s) for s in plan] for role, plan in matrix.plans.items()},
                    sources=[dict(key=s.key, target=s.target, issue=s.issue, basis=s.basis,
                                  name=s.name, schema=s.schema, sha256=s.sha256) for s in matrix.sources],
                    sha256={k: _digest(v) for k, v in members.items()})
    members[INDEX_NAME] = _json(manifest)
    members['COMMITTED.json'] = _json(dict(index=INDEX_NAME, sha256=_digest(members[INDEX_NAME])))
    return members
