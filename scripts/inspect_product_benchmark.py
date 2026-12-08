"""Cold-check a completed native product sample and its derived source cut.

Run before relocating the sample's surviving profile. This is a separate
qualification phase, not part of its latency sample. Interrupted progress is
inspected by benchmark_progress.cold_prefix and cannot enter this positive path.
"""
from __future__ import annotations

import argparse
from dataclasses import asdict
from hashlib import sha256
import json
from pathlib import Path
import sys
from time import perf_counter


def inspect(repository, sample_path):
    sys.path.insert(0, str(repository / 'src'))
    if __package__:
        from .qualification_inventory import source_digest
    else:
        from qualification_inventory import source_digest
    from stratbox.core.storage.evidence.store import StateEvidenceStore
    from stratbox.core.runtime.source_projection import advance_source_state
    from stratbox.core.storage.source_state import SQLiteSourceState
    from stratbox.core.storage.source_state.ports import decode
    from stratbox.shared.data.codecs.identity import fingerprint
    from stratbox.shared.data.datasets.models import SourceDataset
    from stratbox.shared.data.state_evidence import AcceptedUseRef
    from stratbox.shared.identity import ByteIdentity
    sample = json.loads(sample_path.read_text())
    if sample.get('case', {}).get('kind') not in {'managed', 'history_shared', 'history_shared_phased', 'recovery'}:
        raise ValueError('This finite inspector supports controlled managed/source-use, shared-history and restored-recovery cases only.')
    if sample.get('outcome') != 'completed' or not sample.get('source_unchanged'):
        raise ValueError('Positive cold inspection requires a completed source-unchanged native sample.')
    before = source_digest(repository)
    if before != sample['source_before_sha256'] or before != sample['source_after_sha256']:
        raise ValueError('Cold inspection must use the exact source that produced the native sample.')
    root = Path(sample['surviving_observations']['profile_root'])
    restored = (root / 'restored' / 'journal').is_dir()
    owner_root = root / 'restored' if restored else root / 'profile'
    for path in (owner_root / 'journal' / 'schema.json',
                 owner_root / 'journal' / 'ledger.sqlite', owner_root / 'source-state.sqlite'):
        if not path.is_file():
            raise FileNotFoundError('A positive cold-inspection owner is absent: ' + str(path))
    journal_limits = dict(sample['configuration']['journal'])
    state_limits = dict(sample['configuration']['persistent']['source_state'])
    started = perf_counter()
    with StateEvidenceStore.open(owner_root / 'journal', **journal_limits) as store, SQLiteSourceState(
            owner_root / 'source-state.sqlite', **state_limits) as state:
        journal = store.journal
        checkpoint = advance_source_state(state, journal, store.evidence,
            store.capacity.reconcile_projection_capacity, max_pages=1000, page_limit=1000)
        if checkpoint.applied_through != journal.checkpoint().tail:
            raise AssertionError('The derived projection did not reach the exact committed tail.')
        rows = store._backend._db.execute('''SELECT a.accepted_id,a.value_identity FROM product_slots s
            JOIN accepted_uses a ON a.accepted_id=s.current_id WHERE a.retired=0''').fetchall()
        if len(rows) != 1:
            raise AssertionError('The controlled fixture must have exactly one current published edition.')
        reference = AcceptedUseRef(journal.stream_id, *rows[0])
        edition = store.evidence.value(reference, max_bytes=64 * 1024**2)
        token = store.products.product_token(edition.slot)
        if token.current != reference or token.generation != sample['reads']['current_generation']:
            raise AssertionError('Cold publication identity/generation differs from the native selected cut.')
        artifacts = sample.get('artifact_references', ())
        if {item['stage'] for item in artifacts} != {'view', 'render', 'retention'}:
            raise AssertionError('The native sample omitted its exact artifact qualification occurrences.')
        expected_scopes = {'fixture.product.' + str(i) for i in range(sample['case']['source_uses'])}
        artifact_claims = []
        for item in artifacts:
            artifact = AcceptedUseRef(**item['reference'])
            page = store.evidence.qualifications(artifact, limit=10000, scan_limit=10000, max_bytes=1024**3)
            if (not page.complete or len(page.claims) != sample['case']['source_uses']
                    or len({claim.proof_ref for claim in page.claims}) != sample['case']['source_uses']
                    or {claim.scope.key for claim in page.claims} != expected_scopes
                    or any(claim.kind != 'artifact_representation' or claim.scope.kind != 'source'
                        or claim.subject.accepted_use != artifact
                        or claim.subject.value_identity != artifact.value_identity
                        or claim.outcome != 'pass' or claim.proof_ref is None
                        or claim.rule.rule_id != item['producer'] + '.artifact_representation'
                        for claim in page.claims)):
                raise AssertionError('Cold artifact qualification lost an exact source scope or accepted subject.')
            artifact_claims.append({'stage': item['stage'], 'claims': len(page.claims),
                'claim_set_identity': fingerprint(page.claims), 'logical_bytes': page.bytes_used,
                'per_claim_canonical_authority_witnesses_checked': True})
        for member in edition.manifest.members:
            value = store.evidence.value(member.content, max_bytes=64 * 1024**2)
            if not isinstance(value, SourceDataset):
                raise AssertionError('The controlled current edition no longer names its scientific dataset.')
            if len(value.source_uses) != sample['case']['source_uses']:
                raise AssertionError('Cold scientific source-use cardinality differs from the native input.')
            if fingerprint(value.source_uses) != sample['fixture_identity']['source_uses_identity']:
                raise AssertionError('Cold logical source identities differ from the native exact vector.')
            if fingerprint(value) != sample['fixture_identity']['accepted_content_identity']:
                raise AssertionError('Cold accepted scientific content differs from the exact native value.')
            if fingerprint(value.rows) != sample['fixture_identity']['row_sha256']:
                raise AssertionError('Cold numerical rows differ from the controlled source fixture.')
            files_root = (root / 'files').resolve()
            path = (files_root / member.artifact.reference.location).resolve()
            if not path.is_relative_to(files_root):
                raise AssertionError('The fixture representation escaped its declared local artifact root.')
            digest = sha256()
            size = 0
            with path.open('rb') as stream:
                while block := stream.read(1024**2):
                    digest.update(block)
                    size += len(block)
            if ByteIdentity(digest.hexdigest(), size) != member.artifact.byte_identity:
                raise AssertionError('Cold retained representation bytes differ from the exact declared member.')
        canonical = store.usage()
        projected = state.storage_usage()
        result_count = state._db.execute('SELECT count(*) FROM result_index').fetchone()[0]
        link_count = state._db.execute('SELECT count(*) FROM source_links').fetchone()[0]
        summary_links = sum(decode(payload).source_link_count for (payload,) in
            state._db.execute('SELECT payload FROM result_index'))
        if result_count != canonical['accepted_uses'] or link_count != summary_links:
            raise AssertionError('Canonical occurrences and normalized projection cardinalities disagree.')
        if not state.validate_integrity():
            raise AssertionError('The derived source-state integrity check failed.')
        result = {'schema': 'stratbox.product-benchmark-cold-inspection/1', 'status': 'passed',
            'sample_path': str(sample_path), 'sample_sha256': sha256(sample_path.read_bytes()).hexdigest(),
            'harness_sha256': sha256(Path(__file__).read_bytes()).hexdigest(),
            'source_sha256': before, 'restored_profile': restored,
            'current_edition': asdict(reference), 'canonical_usage': canonical,
            'source_state_usage': projected, 'projection_checkpoint': asdict(checkpoint),
            'projection_results': result_count, 'projection_links': link_count,
            'exact_scientific_rows_sources_and_retained_bytes': True,
            'artifact_claims': artifact_claims,
            'positive_economic_scientific_qualification_required': False,
            'scientific_content_scope': 'Numerical content identity is exact; the empty-domain fixture does not require positive economic scientific qualification.',
            'scope': 'Exact current member readback, committed occurrence counts and normalized source-state integrity; not full canonical payload/recovery qualification.'}
    after = source_digest(repository)
    result.update(source_after_sha256=after, source_unchanged=before == after,
        elapsed_seconds=perf_counter() - started)
    if not result['source_unchanged']:
        result['status'] = 'source_changed'
    return result


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--repository', type=Path, default=Path(__file__).resolve().parents[1])
    parser.add_argument('--sample', type=Path, required=True)
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args(argv)
    report = inspect(args.repository.resolve(), args.sample.resolve())
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(report, indent=2, sort_keys=True) + '\n')
    print(json.dumps({key: report[key] for key in ('status', 'source_unchanged', 'projection_results', 'projection_links')}))
    return int(report['status'] != 'passed')


if __name__ == '__main__':
    raise SystemExit(main())
