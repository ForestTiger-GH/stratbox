"""Native survey records from supplied bytes and after cold local restart."""
from decimal import Decimal
from hashlib import sha256
import json
import os
from pathlib import Path

import pytest

from stratbox.sdk import DataSpace
from stratbox.sdk.analytical import cbr_surveys
from tests.unit.cbr_statistics.test_survey_records import MONETARY, workbook


def _run(space, series, roles, **options):
    plan = cbr_surveys.request(series, tables=roles, **options)
    with space.run(plan) as run:
        assert run.outcome == 'succeeded', run.coverage()
        return {key: run.goal(key).output('dataset') for key in roles}


def test_one_carrier_two_worksheets_cold_restart_and_subset(tmp_path):
    series = MONETARY + 'survey_cb'
    roles = ('positions', 'growth.mom')
    payload = workbook(series)
    with DataSpace.open(tmp_path, mode='offline') as space:
        tables = _run(space, series, roles, material=payload, retain=('records',))
        assert not space.inventory(series, role='originals')
        assert len(space.inventory(series, role='records')) == 2
    with DataSpace.open(tmp_path, mode='offline') as space:
        assert _run(space, series, roles, read_from=('records',)) == tables
        matrix = _run(space, series, ('growth.mom',), read_from=('records',),
                      periods=('2021-01-31',), edition=sha256(payload).hexdigest())
        assert matrix['growth.mom'].coverage.scope != 'full'
        assert matrix['growth.mom'].rows == tables['growth.mom'].rows


def _compare(table, contract):
    assert table.semantics['sheet'] == contract['name']
    assert len(table.rows) == contract['count']
    assert contract['cells']
    evidence = {r['evidence_ref'].rsplit('!', 1)[1]: r for r in table.rows}
    assert len(evidence) == len(table.rows)
    for expected in contract['cells']:
        row = evidence[expected['address']]
        period = expected['period']
        assert row['period'] == (tuple(period) if isinstance(period, list) else period)
        assert row['unit'] == expected['unit']
        assert row['scale'] == Decimal(expected['scale'])
        assert row['value_status'] == expected['status']
        value = expected.get('value')
        assert row['value'] == (None if value is None else Decimal(value))
        assert expected['dimensions'].items() <= dict(row['dimensions']).items()


def test_independent_publisher_survey_corpus(tmp_path):
    supplied = os.getenv('STRATBOX_CBR_SURVEY_CASES')
    if not supplied:
        pytest.skip('Requires reviewed cells and native XLSX files for thirteen publication families')
    path = Path(supplied)
    cases = json.loads(path.read_text(encoding='utf-8'))
    assert {case['series'] for case in cases} == {item['series'] for item in cbr_surveys.catalog()}
    for index, case in enumerate(cases):
        series = case['series']
        data = (path.parent / case['file']).read_bytes()
        audit = cbr_surveys.inspect_workbook(series, data)
        assert case['reviewer'].strip() and audit['sha256'] == case['sha256']
        assert [[s['name'], s['visibility'], s['state']] for s in audit['sheets']] == case['inventory']
        roles = tuple(case['tables'])
        assert not audit['missing'] and set(roles) == set(audit['tables'])
        with DataSpace.open(tmp_path / str(index), mode='offline') as space:
            all_tables = _run(space, series, roles, material=data, retain=('records',))
            for role in roles:
                selected = _run(space, series, (role,), material=data)
                assert selected[role] == all_tables[role]
                _compare(selected[role], case['tables'][role])
        with DataSpace.open(tmp_path / str(index), mode='offline') as space:
            assert _run(space, series, roles, read_from=('records',)) == all_tables
