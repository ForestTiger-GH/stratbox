"""Create an actual 0.29 durable profile for the Wave II cutover probe."""
import hashlib
import json
import subprocess
import sys
from pathlib import Path

import stratbox
from stratbox.core.execution.service import EffectReceipt
from stratbox.sdk import LocalProfile, PersistentLimits
from stratbox.shared.data.codecs.canonical import canonical_tree
from stratbox.shared.data.codecs.identity import fingerprint

if stratbox.__version__ != '0.29.0':
    raise RuntimeError('This fixture must be created by the selected 0.29 baseline')
repository = Path(stratbox.__file__).resolve().parents[2]
baseline_commit = subprocess.run(['git', 'rev-parse', 'HEAD'], cwd=repository,
    check=True, capture_output=True, text=True).stdout.strip()
if baseline_commit != '164dc3a471e99655c299970f8f4243b48ce69ce5':
    raise RuntimeError('This fixture must use the exact qualified baseline commit')

root = Path(sys.argv[1]).resolve()
root.mkdir(parents=True, exist_ok=True)
body = b'Wave II baseline 0.29 original representation\nexact retained bytes\n'
with LocalProfile(root / 'profile', artifact_root=root / 'artifacts',
        limits=PersistentLimits(min_free_bytes=0)) as profile:
    profile.providers['filestore'].write_bytes('incoming/original.bin', body)
    with profile.box.invoke('command.material.read', inputs={'location': 'incoming/original.bin'},
            parameters={'source_id': 'fixture.cutover'}) as result:
        assert result.outcome == 'succeeded', result.diagnostic_codes
        material, evidence = result.output('material'), result.output('evidence')
        assert material.data == body
    with profile.box.invoke('command.artifact.commit',
            inputs={'material': material, 'destination': 'objects'}) as result:
        assert result.outcome == 'succeeded', result.diagnostic_codes
        reference = result.output('reference')
    unknown, claimed = profile.providers['effect_state'].begin(EffectReceipt(
        'baseline-unresolved', 'test.write', 'unknown', resource='unobserved-destination',
        intent={'expected': 'unresolved original occurrence'}))
    assert claimed and unknown.status == 'unknown'
    profile.journal.append(kind='effect.unknown', run_id='baseline-fixture',
        data={'effect_id': unknown.effect_id, 'effect_kind': unknown.kind, 'outcome': unknown.status})
    checkpoint = profile.box.advance_source_state()
    state = profile.providers['source_state']
    assert state.has_acquisition_evidence(fingerprint(evidence))
    retained = tuple(state.retained_references())
    assert any(item.location == reference.location and item.identity == reference.identity
        and item.effect_id == reference.effect_id for item in retained)
    accepted = [fact for fact in profile.journal.read() if fact.kind == 'output.accepted']
    assert accepted and all('output_authority_epoch' not in fact.data for fact in accepted)
    result = {
        'baseline_commit': baseline_commit,
        'baseline_version': stratbox.__version__,
        'profile': str(profile.directory), 'artifacts': str(profile.artifact_root),
        'sha256': hashlib.sha256(body).hexdigest(), 'size': len(body),
        'reference': canonical_tree(reference), 'acquisition_evidence_id': fingerprint(evidence),
        'unknown': {'effect_id': unknown.effect_id, 'kind': unknown.kind,
            'status': unknown.status, 'resource': unknown.resource, 'intent': dict(unknown.intent),
            'revision': unknown.revision, 'claim_id': unknown.claim_id},
        'stream_id': profile.journal.stream_id, 'journal_tail': profile.journal.checkpoint().tail,
        'projected_through': checkpoint.applied_through,
        'accepted_fact_count': len(accepted), 'legacy_authority_payload': True,
        'directory_schemas': {str(path.relative_to(root)): json.loads(path.read_text())
            for path in profile.directory.rglob('schema.json')},
    }
(root / 'expected.json').write_text(json.dumps(result, indent=2) + '\n')
print(json.dumps({'phase': 'baseline_created', 'version': result['baseline_version'],
    'commit': result['baseline_commit'], 'facts': result['journal_tail'],
    'accepted_facts': result['accepted_fact_count'], 'unknown': unknown.status,
    'artifact_sha256': result['sha256']}))
