"""Reopen real baseline state and verify current owner recovery preserves it."""
import hashlib
import json
import sys
from pathlib import Path

import stratbox
from stratbox.core.effects.contracts import EffectReceipt
from stratbox.core.recovery import restore_recovery_package, validate_recovery_package
from stratbox.core.storage.source_state import SQLiteSourceState
from stratbox.sdk import LocalProfile, PersistentLimits
from stratbox.shared.data.codecs.portable import restore_tree


root = Path(sys.argv[1]).resolve()
expected = json.loads((root / 'expected.json').read_text())
reference = restore_tree(expected['reference'])
checks = []


def verify_unknown(ledger, phase):
    receipt = ledger.get(expected['unknown']['effect_id'])
    for name, value in expected['unknown'].items():
        observed = getattr(receipt, name)
        assert (dict(observed) if name == 'intent' else observed) == value, (phase, name)
    replayed, claimed = ledger.begin(EffectReceipt(receipt.effect_id, receipt.kind, 'unknown',
        resource=receipt.resource, intent=receipt.intent))
    assert not claimed and replayed == receipt
    checks.extend((phase + ':exact_unknown_receipt', phase + ':no_fresh_claim'))


with LocalProfile(root / 'profile', artifact_root=root / 'artifacts',
        limits=PersistentLimits(min_free_bytes=0)) as profile:
    assert profile.journal.stream_id == expected['stream_id']
    assert profile.journal.checkpoint().tail == expected['journal_tail']
    state, store = profile.providers['source_state'], profile.providers['filestore']
    assert state.checkpoint(profile.journal.stream_id).applied_through == expected['projected_through']
    assert state.has_acquisition_evidence(expected['acquisition_evidence_id'])
    body = store.read_bytes(reference.location)
    assert len(body) == expected['size'] and hashlib.sha256(body).hexdigest() == expected['sha256']
    verify_unknown(profile.providers['effect_state'], 'reopened')
    confirmed = profile.box.session.lookup_effect(reference.effect_id)
    assert confirmed.status == 'confirmed' and confirmed.value.identity == reference.identity
    assert confirmed.value.location == reference.location
    checks.extend(('reopened:artifact_bytes', 'reopened:confirmed_receipt', 'reopened:source_checkpoint'))
    with SQLiteSourceState(root / 'replayed-source-state.sqlite') as replayed:
        evidence_store = getattr(profile.box.session, 'store', None)
        if evidence_store is None:
            from stratbox.core.observability.projections.source_state import SourceStateIndex

            SourceStateIndex(replayed, consumer_id='wave-ii-cutover-replay').advance(profile.journal)
        else:
            from stratbox.core.runtime.source_projection import advance_source_state

            advance_source_state(replayed, evidence_store.journal, evidence_store.evidence,
                evidence_store.capacity.reconcile_projection_capacity, consumer_id='wave-ii-cutover-replay')
        assert replayed.has_acquisition_evidence(expected['acquisition_evidence_id'])
        assert any(item.location == reference.location and item.identity == reference.identity
            for item in replayed.retained_references())
    checks.append('reopened:legacy_journal_replayed_without_new_policy')
    package = root / 'recovery-package'
    manifest = profile.export_recovery(package)
    assert manifest['owners']['effect_state']['unknown_count'] == 1
    assert manifest['dependencies'] >= 1
    assert validate_recovery_package(package)['package_id'] == manifest['package_id']
    providers = {'filestore': store, 'datasets': profile.providers['datasets']}
    schemas = {name: json.loads((root / name).read_text())
        for name in expected['directory_schemas']}
    assert schemas == expected['directory_schemas']
    checks.extend(('export:complete_verified_package', 'reopened:storage_epochs_unchanged'))

restored = restore_recovery_package(package, root / 'restored', providers=providers)
restored_owner = restored['store'] if 'store' in restored else restored['journal']
restored_journal = restored_owner.journal if 'store' in restored else restored_owner
try:
    verify_unknown(restored['providers']['effect_state'], 'restored')
    assert restored_journal.stream_id == expected['stream_id']
    assert restored['providers']['source_state'].has_acquisition_evidence(expected['acquisition_evidence_id'])
    receipt = restored['providers']['effect_state'].get(reference.effect_id)
    assert receipt.status == 'confirmed' and receipt.value.identity == reference.identity
    assert hashlib.sha256(store.read_bytes(reference.location)).hexdigest() == expected['sha256']
    checks.extend(('restored:artifact_bytes', 'restored:source_authority', 'restored:confirmed_receipt'))
    try:
        restored['providers']['effect_state'].begin(EffectReceipt('new-after-recovery', 'test.write', 'unknown'))
    except ValueError as error:
        assert 'effect.recovery_namespace_closed' in str(error)
    else:
        raise AssertionError('Recovered historical namespace must remain fenced')
    checks.append('restored:fresh_namespace_fenced')
finally:
    restored['providers']['source_state'].close()
    restored_owner.close()

try:
    LocalProfile(root / 'profile', artifact_root=root / 'artifacts')
except ValueError as error:
    assert 'profile.writer_namespace_closed' in str(error)
else:
    raise AssertionError('Original journal writer must remain fenced after transfer')
checks.append('restored:original_writer_fenced')
evidence = {'status': 'passed', 'baseline_commit': expected['baseline_commit'],
    'baseline_version': expected['baseline_version'], 'target_version': stratbox.__version__,
    'baseline_process_script': 'create_baseline.py', 'target_process_script': 'verify_current.py',
    'baseline_facts': expected['journal_tail'], 'legacy_accepted_facts': expected['accepted_fact_count'],
    'artifact_sha256': expected['sha256'], 'artifact_size': expected['size'],
    'unknown_effect_id': expected['unknown']['effect_id'],
    'unknown_claim_id_preserved': True, 'unknown_revision_preserved': True,
    'unknown_status_preserved': True, 'fresh_claim_admitted': False,
    'storage_epochs': schemas, 'package_id': manifest['package_id'], 'checks': checks}
destination = root.parent / 'cutover-evidence.json'
destination.write_text(json.dumps(evidence, indent=2) + '\n')
print(json.dumps({'status': evidence['status'], 'baseline': evidence['baseline_version'],
    'target': evidence['target_version'], 'checks': len(checks), 'evidence': str(destination)}))
