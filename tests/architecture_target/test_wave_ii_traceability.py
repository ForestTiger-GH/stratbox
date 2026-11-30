"""Acceptance is based on executed cases and explicit independent gates."""
from scripts.qualification_wave_ii_traceability import gate_status, junit_cases, reconcile


def test_only_exact_node_ids_and_parameter_variants_match_and_missing_gate_blocks():
    cases = {'tests/test_route.py::test_case[ram]': {'nodeid': 'tests/test_route.py::test_case[ram]', 'outcome': 'passed'},
        'tests/test_route.py::test_case_other': {'nodeid': 'tests/test_route.py::test_case_other', 'outcome': 'failed'}}
    criteria = [('A', 'Material route', ('tests/test_route.py::test_case',), ('release',))]
    result, = reconcile(cases, criteria, {})
    assert result['status'] == 'BLOCKED' and result['counts'] == {'passed': 1}
    result, = reconcile(cases, criteria, {'release': {'passed': True}})
    assert result['status'] == 'PASS'


def test_skipped_or_missing_required_test_is_never_implicitly_passed():
    criteria = [('A', 'Required route', ('tests/test_route.py',), ())]
    result, = reconcile({}, criteria, {})
    assert result['status'] == 'BLOCKED'
    cases = {'tests/test_route.py::test_one': {'nodeid': 'tests/test_route.py::test_one', 'outcome': 'skipped'}}
    result, = reconcile(cases, criteria, {})
    assert result['status'] == 'FAIL'


def test_junit_preserves_failures_and_skip_reasons(tmp_path):
    path = tmp_path / 'junit.xml'
    path.write_text('''<testsuites><testsuite><testcase classname="tests.core_target.test_route" name="test_one[ram]" time=".5"/>
<testcase classname="tests.core_target.test_route" name="test_two"><failure message="broken"/></testcase>
<testcase classname="tests.core_target.test_route" name="test_real"><skipped message="fixture unavailable"/></testcase></testsuite></testsuites>''')
    rows = junit_cases(path)
    assert rows['tests/core_target/test_route.py::test_one[ram]']['outcome'] == 'passed'
    assert rows['tests/core_target/test_route.py::test_two']['outcome'] == 'failed'
    assert rows['tests/core_target/test_route.py::test_real']['reason'] == 'fixture unavailable'


def test_self_asserted_pass_cannot_replace_plan_or_architecture_evidence():
    assert not gate_status('plans', {'status': 'passed'})
    assert not gate_status('architecture', {'status': 'passed', 'counts': {'violations': 0}})
    assert gate_status('architecture', {'counts': {'violations': 0, 'retired_consumer_imports': 0}, 'source': {'unchanged': True}})


def test_runtime_inventory_failures_block_even_with_a_clean_import_graph():
    report = {'counts': {'violations': 0, 'runtime': {'violations': 1}}, 'source': {'unchanged': True}}
    assert not gate_status('inventory', report)
    report['counts']['runtime']['violations'] = 0
    assert gate_status('inventory', report)
