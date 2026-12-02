"""Evidence gates cannot promote historical, skipped or synthetic coverage."""
from hashlib import sha256
import json

from scripts.qualification_wave_v_traceability import reconcile_requirements, verify_artifacts


NODE = 'tests/exact.py::test_actual_owner'


def _mapping(**extras):
    return {'reviewed': True, 'claim': 'The actual owner preserved the exact committed occurrence.',
        'nodes': (NODE,), **extras}


def _row(report, identifier):
    return next(row for row in report['requirements'] if row['id'] == identifier)


def test_missing_skipped_or_similar_nodes_cannot_close_a_product_requirement():
    for cases in ({}, {NODE: {'outcome': 'skipped'}}, {NODE + '_other': {'outcome': 'passed'}}):
        report = reconcile_requirements({'PL-Q39': _mapping()}, cases, {})
        assert _row(report, 'PL-Q39')['status'] == 'incomplete'


def test_controlled_fault_pass_does_not_close_missing_scale_or_real_inputs():
    report = reconcile_requirements({
        'PL-B13': _mapping(),
        'PL-Q72': _mapping(open_scopes=['Exact publisher archives and cost review remain open.']),
        'FI07': _mapping(),
    }, {NODE: {'outcome': 'passed'}}, {})
    assert _row(report, 'FI07')['status'] == 'passed'
    assert _row(report, 'PL-B13')['status'] == 'incomplete'
    assert _row(report, 'PL-Q72')['status'] == 'incomplete'


def test_native_report_cannot_be_relabelled_or_bound_to_another_source(tmp_path):
    path = tmp_path/'native.json'
    path.write_text(json.dumps({'status': 'failed', 'source_sha256': 'previous'}))
    definition = {'native': {'path': path.name, 'sha256': sha256(path.read_bytes()).hexdigest(),
        'status': 'passed'}}
    assert not verify_artifacts(definition, tmp_path, 'current', 'baseline')['native']['verified']
    path.write_text(json.dumps({'status': 'failed', 'source_sha256': 'current'}))
    definition['native']['sha256'] = sha256(path.read_bytes()).hexdigest()
    assert not verify_artifacts(definition, tmp_path, 'current', 'baseline')['native']['verified']


def test_historical_baseline_is_valid_census_evidence_but_cannot_replace_target_execution():
    artifact = {'baseline': {'verified': True, 'status': 'passed', 'source_scope': 'baseline'}}
    report = reconcile_requirements({
        'PL-Q01': _mapping(nodes=(), artifacts=('baseline',)),
        'PL-Q35': _mapping(nodes=(), artifacts=('baseline',)),
    }, {}, artifact)
    assert _row(report, 'PL-Q01')['status'] == 'passed'
    assert _row(report, 'PL-Q35')['status'] == 'incomplete'
