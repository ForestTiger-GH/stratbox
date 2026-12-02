"""A file-scoped test repair cannot hide native failures or change its source."""
from collections import Counter
from hashlib import sha256
import json
from pathlib import Path
import subprocess
from types import SimpleNamespace
import xml.etree.ElementTree as ET

import pytest

from scripts.qualification_inventory import source_digest
from scripts.qualification_wave_ii_traceability import junit_cases
from scripts.qualification_wave_vi_merge import (
    harness_digest, merge, test_files as read_test_files, verify_merge_report,
)


SCOPE = 'tests/test_scope.py'
A, B, OTHER = SCOPE + '::test_a', SCOPE + '::test_b', 'tests/test_other.py::test_other'


def _receipt(root, name, cases, harness, *, files=()):
    suite = ET.Element('testsuite', name='native-fixture')
    for node, outcome in sorted(cases.items()):
        path, function = node.split('::')
        case = ET.SubElement(suite, 'testcase', classname=path[:-3].replace('/', '.'),
            name=function, time='0.01')
        if outcome != 'passed':
            ET.SubElement(case, 'skipped' if outcome == 'skipped' else 'failure', message=outcome)
    xml = root / (name + '.xml')
    ET.ElementTree(suite).write(xml, encoding='utf-8', xml_declaration=True)
    source = source_digest(root)
    failed = any(outcome == 'failed' for outcome in cases.values())
    report = {'source_before_sha256': source, 'source_after_sha256': source, 'source_unchanged': True,
        'harness_before_sha256': harness, 'harness_after_sha256': harness, 'harness_unchanged': True,
        'status': 'failed' if failed else 'passed', 'exit_code': int(failed),
        'junit_path': xml.name, 'junit_sha256': sha256(xml.read_bytes()).hexdigest(),
        'collected_nodes': sorted(cases), 'counts': dict(Counter(cases.values()))}
    if files:
        selected = {path: sha256((root / path).read_bytes()).hexdigest() for path in files}
        report.update(test_files_before_sha256=selected, test_files_after_sha256=selected)
        report.update(example_files_before_sha256={}, example_files_after_sha256={})
    path = root / (name + '.json')
    path.write_text(json.dumps(report), encoding='utf-8')
    return path


def _fixture(root, *, unrelated_failure=False, outcome_a='passed', outcome_b='passed',
             omit_b=False, remove_b=False):
    (root / 'tests').mkdir()
    (root / SCOPE).write_text('budget = 1\ndef test_a(): pass\ndef test_b(): pass\n')
    (root / 'tests/test_other.py').write_text('def test_other(): pass\n')
    subprocess.run(['git', 'init', '-q', '-b', 'main', str(root)], check=True)
    subprocess.run(['git', '-C', str(root), 'add', 'tests'], check=True)
    subprocess.run(['git', '-C', str(root), '-c', 'user.name=Fixture',
        '-c', 'user.email=fixture@example.invalid', '-c', 'core.hooksPath=/dev/null',
        'commit', '-qm', 'Native fixture'], check=True)
    commit = subprocess.check_output(['git', '-C', str(root), 'rev-parse', 'HEAD'], text=True).strip()
    baseline = _receipt(root, 'full-native', {A: 'failed', B: 'passed',
        OTHER: 'failed' if unrelated_failure else 'passed'}, harness_digest(read_test_files(root)))
    body = 'budget = 2\ndef test_a(): pass\n' + ('' if remove_b else 'def test_b(): pass\n')
    (root / SCOPE).write_text(body)
    selected = {A: outcome_a, **({} if omit_b or remove_b else {B: outcome_b})}
    rerun = _receipt(root, 'whole-file-native', selected, harness_digest(read_test_files(root)), files=(SCOPE,))
    nodes = sorted((A, OTHER) if remove_b else (A, B, OTHER))
    text = root / 'collection.txt'
    text.write_text('\n'.join(nodes) + '\n')
    collection = {'path': str(text), 'sha256': sha256(text.read_bytes()).hexdigest(),
        'nodes': nodes, 'command': ['controlled-collection-fixture'],
        'source_sha256': source_digest(root), 'harness_sha256': harness_digest(read_test_files(root)),
        'example_files_sha256': {}}
    return SimpleNamespace(root=root, base_run=baseline, base_commit=commit,
        replacements=[{'run_path': rerun, 'files': [SCOPE]}], collection=collection,
        junit_output=root / 'derived.xml', rerun=rerun)


def _merge(value):
    return merge(value.root, base_run=value.base_run, base_commit=value.base_commit,
        replacements=value.replacements, collection=value.collection, junit_output=value.junit_output)


def test_verified_whole_file_repair_preserves_native_failure_and_replays_its_proof(tmp_path):
    value = _fixture(tmp_path)
    original = value.base_run.read_bytes()
    report = _merge(value)
    assert set(junit_cases(value.junit_output)) == {A, B, OTHER}
    assert all(case['outcome'] == 'passed' for case in junit_cases(value.junit_output).values())
    proof = tmp_path / 'proof.json'
    proof.write_text(json.dumps(report))
    assert verify_merge_report(tmp_path, proof)['status'] == 'passed'
    assert value.base_run.read_bytes() == original
    assert junit_cases(tmp_path / 'full-native.xml')[A]['outcome'] == 'failed'


@pytest.mark.parametrize('outcomes', ({'outcome_a': 'skipped'}, {'outcome_b': 'skipped'}))
def test_original_failure_or_positive_assertion_cannot_be_replaced_with_skip(tmp_path, outcomes):
    with pytest.raises(ValueError, match='replaced by a skip'):
        _merge(_fixture(tmp_path, **outcomes))


def test_an_unrelated_original_failure_cannot_disappear_in_the_aggregate(tmp_path):
    with pytest.raises(ValueError, match='outside the explicit whole-file rerun scopes'):
        _merge(_fixture(tmp_path, unrelated_failure=True))


def test_unrelated_test_file_change_requires_an_explicit_whole_scope(tmp_path):
    value = _fixture(tmp_path)
    (tmp_path / 'tests/test_other.py').write_text('changed = True\ndef test_other(): pass\n')
    with pytest.raises(ValueError, match='explicit complete replacement files'):
        _merge(value)


def test_product_source_drift_cannot_be_covered_by_a_harness_repair(tmp_path):
    value = _fixture(tmp_path)
    source = tmp_path / 'src/stratbox/changed.py'
    source.parent.mkdir(parents=True)
    source.write_text('changed = True\n')
    with pytest.raises(ValueError):
        _merge(value)


@pytest.mark.parametrize('changes', ({'omit_b': True}, {'remove_b': True}))
def test_current_and_original_assertions_must_both_survive_the_complete_rerun(tmp_path, changes):
    with pytest.raises(ValueError, match='omitted current nodes or removed original assertions'):
        _merge(_fixture(tmp_path, **changes))


def test_changed_raw_junit_cannot_be_adopted_as_native_evidence(tmp_path):
    value = _fixture(tmp_path)
    xml = tmp_path / 'whole-file-native.xml'
    xml.write_bytes(xml.read_bytes() + b'\n')
    with pytest.raises(ValueError, match='native JUnit report is unavailable or changed'):
        _merge(value)


def test_a_relabelled_merge_proof_is_rejected_by_native_reconstruction(tmp_path):
    value = _fixture(tmp_path)
    report = _merge(value)
    report['current_test_files_sha256'][SCOPE] = '0' * 64
    path = tmp_path / 'forged-proof.json'
    path.write_text(json.dumps(report))
    with pytest.raises(ValueError, match='independently rebuilt native proof'):
        verify_merge_report(tmp_path, path)
