"""Bind measured cost evidence while keeping unresolved acceptance incomplete."""
from hashlib import sha256
import json
from pathlib import Path

from verify_inputs import verify_frozen_inputs

WORK = Path(__file__).resolve().parent
FINAL = WORK / 'evidence/final'


def reference(path, kind):
    return {'path': str(path.relative_to(WORK)), 'sha256': sha256(path.read_bytes()).hexdigest(),
        'native_kind': kind}


def main():
    frozen = verify_frozen_inputs()
    analysis_path = FINAL / 'state-paired-impact-final-analysis.json'
    analysis = json.loads(analysis_path.read_text())
    assert analysis['measured_source_sha256'] == frozen['source_sha256']
    assert analysis['target_build_identity'] == frozen['build_identity']
    assert analysis['target_executable_tree_sha256'] == frozen['executable_tree_sha256']
    accepted = (analysis['status'] == 'accepted'
        and bool(analysis['release_owner_decisions'])
        and all(flag['status'] != 'open_release_owner_decision' for flag in analysis['flags']))
    status = 'passed' if accepted else 'incomplete'
    report = {'schema': 'stratbox.wave-iv-qualified-artifact/1', 'status': status,
        'source_sha256': frozen['source_sha256'], 'artifact': 'performance_review',
        'measurement': True,
        'reviewed_claim': 'Three matched workloads have one warmup and five fresh measurements per variant. Exact numerical and source-use identities and settings match, while the two explicit Assessment metadata changes remain visible. Cost acceptance stays incomplete until an explicit decision resolves every required flag.',
        'native_reports': [reference(analysis_path, 'source_exact_cost_analysis'),
            reference(FINAL / 'state-paired-impact-final-metadata.json', 'exact_metadata_delta'),
            reference(FINAL / 'state-paired-impact-final.json', 'actual_paired_native_capture'),
            reference(FINAL / 'cost-context.md', 'cost_scope_and_open_decisions')],
        'source_manifest_sha256': sha256((FINAL / 'source-freeze.json').read_bytes()).hexdigest(),
        'limitations': ['Native full-value identity comparisons remain false and unmodified.',
            'No flag, including peak Python allocation, is silently waived.',
            'Native actual Git HEAD is preserved separately from the exact source-code commit.',
            'Historical ad9 measurements and their interruption remain preserved as prior-source evidence.',
            'Local controlled measurements supply no publisher certification or operational SLA.'],
        'assembly_helper_sha256': sha256(Path(__file__).read_bytes()).hexdigest()}
    output = FINAL / 'performance_review-artifact.json'
    output.write_text(json.dumps(report, indent=2, sort_keys=True) + '\n')
    definitions_path = WORK / 'artifact-definitions.json'
    definitions = json.loads(definitions_path.read_text())
    definitions['performance_review'] = {'path': str(output.relative_to(WORK)),
        'sha256': sha256(output.read_bytes()).hexdigest(), 'source_sha256': frozen['source_sha256'],
        'status': status, 'measurement': True}
    definitions_path.write_text(json.dumps(definitions, indent=2, sort_keys=True) + '\n')
    print(json.dumps({'performance_artifact': status, 'open_flags': len([
        row for row in analysis['flags'] if row['status'] == 'open_release_owner_decision'])}))


if __name__ == '__main__':
    main()
