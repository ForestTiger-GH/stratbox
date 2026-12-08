"""Exercise an actual prior-build profile and explicit fresh-profile ingestion.

The comparison checkout creates its own real profile and unknown effect.
The current build must refuse that profile before changing any historical byte.
A separately exported exact portable value is admitted through ordinary actions
in a fresh namespace. No runtime compatibility importer is involved.
"""
from __future__ import annotations

import argparse
from hashlib import sha256
import json
from pathlib import Path
import subprocess
import sys
import tempfile

if __package__:
    from .qualification_inventory import source_digest
else:
    from qualification_inventory import source_digest


CREATE = '''
import json,sys
from pathlib import Path
from decimal import Decimal
sys.path.insert(0,str(Path(sys.argv[1])/'src'))
from stratbox import __version__
from stratbox.sdk import LocalProfile
from stratbox.core.effects.contracts import EffectReceipt
from stratbox.shared.data.codecs.identity import exact_fingerprint
root=Path(sys.argv[2])
value={'amount':Decimal('123456789.000000000000001'),'period':'2026-11'}
with LocalProfile(root/'old-profile',artifact_root=root/'old-artifacts') as profile:
    profile.providers['effect_state'].begin(EffectReceipt('unresolved-prior-effect',
        'fixture.external_write','unknown',intent={'destination':'preserved-original-destination'}))
    with profile.box.invoke('command.value.encode',inputs={'value':value}) as result:
        result.require()
        ref=result.accepted_use('representation')
        (root/'export.json').write_bytes(result.output('representation').data)
    metadata={'version':__version__,'stream_id':ref.stream_id,
        'accepted_value_id':ref.accepted_value_id,'value_identity':exact_fingerprint(value),
        'unknown_effect_status':profile.providers['effect_state'].get('unresolved-prior-effect').status}
(root/'prior.json').write_text(json.dumps(metadata))
'''

VERIFY_PRIOR = '''
import json,sys
from pathlib import Path
sys.path.insert(0,str(Path(sys.argv[1])/'src'))
from stratbox.sdk import LocalProfile
root=Path(sys.argv[2])
with LocalProfile(root/'old-profile',artifact_root=root/'old-artifacts') as profile:
    assert profile.providers['effect_state'].get('unresolved-prior-effect').status=='unknown'
    assert profile.journal.stream_id==json.loads((root/'prior.json').read_text())['stream_id']
    owner = getattr(profile._runtime, 'store', profile.journal)
    owner.validate_integrity()
'''


def tree_digest(directory):
    digest = sha256()
    for path in sorted(directory.rglob('*')):
        if path.is_file():
            name, content = path.relative_to(directory).as_posix().encode(), path.read_bytes()
            digest.update(len(name).to_bytes(8, 'big') + name)
            digest.update(len(content).to_bytes(8, 'big') + content)
    return digest.hexdigest()


def probe(repository, baseline):
    before = source_digest(repository)
    baseline_identity = source_digest(baseline)
    sys.path.insert(0, str(repository / 'src'))
    from stratbox import __version__
    from stratbox.sdk import LocalProfile
    from stratbox.shared.data.materials.carriers import Material
    from stratbox.shared.data.codecs.identity import exact_fingerprint
    from stratbox.shared.errors import StratboxValueError
    from stratbox.core.storage.schema import STORAGE_EPOCH
    checks = {}
    with tempfile.TemporaryDirectory(prefix='stratbox-lifecycle-cutover-') as temporary:
        root = Path(temporary)
        subprocess.run([sys.executable, '-I', '-c', CREATE, str(baseline), str(root)], check=True,
            capture_output=True, text=True)
        prior = json.loads((root / 'prior.json').read_text())
        checks['actual_prior_build_profile_created'] = prior['version'] != __version__
        historical_before = tree_digest(root / 'old-profile')
        artifacts_before = tree_digest(root / 'old-artifacts')
        try:
            profile = LocalProfile(root / 'old-profile', artifact_root=root / 'old-artifacts')
        except StratboxValueError as error:
            refusal = error.code
            checks['incompatible_profile_refused'] = refusal == 'storage.schema_incompatible'
        else:
            profile.close()
            raise AssertionError('The current build admitted its incompatible historical profile.')
        checks['historical_profile_unchanged_on_refusal'] = tree_digest(root / 'old-profile') == historical_before
        checks['historical_artifacts_unchanged_on_refusal'] = tree_digest(root / 'old-artifacts') == artifacts_before
        exported = (root / 'export.json').read_bytes()
        with LocalProfile(root / 'new-profile', artifact_root=root / 'new-artifacts') as current:
            with current.box.invoke('command.value.decode',
                    inputs={'representation': Material(exported, 'application/json')}) as decoded:
                decoded.require()
                value = decoded.output('value')
                ref = decoded.accepted_use('value')
                checks['exact_exported_value_restored'] = exact_fingerprint(value) == prior['value_identity']
                checks['new_exact_occurrence_established'] = ref.stream_id != prior['stream_id']
                checks['new_occurrence_has_no_source_claim_transfer'] = current.box.evidence.qualifications(ref).claims == ()
            checks['fresh_profile_has_distinct_stream'] = current.journal.stream_id != prior['stream_id']
            checks['prior_uncertain_effect_was_not_repeated'] = current.providers['effect_state'].get('unresolved-prior-effect') is None
            current.box.session.store.validate_integrity()
            checks['new_canonical_ledger_integrity'] = True
        checks['fresh_profile_uses_target_epoch'] = json.loads((root / 'new-profile/schema.json').read_text())['epoch'] == STORAGE_EPOCH
        checks['original_export_bytes_unchanged'] = (root / 'export.json').read_bytes() == exported
        subprocess.run([sys.executable, '-I', '-c', VERIFY_PRIOR, str(baseline), str(root)], check=True,
            capture_output=True, text=True)
        checks['prior_build_still_reads_original_stream_and_unknown_receipt'] = True
        checks['original_unknown_effect_preserved'] = prior['unknown_effect_status'] == 'unknown'
    checks['source_trees_unchanged'] = before == source_digest(repository) and baseline_identity == source_digest(baseline)
    return {'schema': 'stratbox.lifecycle-cutover/1', 'status': 'passed' if all(checks.values()) else 'failed',
        'source_sha256': before, 'baseline_source_sha256': baseline_identity,
        'harness_sha256': sha256(Path(__file__).read_bytes()).hexdigest(),
        'package_version': __version__, 'prior_package_version': prior['version'],
        'storage_epoch': STORAGE_EPOCH, 'checks': checks,
        'scope': 'Actual old-build profile refusal and fresh-profile portable-value ingestion; original uncertain effect preserved, no cross-profile authority import.'}


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--repository', type=Path, default=Path(__file__).resolve().parents[1])
    parser.add_argument('--baseline', type=Path, required=True)
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args(argv)
    report = probe(args.repository.resolve(), args.baseline.resolve())
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(report, indent=2, sort_keys=True) + '\n', encoding='utf-8')
    print(json.dumps({key: report[key] for key in ('status', 'checks')}))
    return report['status'] != 'passed'


if __name__ == '__main__':
    raise SystemExit(main())
