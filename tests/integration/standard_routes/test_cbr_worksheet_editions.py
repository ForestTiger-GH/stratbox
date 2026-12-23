"""Offline release checks against reviewed, individually identified publisher files."""
from decimal import Decimal
from hashlib import sha256
import json
import os
from pathlib import Path
from time import perf_counter
import tracemalloc

import pytest

from stratbox.sdk import DataSpace
from stratbox.sdk.analytical import cbr_workbooks as books


def _cases():
    path = os.environ.get('STRATBOX_CBR_WORKBOOK_CASES')
    if not path:
        return [pytest.param(None, marks=pytest.mark.skip(reason='No reviewed CBR corpus supplied'))]
    manifest = Path(path)
    cases = json.loads(manifest.read_text(encoding='utf-8'))
    if not cases:
        raise ValueError('The CBR qualification manifest is empty')
    return [pytest.param((manifest.parent, case), id=case['series'] + '-' + case['sha256'][:12])
            for case in cases]


def _exercise(space, case, payload, tables):
    request = books.request(case['series'], issue=case['issue'], tables=tables, material=payload,
                            filename=Path(case['file']).name, edition=case['sha256'])
    tracing = tracemalloc.is_tracing()
    if not tracing:
        tracemalloc.start()
    start = perf_counter()
    try:
        with space.run(request) as run:
            assert run.outcome == 'succeeded', run.coverage()
            values = {key: run.goal(key).output('dataset') for key in tables}
        measurements = dict(seconds=perf_counter() - start, rows=sum(len(t.rows) for t in values.values()),
                            peak_python_bytes=None if tracing else tracemalloc.get_traced_memory()[1],
                            identities={key: t.identity for key, t in values.items()})
    finally:
        if not tracing:
            tracemalloc.stop()
    assert not space.store.list()
    return values, measurements


@pytest.mark.parametrize('reviewed', _cases())
def test_qualified_edition(reviewed, tmp_path, record_property):
    root, case = reviewed
    payload = (root / case['file']).read_bytes()
    assert sha256(payload).hexdigest() == case['sha256']
    probe = books.inspect_workbook(case['series'], payload)
    record_property('census', json.dumps(probe, ensure_ascii=True))
    assert [(s['name'], s['state'], s['table'], s['signature']) for s in probe['sheets']] == [
        tuple(item) for item in case['sheets']]
    accepted = tuple(case['qualified'])
    assert accepted and case['checks']
    assert set(accepted) <= {s['table'] for s in probe['sheets'] if s['state'] == 'candidate'}
    with DataSpace.open(tmp_path, mode='offline') as space:
        tables, work = _exercise(space, case, payload, accepted)
        record_property('combined', json.dumps(work))
        for key in accepted:
            selected, work = _exercise(space, case, payload, (key,))
            record_property(key, json.dumps(work))
            assert selected[key].identity == tables[key].identity
            assert not tables[key].coverage.pending_controls
    assert set(accepted) == {check['table'] for check in case['checks']}
    for check in case['checks']:
        row, = (r for r in tables[check['table']].rows if r['evidence_ref'].endswith(check['cell']))
        period = list(row['period']) if isinstance(row['period'], tuple) else row['period']
        assert period == check['period']
        assert (row['unit'], row['scale']) == (check['unit'], check['scale'])
        assert row['value_status'] == check['status']
        value = Decimal(check['value']) if check['value'] is not None else None
        assert row['value'] == value
