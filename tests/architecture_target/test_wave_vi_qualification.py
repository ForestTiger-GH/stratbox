"""Qualification refuses missing scopes and cannot hide independent open gates."""
from copy import deepcopy
from hashlib import sha256
import json

from scripts.qualification_wave_vi_inventory import reconcile
from scripts.qualification_wave_vi_traceability import (
    REQUIREMENTS, reconcile_requirements, reconcile_routes, verdicts,
    verify_native_reports,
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
