"""Admission and inverse of the five separately qualified FNS layouts."""
from dataclasses import replace

import pytest

from stratbox.domains.russia.fns.common.record_profiles import PROFILES
from stratbox.domains.russia.fns.common.service import covers, project, read_wide
from stratbox.shared.data.space.statistical_csv import encode_group, verify_group


CASES = (
    ('R1', 'le_not_ceased__all,le_bankruptcy_proceedings__all,le_ceased_bankruptcy_liquidation__all', '4000,243,2'),
    ('R2', 'le_not_ceased__all,le_not_ceased__commercial', '4000,3500'),
    ('R3', 'ul_total,ul_micro,ul_small,ul_medium', '13172,13169,2,1'),
    ('R4', 'total,ul_micro,ul_small,ul_medium,ip_micro,ip_small,ip_medium', '13178,13169,2,1,1,2,3'),
    ('R5', 'total,ul_total,ip_total,ul_micro,ul_small,ul_medium,ip_micro,ip_small,ip_medium',
     '13178,13172,6,13169,2,1,1,2,3'),
)


def fixture(name):
    _, fields, counters = next(case for case in CASES if case[0] == name)
    series, issue = ('fns.1yur', '2026-12-01') if name in ('R1', 'R2') else ('fns.sme', '2026-11-10')
    header, prefix = ('', '') if name == 'R4' else ('source_date,level,', issue + ',0,')
    data = f'{header}region_code,region_name,{fields}\n{prefix}71,\u0422\u0443\u043b\u044c\u0441\u043a\u0430\u044f \u043e\u0431\u043b\u0430\u0441\u0442\u044c,{counters}\n'.encode()
    return series, issue, data


@pytest.mark.parametrize('name', tuple(case[0] for case in CASES))
def test_round_trip_without_originals(name):
    series, issue, data = fixture(name)
    table = read_wide(series, issue, data, name)
    profile = PROFILES[name]
    group = encode_group(table, profile, table.coverage.scope)
    assert group['data'] == data
    restored = verify_group(group, profile, table.coverage.scope)['dataset']
    assert restored.identity == table.identity
    assert {row['period'] for row in restored.rows} == {issue}
    with pytest.raises(ValueError):
        verify_group(group, profile, 'wider')
    if name == 'R4':
        assert table.coverage.controls == ('Q4',)
        assert not covers(series, issue, table.coverage, 'R3', ('M02',))
        with pytest.raises(ValueError):
            project(table, ('M02',), profile='R3')
    if name == 'R5':
        selected = project(table, ('M04',), profile='R3')
        assert len(selected.rows) == 1 and len(selected.semantics['control_rows']) == 3
        assert 'Q1' in selected.coverage.controls
        assert encode_group(selected, PROFILES['R3'], selected.coverage.scope)['data'].endswith(b',13169\n')


def test_conflicting_issue_counter_and_profile():
    series, issue, data = fixture('R3')
    for bad in (data.replace(b'-10,0', b'-01,0'), data.replace(b'13172', b'13171')):
        with pytest.raises(ValueError):
            read_wide(series, issue, bad, 'R3')
    table = read_wide(series, issue, data, 'R3')
    with pytest.raises(ValueError):
        encode_group(table, PROFILES['R5'], table.coverage.scope)
    with pytest.raises(ValueError):
        encode_group(replace(table, issue='2026-12-10'), PROFILES['R3'], table.coverage.scope)
    series, issue, data = fixture('R1')
    with pytest.raises(ValueError):
        read_wide(series, '2021-01-01', data.replace(issue.encode(), b'2021-01-01'), 'R1')


def test_repeated_field_selection_never_promotes_a_region_subset():
    from stratbox.domains.russia.fns.methods.records.predicates import covers_regions, project_regions

    series, issue, data = fixture('R5')
    table = read_wide(series, issue, data, 'R5')
    one = project_regions(table, (), profile='R5', regions=('71',))
    narrow = project(one, ('M04',), profile='R3')
    assert narrow.semantics['regions'] == ('71',)
    assert not covers_regions(series, issue, narrow.coverage, 'R3', 'R3', ())
    assert covers_regions(series, issue, narrow.coverage, 'R3', 'R3', ('71',))
    assert narrow.coverage.scope != project(table, ('M04',), profile='R3').coverage.scope
    with pytest.raises(ValueError):
        project_regions(narrow, ('M04',), profile='R3', regions=('50',))


def test_validation_rebuilds_control_values_and_scope():
    from stratbox.domains.russia.fns.methods.records.validate import verify

    series, issue, data = fixture('R3')
    table = read_wide(series, issue, data, 'R3', ('M04',))
    assert verify(table).complete
    with pytest.raises(ValueError):
        verify(replace(table, coverage=replace(table.coverage, scope='unproved')))
    with pytest.raises(ValueError):
        verify(replace(table, rows=(dict(table.rows[0], value=0),)))
    with pytest.raises(ValueError):
        verify(replace(table, rows=(dict(table.rows[0], alias='ul_total'),)))
