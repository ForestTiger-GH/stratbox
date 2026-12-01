"""Verify final evidence integrity without converting open cost gates to passes."""
from collections import Counter
from hashlib import sha256
import gzip
import json
from pathlib import Path

from verify_inputs import verify_frozen_inputs, verify_native_reports

WORK = Path(__file__).resolve().parent
FINAL = WORK / 'evidence/final'


def load(path):
    return json.loads(path.read_text())


def main():
    frozen = verify_frozen_inputs()
    definitions = load(WORK / 'artifact-definitions.json')
    verify_native_reports(definitions)
    assert len(definitions) == 24
    assert Counter(row['status'] for row in definitions.values()) == {'passed': 23, 'incomplete': 1}
    trace = load(WORK / 'traceability.json')
    assert trace['counts'] == {'passed': 110, 'incomplete': 3} and not trace['problems']
    assert {row['id'] for row in trace['requirements'] if row['status'] != 'passed'} == {'DL-Q64', 'DL-I24', 'D12'}
    assert trace['retained_wave_iii']['counts'] == {'passed': 78}
    suite = load(FINAL / 'full-suite.json')
    assert suite['status'] == 'passed' and suite['collected_nodes'] == suite['executed_nodes'] == 3252
    assert suite['outcomes'] == {'passed': 3245, 'skipped': 7}
    assert suite['source_sha256'] == frozen['source_sha256']
    cost = load(FINAL / 'state-paired-impact-final-analysis.json')
    assert cost['measured_source_sha256'] == frozen['source_sha256']
    assert len(cost['flags']) == 5 and all(row['status'] == 'open_release_owner_decision' for row in cost['flags'])
    assert not cost['release_owner_decisions']
    paired = load(FINAL / 'state-paired-impact-final.json')
    assert len(paired['samples']) == 36 and all(row['outcome'] == 'passed' for row in paired['samples'])
    assert all(row['executable_tree_sha256'] == frozen['executable_tree_sha256']
        and row['implementation_identity'] == frozen['build_identity']
        for row in paired['samples'] if row['variant'] == 'target')
    compressed = []
    for name in ['inventory.json', 'architecture.json', 'prepared-plans.json']:
        report = load(FINAL / name)
        entry = report['full_evidence']
        path = FINAL / entry['path']
        encoded = path.read_bytes()
        decoded = gzip.decompress(encoded)
        assert sha256(encoded).hexdigest() == entry['sha256']
        assert len(encoded) == entry['compressed_size'] and len(decoded) == entry['uncompressed_size']
        assert sha256(decoded).hexdigest() == entry['uncompressed_sha256']
        json.loads(decoded)
        compressed.append({'path': str(path.relative_to(WORK)), 'sha256': entry['sha256']})
    decision = load(WORK / 'final-decision.json')
    assert decision['implementation']['status'] == 'completed_verified'
    assert decision['formal_qualification']['status'] == 'incomplete'
    assert decision['source_sha256'] == frozen['source_sha256']
    documents = [WORK / 'final-decision.json', WORK / 'qualification.md', WORK / 'stage-gates.md',
        WORK / 'traceability.json', WORK / 'artifact-definitions.json',
        FINAL / 'state-paired-impact-final-analysis.json']
    result = {'schema': 'stratbox.wave-iv-final-bundle-validation/1', 'status': 'passed',
        'source_sha256': frozen['source_sha256'], 'build_identity': frozen['build_identity'],
        'functional_outcomes': suite['outcomes'], 'traceability_counts': trace['counts'],
        'retained_counts': trace['retained_wave_iii']['counts'], 'artifact_count': len(definitions),
        'formal_qualification_status': 'incomplete', 'open_cost_flags': len(cost['flags']),
        'scope': 'Source integrity, exact execution reconciliation, approved native evidence and honest unresolved cost state. This validation does not accept those costs.',
        'documents': [{'path': str(path.relative_to(WORK)), 'sha256': sha256(path.read_bytes()).hexdigest()}
            for path in documents], 'unabridged_compressed_reports': compressed,
        'validator_sha256': sha256(Path(__file__).read_bytes()).hexdigest()}
    verify_frozen_inputs()
    (FINAL / 'final-validation.json').write_text(json.dumps(result, indent=2, sort_keys=True) + '\n')
    print(json.dumps({key: result[key] for key in ['status', 'functional_outcomes', 'traceability_counts',
        'retained_counts', 'artifact_count', 'open_cost_flags']}))


if __name__ == '__main__':
    main()
