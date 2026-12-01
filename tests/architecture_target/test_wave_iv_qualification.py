"""Lifecycle closure requires exact, successful and scoped executed evidence."""
from hashlib import sha256
import json

from scripts.qualification_wave_iv_traceability import reconcile_requirements, verify_artifacts


def mapping(**overrides):
    return {'reviewed': True, 'claim': 'The exact authority assertion was executed.',
        'nodes': ['tests/example.py::test_exact_authority'], **overrides}


def row(report, identifier='DL-Q29'):
    return next(item for item in report['requirements'] if item['id'] == identifier)


def test_missing_or_skipped_authority_node_does_not_close_a_requirement():
    for cases in ({}, {'tests/example.py::test_exact_authority': {'outcome': 'skipped'}}):
        result = reconcile_requirements({'DL-Q29': mapping()}, cases, {}, source_sha256='tree')
        assert row(result)['status'] == 'incomplete'
        assert result['status'] == 'incomplete'


def test_similar_unexecuted_test_name_is_not_evidence():
    result = reconcile_requirements({'DL-Q29': mapping()},
        {'tests/example.py::test_exact_authority_other': {'outcome': 'passed'}}, {}, source_sha256='tree')
    assert row(result)['status'] == 'incomplete'


def test_old_tree_measurement_cannot_qualify_the_current_tree():
    result = reconcile_requirements({'DL-P05': mapping(nodes=[], artifacts=['basis'])}, {},
        {'basis': {'verified': True, 'source_sha256': 'previous-tree',
            'status': 'passed', 'measurement': True}}, source_sha256='current-tree')
    assert row(result, 'DL-P05')['status'] == 'incomplete'
    assert any('different source tree' in reason for reason in row(result, 'DL-P05')['reasons'])


def test_passing_safety_assertion_does_not_replace_scale_measurement():
    result = reconcile_requirements({'DL-P05': mapping()},
        {'tests/example.py::test_exact_authority': {'outcome': 'passed'}}, {}, source_sha256='tree')
    assert row(result, 'DL-P05')['status'] == 'incomplete'


def test_reviewed_exact_pass_closes_only_its_declared_scope():
    result = reconcile_requirements({'DL-Q29': mapping()},
        {'tests/example.py::test_exact_authority': {'outcome': 'passed'}}, {}, source_sha256='tree')
    assert row(result)['status'] == 'passed'
    assert result['counts'] == {'passed': 1, 'incomplete': 112}
    assert row(result, 'DL-Q30')['status'] == 'incomplete'


def test_open_scientific_scope_remains_blocking_despite_synthetic_pass():
    result = reconcile_requirements({'DL-Q13': mapping(open_scopes=['Unverified historical publisher scope.'])},
        {'tests/example.py::test_exact_authority': {'outcome': 'passed'}}, {}, source_sha256='tree')
    assert row(result, 'DL-Q13')['status'] == 'incomplete'


def test_manifest_cannot_relabel_failed_measurement_as_passing(tmp_path):
    artifact = tmp_path / 'measurement.json'
    artifact.write_text(json.dumps({'status': 'failed', 'source_sha256': 'tree'}))
    definitions = {'scale': {'path': artifact.name,
        'sha256': sha256(artifact.read_bytes()).hexdigest(),
        'source_sha256': 'tree', 'status': 'passed', 'measurement': True}}
    actual = verify_artifacts(definitions, tmp_path)
    assert actual['scale']['verified'] is False
