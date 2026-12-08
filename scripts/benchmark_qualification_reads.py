"""Compare exact qualification queries before and after indexed traversal.

Both variants execute the current canonical reader against the same immutable
retained occurrence. Legacy paths run with and without the decoded-object cache;
the indexed path avoids repeated structural reads. Authority checks, cut and
exact claims must remain equal; admission bytes expose the removed reads. This
isolates an owner mechanism; it is not an end-to-end predecessor comparison.
"""
from __future__ import annotations

import argparse
from collections import Counter, defaultdict
from dataclasses import asdict
from hashlib import sha256
import json
from pathlib import Path
import resource
import statistics
import sys
from time import perf_counter
from types import SimpleNamespace

if __package__:
    from .benchmark_progress import WorkerProgress, atomic_json
    from .qualification_inventory import source_digest
else:
    from benchmark_progress import WorkerProgress, atomic_json
    from qualification_inventory import source_digest


def capture(repository, sample_path, journal_path, output, samples):
    sys.path.insert(0, str(repository / 'src'))
    from stratbox.core.storage.evidence.store import StateEvidenceStore
    from stratbox.core.storage.evidence import lifecycle
    from stratbox.shared.data.codecs.identity import fingerprint
    from stratbox.shared.data.state_evidence import AcceptedUseRef
    if output.exists():
        raise FileExistsError('Retain the original native capture and choose another output.')
    if not (journal_path / 'ledger.sqlite').is_file():
        raise FileNotFoundError('The retained exact journal is absent.')
    source = source_digest(repository)
    harness = {name: sha256((Path(__file__).parent / name).read_bytes()).hexdigest()
        for name in ('benchmark_qualification_reads.py', 'benchmark_progress.py',
                     'qualification_inventory.py', 'qualification_evidence.py')}
    native = json.loads(sample_path.read_text())
    report = {'schema': 'stratbox.qualification-query-pair/1', 'status': 'incomplete',
        'source_before_sha256': source, 'harness_sources': harness,
        'case': {'name': 'exact-qualification-query', 'samples_per_variant': samples, 'warmups_per_variant': 1},
        'allocation_tracking': False, 'calls': [], 'measurements': [],
        'fixture_sample': str(sample_path), 'fixture_sample_sha256': sha256(sample_path.read_bytes()).hexdigest(),
        'fixture_source_sha256': native['source_before_sha256'],
        'comparison': 'Current owner with legacy item-at-a-time traversal (uncached/cached) versus bounded indexed traversal (cached).',
        'limits': {'limit': 10000, 'scan_limit': 10000, 'max_bytes': 256*1024**2},
        'scope': 'Read-only exact retained occurrence; no claim that its earlier producer source is current.',
        'sampling_limits': ['One interpreter and owner; call-local caches are new for every query.',
            'Both variants are warmed once; allocation tracing is absent; no end-to-end latency SLA.']}
    meter = SimpleNamespace(phase='open', counts=defaultdict(Counter))
    output.parent.mkdir(parents=True, exist_ok=True)
    atomic_json(output, report)
    cache_factory = lifecycle.ProofReadCache
    indexed_factory = lifecycle.IndexedProofReader
    class LegacyReader:
        def __init__(self, ref, objects, **options):
            self.ref, self.objects = ref, objects
        def item(self, ordinal):
            return lifecycle.proof_item(self.ref, ordinal, self.objects, max_bytes=self.objects.remaining)
    variants = ('legacy_uncached', 'legacy_cached', 'indexed_cached')
    with WorkerProgress(output.with_suffix('.progress.json'), report=report,
            meter=meter, profile_root=journal_path.parent) as progress, StateEvidenceStore.checkpoint_view(
            journal_path, **native['configuration']['journal']) as store:
        backend = store._backend
        objects = backend.objects
        rows = backend._db.execute("SELECT accepted_id,value_identity FROM accepted_uses "
            "WHERE producer='command.view.prepare' AND retired=0").fetchall()
        if len(rows) != 1:
            raise ValueError('The controlled fixture must identify exactly one original accepted View output.')
        reference = AcceptedUseRef(store.journal.stream_id, *rows[0])
        expected = backend._db.execute("SELECT count(*) FROM authority WHERE accepted_id=? "
            "AND kind='qualification_claim'", (reference.accepted_value_id,)).fetchone()[0]
        report['reference'], report['expected_claims'] = asdict(reference), expected
        get, stamp = objects.get, objects._object_stamp
        def counted_get(ref, **options):
            meter.counts[meter.phase]['verified_object_decodes'] += 1
            meter.counts[meter.phase]['verified_object_decode_bytes'] += ref.size
            return get(ref, **options)
        def counted_stamp(ref):
            meter.counts[meter.phase]['immutable_stamp_checks'] += 1
            return stamp(ref)
        objects.get, objects._object_stamp = counted_get, counted_stamp
        signatures = set()
        try:
            for index in range(samples + 1):
                for variant in variants:
                    role = 'warmup' if index == 0 else 'measured'
                    meter.phase = f'{variant}-{role}-{index}'
                    lifecycle.ProofReadCache = (lambda objects: objects) if variant == 'legacy_uncached' else cache_factory
                    lifecycle.IndexedProofReader = indexed_factory if variant == 'indexed_cached' else LegacyReader
                    cpu = resource.getrusage(resource.RUSAGE_SELF)
                    started = perf_counter()
                    page = store.evidence.qualifications(reference, **report['limits'])
                    seconds = perf_counter() - started
                    after = resource.getrusage(resource.RUSAGE_SELF)
                    if not page.complete or len(page.claims) != expected:
                        raise AssertionError('The exact complete claim set was not returned.')
                    signature = fingerprint((page.accepted_use, page.claims, page.knowledge_cut, page.cursor, page.scanned))
                    signatures.add(signature)
                    if len(signatures) != 1:
                        raise AssertionError('Reader selection changed exact claims, scan count or knowledge cut.')
                    row = {'variant': variant, 'role': role, 'index': index,
                        'seconds': seconds, 'cpu_seconds': after.ru_utime+after.ru_stime-cpu.ru_utime-cpu.ru_stime,
                        'logical_bytes': page.bytes_used, 'claims': len(page.claims),
                        'exact_claims_cut_and_scan_identity': signature, 'counters': dict(meter.counts[meter.phase])}
                    report['measurements'].append(row)
                    report['calls'].append({'outcome': 'completed', 'phase': meter.phase})
                    progress.completed(meter.phase)
                    atomic_json(output, report)
                    print(json.dumps({key: row[key] for key in ('variant', 'role', 'index', 'seconds', 'claims')}), flush=True)
        finally:
            lifecycle.ProofReadCache = cache_factory
            lifecycle.IndexedProofReader = indexed_factory
            objects.get, objects._object_stamp = get, stamp
        report['exact_claims_cut_and_scan_identity'] = next(iter(signatures))
    report['summary'] = {}
    for variant in variants:
        rows = [row for row in report['measurements'] if row['variant'] == variant and row['role'] == 'measured']
        report['summary'][variant] = {key: {'median': statistics.median(row[key] for row in rows),
            'min': min(row[key] for row in rows), 'max': max(row[key] for row in rows)}
            for key in ('seconds', 'cpu_seconds', 'logical_bytes')}
    after = source_digest(repository)
    after_harness = {name: sha256((Path(__file__).parent / name).read_bytes()).hexdigest() for name in harness}
    harness_unchanged = after_harness == harness
    report.update(source_after_sha256=after, source_unchanged=after == source,
        harness_unchanged=harness_unchanged,
        status='passed' if after == source and harness_unchanged else 'source_or_harness_changed')
    atomic_json(output, report)
    return report


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--repository', type=Path, default=Path(__file__).resolve().parents[1])
    parser.add_argument('--sample', type=Path, required=True)
    parser.add_argument('--journal', type=Path, required=True)
    parser.add_argument('--samples', type=int, default=5, choices=range(1, 6))
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args(argv)
    report = capture(args.repository.resolve(), args.sample.resolve(), args.journal.resolve(), args.output.resolve(), args.samples)
    return int(report['status'] != 'passed')


if __name__ == '__main__':
    raise SystemExit(main())
