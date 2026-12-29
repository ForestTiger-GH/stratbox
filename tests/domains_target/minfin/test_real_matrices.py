"""Opt-in qualification against immutable publisher files, independent of network."""
from collections import Counter
from decimal import Decimal
from hashlib import sha256
import json
import os
from pathlib import Path

import pytest

from stratbox.domains.russia.minfin import records
from stratbox.domains.russia.minfin.statistics.controls import checks, compare_frequencies
from stratbox.sdk import StrategyBox
from stratbox.shared.data.materials.carriers import Material

BUDGETS = ('minfin.fedbud.annex3', 'minfin.conbud', 'minfin.subbud')
NWF = 'minfin.nwf.flows'


def _result(box, path, case):
    target = case['target']
    raw = (path.parent / case['file']).read_bytes()
    assert sha256(raw).hexdigest() == case['sha256']
    with box.invoke('operation.series.extract_workbook', target=target,
                    inputs={'material': Material(raw, source_id=target,
                             metadata={'issue_id': case['issue']})}) as run:
        assert run.outcome == 'succeeded', run.diagnostics
        value = run.output('dataset')
        assert value.semantics['matrix_complete']
        assert not value.semantics['calendar_gaps']
        assert len(value.rows) == case['lines'] * case['periods']
        observed = {(row['source_code'], row['period_id']): row for row in value.rows}
        assert len(observed) == len(value.rows)
        assert case['cells']
        for point in case['cells']:
            row = observed[point['line'], point['period']]
            assert row['unit'] == point['unit']
            assert row['scale'] == Decimal(point['scale'])
            assert row['value_status'] == point['status']
            if point['status'] == 'reported':
                assert row['value'] == Decimal(point['value'])
        portable = records.encode(value)
        replay = records.decode(target, portable, issue=case['issue'])
        assert records.encode(replay) == portable
        for row in replay.rows:
            source = observed[row['source_code'], row['period_id']]
            assert all(row[field] == source[field] for field in
                       ('metric', 'period', 'unit', 'scale', 'value_basis', 'perimeter', 'value'))
        return value


def test_fiscal_matrix_publisher_corpus():
    value = os.getenv('STRATBOX_MINFIN_CASES')
    if not value:
        pytest.skip('Supply the nine budget histories and two NWF releases with reviewed references')
    path = Path(value)
    cases = json.loads(path.read_text(encoding='utf-8'))
    assert len(cases) == 11
    with StrategyBox() as box:
        values = [_result(box, path, case) for case in cases]
    budgets = {table.source_id: table for table in values if table.source_id != NWF}
    assert set(budgets) == {name + '.' + frequency for name in BUDGETS
                            for frequency in ('monthly', 'quarterly', 'annual')}
    counts = Counter(status for dataset in budgets.values()
                     for _, role, status, _ in checks(dataset) if role == 'budget_display')
    assert counts == {'exact': 601, 'rounding_compatible': 215, 'inconsistent': 2}
    for family in BUDGETS:
        monthly, quarterly, annual = (budgets[family + '.' + key]
                                      for key in ('monthly', 'quarterly', 'annual'))
        # Compare headline values at the precision of the published tables.
        def displayed(a, b):
            return sum(x.quantize(Decimal('.1')) != y.quantize(Decimal('.1'))
                       for _, x, y in compare_frequencies(a, b))
        assert displayed(monthly, quarterly) == (5 if family == BUDGETS[0] else 0)
        assert displayed(monthly, annual) == (2, 1, 0)[BUDGETS.index(family)]
        assert displayed(quarterly, annual) == (1, 1, 0)[BUDGETS.index(family)]
    old, new = sorted((table for table in values if table.source_id == NWF), key=lambda x: len(x.rows))
    assert (len(old.rows), len(new.rows)) == (4500, 4520)
    assert Counter(entry[2] for entry in checks(new)) == {'exact': 225}
    def points(table):
        return {(r['source_code'], r['period_id']): r['value'] for r in table.rows}
    assert points(old).items() <= points(new).items()
