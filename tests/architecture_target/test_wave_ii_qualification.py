"""Qualification must retain missing owners, changed contracts and cost failures."""
from scripts.qualification_wave_ii_migration import resolve_dispositions, resolve_fields
from scripts.qualification_wave_ii_contracts import compare_rows, action_change
from scripts.compare_wave_ii_performance import compare


def symbol(kind='function', fields=()):
    return {'kind': kind, 'fields': list(fields), 'body_sha256': 'fixed'}


def test_similar_function_name_does_not_close_an_unreviewed_owner_move():
    old = {'stratbox.old:helper': symbol()}
    new = {'stratbox.other:helper': symbol()}
    entries, unresolved = resolve_dispositions(old, new, [], module_moves={})
    assert entries[0]['disposition'] == 'unresolved' and len(unresolved) == 1
    _, unresolved = resolve_dispositions(old, new, [{'old_locator': 'stratbox.old:helper',
        'new_locator': None, 'disposition': 'removed', 'notes': ''}], module_moves={})
    assert unresolved


def test_state_disposition_checks_the_actual_field_owner():
    entry = {'old_locator': 'stratbox.old:Owner', 'new_locator': 'stratbox.new:Owner',
        'old_symbol': symbol('class', ('state',))}
    fields, unresolved = resolve_fields([entry], {'stratbox.new:Owner': symbol('class')}, [])
    assert not fields[0]['validated'] and unresolved


def test_new_output_policy_is_visible_while_other_contract_changes_block():
    before = [{'id': 'command.fixture', 'contract': {'effects': []}}]
    after = [{'id': 'command.fixture', 'contract': {'effects': ['write'],
        'logical_output': {'type': 'LogicalOutputPolicy', 'kind': 'preserve'}}}]
    row = compare_rows(before, after, 'id', classify=action_change)[0]
    assert row['disposition'] == 'unresolved'
    assert {change['path'] for change in row['differences']} == {'/contract/effects', '/contract/logical_output'}


def test_cost_increase_and_physical_duplication_require_separate_resolution():
    before = {f'PERF{index:02d}_fixture': {'status': 'measured', 'sample_count': 5,
        'median_seconds': 1., 'tracemalloc_peak_bytes': 100.,
        'observation': {'physical_calls': 1, 'sha256': 'exact'}} for index in range(1, 11)}
    after = {name: dict(row) for name, row in before.items()}
    after['PERF01_fixture'] = {**after['PERF01_fixture'], 'median_seconds': 1.5,
        'observation': {'physical_calls': 2, 'sha256': 'exact'}}
    report = compare(before, after, {'dispositions': {'PERF01_fixture/median_seconds': {
        'reason': 'Investigated fixed contract work.', 'evidence': ['measured fixture']}}})
    assert report['status'] == 'incomplete'
    assert [row['metric'] for row in report['unexplained_regressions']] == ['physical_calls']


def test_closed_result_retention_blocks_a_faster_performance_capture():
    before = {f'PERF{index:02d}_fixture': {'status': 'measured', 'sample_count': 5,
        'median_seconds': 1., 'observation': {'value_statistics_released': {
            'owners': 0, 'live_values': 0, 'resident_bytes': 0, 'working_bytes': 0}}}
        for index in range(1, 11)}
    after = {name: dict(row) for name, row in before.items()}
    after['PERF01_fixture'] = {**after['PERF01_fixture'], 'median_seconds': .5,
        'observation': {'value_statistics_released': {
            'owners': 1, 'live_values': 1, 'resident_bytes': 8, 'working_bytes': 0}}}
    report = compare(before, after, {})
    assert report['status'] == 'incomplete'
    assert [row['metric'] for row in report['unexplained_regressions']] == ['target/released_value_state']
