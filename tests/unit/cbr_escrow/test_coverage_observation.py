"""Source-bound observation, including independent search and measure closure."""
from types import SimpleNamespace

import pytest

from stratbox.domains.russia.cbr.common.escrow import COVERAGE_GROUPS
from stratbox.domains.russia.cbr.methods.tables.project_finance.fulfillment import observe
from stratbox.shared.data.expectations import ExpectationSet, member_key
from stratbox.shared.errors import StratboxValueError


DAY = '2024-11-01'
CONTRACTS = 'active_credit_contracts_count'
DEBT = 'debt_mln_rub'
CONTEXT = SimpleNamespace(checkpoint=lambda: None, scientific_inputs_qualified=lambda: True)


def _inputs(*, count=9, debt=True, closed=True):
    def group(role, kind, *items):
        scope = COVERAGE_GROUPS[role]
        return ExpectationSet(scope, 'survey', tuple(member_key(kind, scope, key) for key in items), closed=True)

    def cell(metric, value):
        return dict(subject='One', reporting_date=DAY, metric=metric, value=value,
                    value_status='reported' if value is not None else 'blank',
                    dimensions=(('row_kind', 'region'), ('source_period_basis', 'reported')))

    rows = (cell(CONTRACTS, count),) + ((cell(DEBT, None),) if debt else ())
    dataset = SimpleNamespace(source_id='cbr.project_finance.escrow', issue_id=DAY, rows=rows)
    return dict(population=group('population', 'issue', DAY),
                basis=group('basis', 'issue', DAY),
                measures=group('measures', 'coordinate', CONTRACTS, DEBT),
                members=('One',), datasets=(dataset,), observation_closed=closed)


def test_partial_observation_cannot_prove_absent_members():
    result = observe(_inputs(closed=False), COVERAGE_GROUPS, CONTEXT)
    assert all(not result[role].closed for role in COVERAGE_GROUPS)
    assert result['basis'].members == (member_key('issue', 'geography', DAY),)
    assert result['population'].members == (member_key('issue', 'publications', DAY),)
    assert result['measures'].members == (member_key('coordinate', 'workbook_indicators', CONTRACTS),)


@pytest.mark.parametrize('conflict', ('edition', 'date', 'source', 'cell', 'scope'))
def test_observation_rejects_mixed_or_duplicate_coordinates(conflict):
    inputs = _inputs()
    dataset, = inputs['datasets']
    if conflict == 'edition':
        inputs['datasets'] *= 2
    elif conflict == 'date':
        dataset.rows[0]['reporting_date'] = '2024-12-01'
    elif conflict == 'source':
        dataset.source_id = 'other'
    elif conflict == 'cell':
        dataset.rows *= 2
    else:
        inputs['basis'] = inputs['population']
    with pytest.raises(StratboxValueError):
        observe(inputs, COVERAGE_GROUPS, CONTEXT)


@pytest.mark.parametrize(('count', 'column', 'status'), [
    (9, True, 'withheld'), (10, True, 'blank'), (None, True, 'blank'),
    (9.5, True, 'blank'), (9, False, 'absent'),
])
def test_withholding_requires_a_reviewed_cell_and_integer_contract_count(count, column, status):
    from stratbox.domains.russia.cbr.methods.tables.project_finance.coverage import coverage, observations

    inputs = _inputs(count=count, debt=column)
    summary, _, _ = coverage(observations(inputs['datasets'][0].rows), (DAY,), inputs['members'])
    assert summary[DAY]['metrics'][DEBT]['statuses'] == {status: 1}
