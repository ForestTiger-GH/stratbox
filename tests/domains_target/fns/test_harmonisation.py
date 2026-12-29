"""Hand-counted synthetic occurrence pairs, independent of the upstream parser."""
from dataclasses import replace
from datetime import date

import pytest

from stratbox.domains.russia.fns.common.bindings import BINDINGS
from stratbox.domains.russia.fns.common.calendars import aligned, candidate
from stratbox.domains.russia.fns.common.indicators import LEGAL, SME, MEMBERS
from stratbox.domains.russia.fns.common.record_profiles import PROFILES
from stratbox.domains.russia.fns.methods.alignment import evaluate
from stratbox.domains.russia.fns.methods.records import read_wide
from stratbox.shared.data.datasets.models import SourceDataset
from stratbox.shared.data.history import merge_histories, resolve_revisions, RevisionPolicy
from stratbox.shared.data.space.statistical_csv import encode_group, verify_group


def _legal(issue='2026-12-01', value=243, field='le_bankruptcy_proceedings__all'):
    data = f'region_code,region_name,{field}\n71,\u0422\u0443\u043b\u044c\u0441\u043a\u0430\u044f \u043e\u0431\u043b\u0430\u0441\u0442\u044c,{value}\n'.encode()
    return read_wide(LEGAL, issue, data, 'R2')


def _sme():
    data = ('source_date,level,region_code,region_name,ul_total,ul_micro,ul_small,ul_medium\n'
            '2026-11-10,0,71,\u0422\u0443\u043b\u044c\u0441\u043a\u0430\u044f \u043e\u0431\u043b\u0430\u0441\u0442\u044c,14930,13169,1598,163\n').encode()
    return read_wide(SME, '2026-11-10', data, 'R3', ('M04',))


@pytest.mark.parametrize('series,actual,expected', (
    (LEGAL, '2026-12-01', '2026-12-01'), (SME, '2026-11-10', '2026-12-01'),
    (SME, '2026-12-10', '2027-01-01'), (SME, '2024-02-10', '2024-03-01'),
    (SME, '2016-08-01', None), (SME, '2024-02-09', None),
))
def test_release_calendars(series, actual, expected):
    target = aligned(series, actual)
    if expected is None:
        assert target is None
    else:
        assert target.isoformat() == expected
        assert candidate(series, expected) == date.fromisoformat(actual)


def test_two_occurrences_one_boundary_and_no_geography_for_h6(monkeypatch):
    y, s = _legal(), _sme()
    with monkeypatch.context() as changes:
        def forbidden():
            pytest.fail('H6 consulted a geographic edition')
        changes.setattr('stratbox.domains.russia.fns.methods.alignment._reference', forbidden)
        first = evaluate(s, ('aligned_date',), full=False)['dataset']
        assert first.properties == ('aligned_date',)
        assert evaluate(first, ('aligned_date',), full=False)['dataset'] is first
    legal, micro = (evaluate(table)['dataset'] for table in (y, first))
    assert legal.additions['quantity'] == (243,)
    assert micro.additions['quantity'] == (13169,)
    assert [t.rows[0]['period'] for t in (legal, micro)] == ['2026-12-01', '2026-11-10']
    assert legal.additions['aligned_date'] == micro.additions['aligned_date'] == ('2026-12-01',)
    assert legal.additions['territory'] == micro.additions['territory']
    assert legal.additions['comparable'] == micro.additions['comparable'] == (True,)
    assert set(micro.additions['names'][0]) == {'ru', 'en'}
    assert evaluate(s)['dataset'].identity == micro.identity
    assert evaluate(micro)['dataset'] is micro
    for key in micro.properties:
        single = evaluate(s, (key,), full=False)['dataset']
        assert single.additions[key] == micro.additions[key]
    with pytest.raises(ValueError):
        replace(micro, rows=(dict(s.rows[0], value=0),))
    changes = {r.property_id: r for r in micro.receipts}
    monkeypatch.setattr('stratbox.domains.russia.fns.methods.alignment._reference', lambda: 'other-edition')
    changed = evaluate(micro)['dataset']
    assert {r.property_id for r in changed.receipts if r != changes[r.property_id]} == {'territory', 'comparable'}


def test_reopen_preserves_native_basis_and_full_additions():
    table = _sme()
    group = encode_group(table, PROFILES['R3'], table.coverage.scope)
    reopened = verify_group(group, PROFILES['R3'], table.coverage.scope)['dataset']
    assert evaluate(reopened)['dataset'].identity == evaluate(table)['dataset'].identity
    assert not evaluate(_legal(field='le_ceased_bankruptcy_liquidation__all'))['dataset'].additions['comparable'][0]
    assert {b.dimension_values['legal_kind'] for b in BINDINGS if b.layout == 'C3'} == {
        m.dimension_values['legal_kind'] for k, m in MEMBERS.items() if k.startswith('Y')}


def _source(table, evidence):
    row = dict(table.rows[0], evidence_ref=evidence, subject='71', subject_namespace='fns.ssrf')
    return SourceDataset(LEGAL, (row,), {'grain': ('subject', 'metric', 'period', 'perimeter'),
        'selected_fields': (row['metric'],), 'release_schema': 'fns.1yur.part-i.v1'},
        table.issue, (evidence,))


def test_history_rebinds_codes_keeps_candidates_and_reports_breaks():
    a = _source(_legal('2023-01-01'), 'first')
    b = _source(_legal('2023-02-01'), 'second')
    history = evaluate(merge_histories((a, b)))
    assert [table.rows[0]['metric'] for table in history['dataset']] == ['c09_1000', 'c08_1000']
    assert len({table.additions['indicator'][0] for table in history['dataset']}) == 1
    assert 'bankruptcy_status_continuity_unproved' in history['gaps']
    other = _source(_legal('2023-01-01'), 'other')
    resolved, _ = resolve_revisions((a, other), RevisionPolicy())
    editions = evaluate(resolved)
    assert len({table.edition for table in editions['dataset']}) == 2
    assert any(gap.startswith('revision_alternative/') for gap in editions['gaps'])
    assert sorted(t.additions['comparable'][0] for t in editions['dataset']) == [False, True]
    with pytest.raises(ValueError):
        resolve_revisions((a, _source(_legal('2023-01-01', 244), 'corrected')), RevisionPolicy())


def test_nested_codes_and_no_inferred_territories():
    data = ('region_code,region_name,le_not_ceased__all\n'
            '29,\u0410\u0440\u0445\u0430\u043d\u0433\u0435\u043b\u044c\u0441\u043a\u0430\u044f \u043e\u0431\u043b\u0430\u0441\u0442\u044c,12\n72,\u0422\u044e\u043c\u0435\u043d\u0441\u043a\u0430\u044f \u043e\u0431\u043b\u0430\u0441\u0442\u044c,0\n'
            '50,\u041c\u043e\u0441\u043a\u043e\u0432\u0441\u043a\u0430\u044f \u043e\u0431\u043b\u0430\u0441\u0442\u044c,18\n50,\u041d\u0435\u043e\u043f\u043e\u0437\u043d\u0430\u043d\u043d\u044b\u0439 \u0441\u043e\u0441\u0442\u0430\u0432\u043d\u043e\u0439 \u0440\u0435\u0433\u0438\u043e\u043d,22\n').encode()
    table = read_wide(LEGAL, '2026-01-01', data, 'R2')
    result = evaluate(table, ('territory',), full=False)
    assert len(result['dataset'].rows) == 4
    assert result['dataset'].additions['territory'][:2] == (None, None)
    assert result['dataset'].additions['territory'][-1] is None
    assert all(row['region_code'] != '83' for row in result['dataset'].rows)
