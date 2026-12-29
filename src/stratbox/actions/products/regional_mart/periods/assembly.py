"""Assemble all representations from one selected set of observations."""
from __future__ import annotations

import json

from stratbox.domains.russia.fns.methods.products.requirements import PREPARED as REGISTER, SME, boundary
from stratbox.domains.russia.cbr.common.escrow import escrow_comparable
from stratbox.shared.reference.geography import ROWS, registry_digest
from stratbox.shared.time.reporting_dates import reporting_date

from .inputs import finance, real_economy
from .derived import derive
from ..contracts import BOOK_NAMES, INDEX_NAME, PREPARED_SCHEMA
from ..prepared import read_prepared
from .workbooks import render
from .publication import member_digest
from .qualification import assess_edition, decide_publication

_PREPARED = {
    'cbr.project_finance.escrow': ('escrow_balance', 'rub_million', 'next_month_start',
                                   'project_finance.escrow_balance_mln_rub'),
    SME: REGISTER[1:],
}


def _prepared(source, sink):
    """Only explicit geographic perimeters and qualified closing dates can enter the panel."""
    if source.target not in _PREPARED or not source.day:
        raise ValueError('Unbound prepared regional series.')
    metric, unit, basis, output = _PREPARED[source.target]
    period = (reporting_date(boundary(SME, source.day), 'next_month_start')
              if source.target == SME else reporting_date(source.day, basis))
    for item in read_prepared(source.data()):
        if item.metric_id != metric or item.unit != unit:
            raise ValueError('Prepared observation differs from its declared series.')
        row = next((r for r in ROWS if item.geo_id in (r.geo_id, r.existing_reference_id)
                    and r.perimeter_id == item.perimeter_id), None)
        if not row:
            raise ValueError('Unverified prepared geography or perimeter.')
        if metric == 'escrow_balance' and not escrow_comparable('escrow_balance_mln_rub', source.day):
            continue
        sink.emit(output, row.row_id, period, item.value, coordinate=item.source_coordinate,
                  status=item.status, raw=item.raw, source_date=source.day)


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


def delivery(matrix, folder, outcome, totals, *, assessment=None):
    if assessment is None:
        assessment = assess_edition(matrix, totals, totals.get('acquisition', {}))
    decision = decide_publication(assessment, allow_partial=True)
    if not decision.scope or outcome not in (decision.outcome, decision.execution):
        raise ValueError('The regional decision cannot authorize this staged set.')
    members = {}
    for role, name in BOOK_NAMES.items():
        matrix.checkpoint()
        members[name] = render(matrix, role, checkpoint=matrix.checkpoint)
    evidence = folder / 'observations.jsonl.gz'
    matrix.export(evidence)
    members[evidence.name] = evidence
    members['coverage.json'] = _json(dict(
        coverage=matrix.coverage, totals=totals, qualifications=matrix.qualifications,
        assessment=assessment.document(),
        warnings=dict(matrix.messages), rejected=matrix.rejected,
        unresolved=[dict(target=k[0], label=k[1], code=k[2], role=k[3],
                         as_of=k[4], reason=k[5], occurrences=n)
                    for k, n in sorted(matrix.unresolved.items())]))
    manifest = dict(schema='regional-period-edition', input_snapshot=matrix.snapshot_id,
                    registry_sha256=registry_digest(), profile=matrix.profile,
                    outcome=decision.outcome, scope=decision.scope, workbooks=BOOK_NAMES, rejected=matrix.rejected,
                    axes={k: [d.isoformat() for d in axis] for k, axis in matrix.axes.items()},
                    measures={role: [vars(s) for s in plan] for role, plan in matrix.plans.items()},
                    sources=[dict(key=s.key, target=s.target, issue=s.issue, basis=s.basis,
                                  name=s.name, schema=s.schema, sha256=s.sha256) for s in matrix.sources],
                    sha256={k: member_digest(v) for k, v in members.items()})
    members[INDEX_NAME] = _json(manifest)
    members['COMMITTED.json'] = _json(dict(index=INDEX_NAME, sha256=member_digest(members[INDEX_NAME])))
    return members
