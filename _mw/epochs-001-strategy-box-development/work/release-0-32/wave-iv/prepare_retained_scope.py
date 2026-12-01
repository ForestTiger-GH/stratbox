"""Preserve original retained-scale samples for narrow structural review."""
from pathlib import Path
from hashlib import sha256
from collections import Counter
import json

WORK = Path(__file__).resolve().parent
FINAL = WORK / 'evidence/final'


def digest(path):
    return sha256(path.read_bytes()).hexdigest()


def main():
    frozen = json.loads((FINAL / 'source-freeze.json').read_text())
    interrupted = json.loads((FINAL / 'retained-interruption.json').read_text())
    rows = []
    for reference in interrupted['completed_samples']:
        path = FINAL / reference['path']
        assert digest(path) == reference['sha256']
        rows.append((path, json.loads(path.read_text())))
    for path in sorted((FINAL / 'state-remaining-samples').glob('*-target-*.json')):
        rows.append((path, json.loads(path.read_text())))
    assert len(rows) == 67 and all(data['outcome'] == 'passed' for _, data in rows)
    counts = Counter(data['fixture']['name'] for _, data in rows)
    assert len(counts) == 12 and sorted(counts.values()) == [1] + [6] * 11
    captures = []
    for path, data in rows:
        captures.append({'path': str(path.relative_to(WORK)), 'sha256': digest(path),
            'outcome': data['outcome'], 'fixture': data['fixture'], 'role': data['sample_role'],
            'source_executable_tree_sha256': data['executable_tree_sha256'],
            'implementation_identity': data['implementation_identity'],
            'actual_git_revision': data['git_revision'],
            'scientific_input_sha256': data['scientific_input']['sha256'],
            'source_use_sequence_identity': data['source_use_sequence_identity'],
            'value_identity': data['value_identity'],
            'scientific_output_identities': data['scientific_output_identities'],
            'worker_calls': data['worker']['calls']})
    manifest_paths = [FINAL / 'source-freeze-b7c.json', FINAL / 'source-freeze-ad9.json']
    originals = [json.loads(path.read_text()) for path in manifest_paths]
    worker = 'scripts/benchmark_state_evidence.py'
    assert all(old['files'][worker] == frozen['files'][worker] for old in originals)
    def delta(original):
        return [{'path': name, 'original_sha256': original['files'].get(name),
            'final_sha256': frozen['files'].get(name)}
            for name in sorted(set(original['files']) | set(frozen['files']))
            if original['files'].get(name) != frozen['files'].get(name)]
    report = {'schema': 'stratbox.wave-iv-retained-scale-structural-review/1',
        'status': 'pending_root_review', 'reviewed': False,
        'source_sha256': frozen['source_sha256'], 'source_commit': frozen['source_commit'],
        'build_identity': frozen['build_identity'], 'harness_sha256': frozen['files'][worker],
        'source_manifest': {'path': 'evidence/final/source-freeze.json',
            'sha256': digest(FINAL / 'source-freeze.json')},
        'original_manifests': [{'path': str(path.relative_to(WORK)), 'sha256': digest(path)}
            for path in manifest_paths],
        'native_inputs': [{'path': str(path.relative_to(WORK)), 'sha256': digest(path)}
            for path in [FINAL / 'retained-interruption.json', FINAL / 'state-remaining.json']],
        'native_samples': captures, 'sample_counts': dict(sorted(counts.items())),
        'successful_native_samples': 67, 'b7_samples': 60, 'ad9_samples': 7,
        'changed_inputs_from_b7': delta(originals[0]), 'changed_inputs_from_ad9': delta(originals[1]),
        'reviewed_scope': 'Original retained workload completion, exact numerical/source-use identities, canonical reread, compact acceptance and complete source-state projection. Final adoption covers structurally reviewed no-result-relation/no-impact paths with the unchanged worker, actual final representative routes and full regression.',
        'required_final_evidence': ['evidence/final/full-suite.json',
            'evidence/final/state-paired-impact-final.json'],
        'not_transferred': ['No single complete67-sample capture on the final source is claimed.',
            'No mixed-source timing aggregate, final large-workload latency, RSS, physicalSQLite bytes, percentage regression or operational SLA is transferred.',
            'No identical catalog or proof hashes are claimed across editions.',
            'Default assessment uncertainty remains explicit; a synthetic body establishes no publisher authority.',
            'Final scientific-result relations and exactOLD impact seed require their final positive tests.'],
        'root_decision': {'status': 'pending', 'reviewer': None, 'decision': None},
        'assembly_helper_sha256': digest(Path(__file__))}
    output = FINAL / 'retained-scale-structural-review.json'
    output.write_text(json.dumps(report, indent=2, sort_keys=True) + '\n')
    print(json.dumps({'samples': len(rows), 'cases': len(counts), 'sha256': digest(output)}))


if __name__ == '__main__':
    main()
