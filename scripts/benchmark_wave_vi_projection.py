"""Measure the exact normalized projection independently of publisher catalogs.

Each sample uses a fresh SQLite database, unchanged finite limits, one accepted
occurrence and an independently varied source-use vector. Source payloads and
checkpoint/usage integrity are checked after apply, replay and cold reopen.
"""
from __future__ import annotations

import argparse
from collections import Counter
from datetime import datetime, timezone
from hashlib import sha256
import json
from pathlib import Path
import resource
import sys
import tempfile
from time import perf_counter
from types import SimpleNamespace


def sample(repository, count):
    sys.path.insert(0, str(repository / 'src'))
    from stratbox.core.observability.projections.source_state import project_page
    from stratbox.core.storage.source_state.sqlite import SQLiteSourceState
    from stratbox.shared.data.journal import JournalFact, JournalPage
    from stratbox.shared.data.source_context import SourceCoordinate, SourceUse
    moment = datetime(2026, 12, 2, tzinfo=timezone.utc)
    fact = JournalFact(1, 'acceptance.committed', 'fixture', 'fixture',
        'command.observations.validate', None, None, None, {}, moment, 'fixture')
    page = JournalPage('fixture', 0, 1, (fact,), 1)
    record = {'accepted_value_id': 'accepted', 'value_identity': 'scientific-value',
        'producer_action_id': 'command.observations.validate', 'producer_authority': 'validation',
        'output_authority_epoch': 2, 'source_uses': tuple(SourceUse(SourceCoordinate('source.' + str(i)),
            'input', 'verified') for i in range(count)), 'data_stage': 'observations'}
    started = perf_counter()
    batch = project_page(page, SimpleNamespace(acceptance_records=lambda _: (record,)))
    normalize_ms = (perf_counter() - started) * 1000
    statements = Counter()
    with tempfile.TemporaryDirectory(prefix='stratbox-projection-benchmark-') as temporary:
        path = Path(temporary) / 'state.sqlite'
        with SQLiteSourceState(path) as state:
            def trace(statement):
                statements[statement.split(None, 1)[0].upper()] += 1
            state._db.set_trace_callback(trace)
            started = perf_counter()
            checkpoint = state.apply_page(page, batch)
            apply_ms = (perf_counter() - started) * 1000
            apply_statements = dict(statements)
            statements.clear()
            before = state.storage_usage()
            started = perf_counter()
            assert state.apply_page(page, batch) == checkpoint
            replay_ms = (perf_counter() - started) * 1000
            assert state.storage_usage() == before
            assert state.validate_integrity()
            digest = sha256()
            for table in ('result_index', 'source_coordinates', 'source_links', 'current_pointers', 'projection_meta'):
                for row in state._db.execute('SELECT id,payload FROM ' + table + ' ORDER BY id'):
                    digest.update(json.dumps((table, *row), separators=(',', ':')).encode())
            canonical_digest = digest.hexdigest()
        started = perf_counter()
        with SQLiteSourceState(path) as cold:
            assert cold.checkpoint('fixture') == checkpoint
            assert {key: value for key, value in cold.storage_usage().items() if key.startswith(('hot_', 'archive_'))} == {
                key: value for key, value in before.items() if key.startswith(('hot_', 'archive_'))}
            assert cold.validate_integrity()
            assert cold._db.execute('SELECT count(*) FROM source_links').fetchone()[0] == count
        reopen_verify_ms = (perf_counter() - started) * 1000
        size = path.stat().st_size
    return {'source_uses': count, 'normalize_ms': normalize_ms, 'apply_ms': apply_ms,
        'replay_ms': replay_ms, 'cold_reopen_integrity_ms': reopen_verify_ms,
        'apply_sql_statements': apply_statements, 'usage': before, 'database_bytes': size,
        'projection_digest': canonical_digest, 'exact_replay_and_reopen': True,
        'rss_peak_bytes': resource.getrusage(resource.RUSAGE_SELF).ru_maxrss *
            (1 if sys.platform == 'darwin' else 1024)}


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--repository', type=Path, default=Path(__file__).resolve().parents[1])
    parser.add_argument('--uses', type=int, default=4000)
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args(argv)
    if not 0 <= args.uses <= 10000:
        parser.error('--uses must be between zero and 10000')
    if __package__:
        from .qualification_inventory import source_digest
    else:
        from qualification_inventory import source_digest
    repository = args.repository.resolve()
    before = source_digest(repository)
    report = sample(repository, args.uses)
    report.update(schema='stratbox.wave-vi-projection-benchmark/1',
        source_before_sha256=before, source_after_sha256=source_digest(repository),
        harness_sha256=sha256(Path(__file__).read_bytes()).hexdigest(),
        sampling='One bounded native sample; no latency distribution claim.',
        allocation_tracking=False)
    report['source_unchanged'] = report['source_before_sha256'] == report['source_after_sha256']
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(report, indent=2, sort_keys=True) + '\n')
    print(json.dumps(report))


if __name__ == '__main__':
    main()
