"""Qualification refuses missing scopes and cannot hide independent open gates."""
from copy import deepcopy
from hashlib import sha256
import json

import pytest

from scripts.qualification_wave_vi_inventory import reconcile
from scripts.qualification_wave_vi_traceability import (
    REQUIREMENTS, reconcile_requirements, reconcile_routes, verdicts,
    verify_native_reports,
    verify_complete_native_run,
    qualify,
)


NODE = 'tests/exact.py::test_actual_owner'


def _requirement(**changes):
    return {'claim': 'The exact current binding preserves its authored obligation.',
        'scope': 'The declared controlled source case.', 'owner': 'current qualified owner',
        'expected_outcome': 'The positive and refusal assertions both hold.',
        'reviewed': True, 'nodes': (NODE,), **changes}


def test_missing_skipped_or_similar_nodes_do_not_establish_a_requirement():
    for cases in ({}, {NODE: {'outcome': 'skipped'}}, {NODE + '_extra': {'outcome': 'passed'}}):
        rows = reconcile_requirements({'DONE-10': _requirement()}, cases, {})
        assert next(row for row in rows if row['id'] == 'DONE-10')['status'] == 'incomplete'


def test_controlled_positive_or_refusal_cannot_close_publisher_or_workload_scope():
    cases = {NODE: {'outcome': 'passed'}}
    requirements = reconcile_requirements({key: _requirement() for key in REQUIREMENTS}, cases, {})
    rows = verdicts(requirements, reconcile_routes(cases), regression_valid=True, release_valid=True)
    lookup = {row['id']: row for row in rows}
    assert lookup['VER-01']['status'] == 'passed'
    assert lookup['VER-03']['status'] == 'incomplete'
    assert lookup['VER-04']['status'] == 'incomplete'
    assert lookup['VER-05']['status'] == 'passed'


def test_controlled_verdict_requires_every_declared_route_even_when_done_claims_pass():
    requirements = reconcile_requirements({key: _requirement() for key in REQUIREMENTS},
        {NODE: {'outcome': 'passed'}}, {})
    routes = [{'id': 'ROUTE-01', 'controlled_verification': 'passed',
        'publisher_verification': 'missing_material'},
        {'id': 'ROUTE-02', 'controlled_verification': 'incomplete',
        'publisher_verification': 'missing_material'}]
    controlled = next(row for row in verdicts(requirements, routes,
        regression_valid=True, release_valid=True) if row['id'] == 'VER-02')
    assert controlled['status'] == 'incomplete' and 'ROUTE-02' in controlled['open_scope']


def test_a_failed_late_prerequisite_propagates_through_multiple_dependencies():
    mapping = {'DONE-01': _requirement(prerequisites=('DONE-02',)),
        'DONE-02': _requirement(prerequisites=('DONE-03',)),
        'DONE-03': _requirement(open_scopes=('Required real material is missing.',))}
    rows = reconcile_requirements(mapping, {NODE: {'outcome': 'passed'}}, {})
    assert [row['status'] for row in rows[:3]] == ['incomplete'] * 3


def test_disappeared_nested_binding_requires_explicit_reviewed_retirement():
    baseline = {'records': [], 'actions': [],
        'bindings': [{'owner': 'domain.series.x.publication.commands.command.check', 'contract': {'meaning': 'original'}}],
        'source': {'unchanged': True}, 'counts': {'binding_occurrences': 1}}
    current = deepcopy(baseline)
    current['bindings'] = []
    assert reconcile(baseline, current)['status'] == 'incomplete'
    explicit = {'bindings/domain.series.x.publication.commands.command.check': {
        'disposition': 'retired', 'reason': 'The shared canonical feed now owns this exact binding.'}}
    report = reconcile(baseline, current, dispositions=explicit)
    assert report['status'] == 'passed'
    assert report['entries'][0]['disposition'] == 'retired_with_reason'


def test_publisher_labels_require_a_verified_publisher_native_material_identity():
    from scripts.qualification_wave_vi_traceability import ROUTES
    cases = {node: {'outcome': 'passed'} for _, _, nodes in ROUTES for node in nodes}
    authored = {'ROUTE-01': {'publisher_artifacts': ('controlled',)}}
    reports = {'controlled': {'verified': True, 'status': 'passed', 'origin': 'controlled',
        'material_identities': ('exact-controlled-bytes',)}}
    routes = reconcile_routes(cases, authored, reports)
    assert routes[0]['controlled_verification'] == 'passed'
    assert routes[0]['publisher_verification'] == 'missing_material'


def test_native_success_cannot_hide_a_changed_source_or_relabel_controlled_material(tmp_path):
    path = tmp_path / 'native.json'
    path.write_text(json.dumps({'status': 'passed', 'source_sha256': 'source',
        'source_after': 'changed', 'unchanged': False, 'origin': 'controlled'}))
    definition = {'native': {'path': path.name, 'sha256': sha256(path.read_bytes()).hexdigest(),
        'status': 'passed', 'source_after_field': 'source_after', 'unchanged_field': 'unchanged'}}
    assert not verify_native_reports(definition, tmp_path, 'source', 'baseline')['native']['verified']
    definition['native'].pop('source_after_field')
    definition['native'].pop('unchanged_field')
    definition['native'].update(origin='publisher', material_identities=['publisher-bytes'])
    assert not verify_native_reports(definition, tmp_path, 'source', 'baseline')['native']['verified']


def _native_complete_run(root):
    from scripts.qualification_inventory import source_digest
    from scripts.qualification_wave_vi_merge import harness_digest, test_files, working_files
    for folder in ('tests', 'examples', 'scripts'):
        (root / folder).mkdir()
    (root / 'tests/exact.py').write_text('def test_actual_owner(): pass\n')
    (root / 'scripts/a.py').write_text('value = 1\n')
    (root / 'examples/a.py').write_text('value = 1\n')
    xml, collection = root / 'native.xml', root / 'collection.txt'
    xml.write_text('<testsuite><testcase classname="tests.exact" name="test_actual_owner" time="0.1"/></testsuite>')
    collection.write_text(NODE + '\n')
    source, harness = source_digest(root), harness_digest(test_files(root))
    hashes = lambda folder: {key: sha256(value).hexdigest() for key, value in working_files(root, folder).items()}
    report = dict(status='passed', exit_code=0, interrupted=False,
        source_before_sha256=source, source_after_sha256=source, source_unchanged=True,
        harness_before_sha256=harness, harness_after_sha256=harness, harness_unchanged=True,
        example_files_before_sha256=hashes('examples'), example_files_after_sha256=hashes('examples'), examples_unchanged=True,
        script_files_before_sha256=hashes('scripts'), script_files_after_sha256=hashes('scripts'), scripts_unchanged=True,
        collected_nodes=[NODE], collected_executed_equal=True,
        junit_path=xml.name, junit_sha256=sha256(xml.read_bytes()).hexdigest(),
        collection_path=collection.name, collection_sha256=sha256(collection.read_bytes()).hexdigest(), collection_exit_code=0)
    path = root / 'native.json'
    path.write_text(json.dumps(report))
    return path, report


@pytest.mark.parametrize('field', ('source_unchanged', 'harness_unchanged', 'examples_unchanged', 'scripts_unchanged'))
def test_complete_native_pass_requires_each_actual_unchanged_boundary(tmp_path, field):
    path, report = _native_complete_run(tmp_path)
    report[field] = False
    path.write_text(json.dumps(report))
    with pytest.raises(ValueError, match='unchanged current source, tests, examples and scripts'):
        verify_complete_native_run(tmp_path, path, receipt_sha256=sha256(path.read_bytes()).hexdigest(),
            junit_sha256=report['junit_sha256'], nodes=(NODE,))


def test_complete_native_pass_is_invalidated_by_current_tested_script_drift(tmp_path):
    path, report = _native_complete_run(tmp_path)
    digest = sha256(path.read_bytes()).hexdigest()
    assert verify_complete_native_run(tmp_path, path, receipt_sha256=digest,
        junit_sha256=report['junit_sha256'], nodes=(NODE,))['status'] == 'passed'
    (tmp_path / 'scripts/a.py').write_text('value = 2\n')
    with pytest.raises(ValueError, match='unchanged current source, tests, examples and scripts'):
        verify_complete_native_run(tmp_path, path, receipt_sha256=digest,
            junit_sha256=report['junit_sha256'], nodes=(NODE,))


@pytest.mark.parametrize('invalidity', ('native-boundary', 'manifest-source'))
def test_invalid_native_provenance_preserves_counts_but_cannot_qualify_any_node_claim(tmp_path, invalidity):
    path, native = _native_complete_run(tmp_path)
    run = {key: native[key] for key in ('source_before_sha256', 'source_after_sha256',
        'junit_path', 'junit_sha256', 'collected_nodes')}
    if invalidity == 'native-boundary':
        native['source_unchanged'] = False
        path.write_text(json.dumps(native))
    else:
        run['source_before_sha256'] = 'another-source'
    run.update(native_run_path=path.name, native_run_sha256=sha256(path.read_bytes()).hexdigest())
    manifest = tmp_path / 'manifest.json'
    manifest.write_text(json.dumps({'test_run': run, 'requirements': {'DONE-01': _requirement()}}))
    report = qualify(tmp_path, manifest)
    assert report['executed_counts'] == {'passed': 1}
    assert report['problems'] and not report['node_evidence_eligible']
    assert report['eligible_node_count'] == 0
    assert report['requirements'][0]['status'] == 'incomplete'
