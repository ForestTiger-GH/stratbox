"""Reproduce rich-fact and source-projection limits without changing quotas.

This finite diagnostic probe records source-linked record amplification and
transactional refusal. It does not claim to implement normalized evidence/state
storage or to qualify a live notebook workload.
"""
from __future__ import annotations

import argparse
from collections import Counter
import json
from pathlib import Path
import sys
import tempfile
from time import perf_counter

if __package__:
    from .benchmark_wave_i_closure import source_state
else:
    from benchmark_wave_i_closure import source_state


def forward(inputs, settings, context):
    return {'value': inputs['value']}


def probe(repository):
    from stratbox.actions.catalog import ActionCatalog, DomainCatalog, catalog_snapshot
    from stratbox.actions.model import CommandDefinition, MethodRef, PortContract, ReuseContract
    from stratbox.core.observability.journal.stream import MemoryJournal
    from stratbox.core.observability.projections.source_state import SourceStateIndex
    from stratbox.core.storage.source_state.sqlite import SQLiteSourceState
    from stratbox.sdk import StrategyBox
    from stratbox.shared.build import implementation_identity
    from stratbox.shared.data.datasets.models import SourceDataset
    from stratbox.shared.data.source_context import SourceCoordinate, SourceUse

    before = source_state(repository, implementation_identity)
    definition = CommandDefinition('command.fixture.limit_probe',
        inputs={'value': PortContract('dataset', SourceDataset)},
        outputs={'value': PortContract('dataset', SourceDataset)},
        method=MethodRef('wave_ii_limits_fixture:forward'),
        action_stage='calculate', data_stages={'value': 'observations'},
        reuse=ReuseContract(shareable=False, completed=False))
    snapshot = catalog_snapshot(actions=ActionCatalog({definition.id: definition}), domains=DomainCatalog({}))
    rows = tuple({'subject': str(index), 'value': index} for index in range(15000))
    results = {}
    for name, count, state_record_limit in (('projection_growth', 50, 1024**2),
            ('projection_record_quota', 50, 4096), ('journal_record_quota', 4000, 1024**2)):
        dataset = SourceDataset('fixture.large', rows,
            source_uses=tuple(SourceUse(SourceCoordinate('fixture.source.' + str(index)),
                'interpreted_source', 'domain_validated') for index in range(count)))
        journal = MemoryJournal()
        with tempfile.TemporaryDirectory(prefix='stratbox-limits-') as directory:
            state = SQLiteSourceState(Path(directory) / 'state.sqlite', max_record_bytes=state_record_limit)
            try:
                started = perf_counter()
                with StrategyBox(snapshot=snapshot, journal=journal, build_identity='functional-core-limits') as box:
                    with box.invoke(definition.id, inputs={'value': dataset}) as result:
                        outcome = result.outcome
                        codes = tuple(sorted(result.diagnostic_codes))
                        diagnostics = [{'code': value.code, 'context': dict(value.context)} for value in result.diagnostics]
                        accepted = bool(result.outputs)
                elapsed = perf_counter() - started
                counts = Counter(fact.kind for fact in journal.read(limit=1000))
                initial_usage = state.storage_usage()
                projection_error = None
                started = perf_counter()
                try:
                    checkpoint = SourceStateIndex(state).advance(journal)
                    applied = checkpoint.applied_through
                except Exception as error:
                    projection_error = {'type': type(error).__name__, 'code': getattr(error, 'code', None),
                        'context': dict(getattr(error, 'context', {}))}
                    checkpoint = state.checkpoint(journal.stream_id)
                    applied = checkpoint.applied_through if checkpoint else 0
                projection_seconds = perf_counter() - started
                usage = state.storage_usage()
                row = {'observations': len(rows), 'source_uses': count, 'outcome': outcome,
                    'accepted_output': accepted, 'diagnostic_codes': codes, 'diagnostics': diagnostics,
                    'journal': {'max_record_bytes': journal.max_record_bytes, 'max_records': journal.capacity,
                        'max_bytes': journal.max_bytes, 'retained_bytes': journal._bytes,
                        'records': sum(counts.values()), 'kinds': dict(counts)},
                    'projection': {'max_record_bytes': state.max_record_bytes, 'initial_usage': initial_usage,
                        'usage': usage, 'applied_through': applied, 'error': projection_error},
                    'execution_seconds': elapsed, 'projection_seconds': projection_seconds}
                if name == 'projection_growth':
                    assert outcome == 'succeeded' and projection_error is None and usage['hot_records'] == count, row
                elif name == 'projection_record_quota':
                    assert outcome == 'succeeded' and projection_error is not None, row
                    assert projection_error['context']['dimension'] == 'record_bytes', row
                    assert usage['hot_records'] == usage['hot_bytes'] == applied == 0, row
                else:
                    assert not accepted and 'journal.record_limit' in codes, row
                results[name] = row
                print(json.dumps({'case': name, 'outcome': outcome, 'diagnostics': codes,
                    'projection_error': projection_error}), flush=True)
            finally:
                state.close()
    after = source_state(repository, implementation_identity)
    return {'schema': 'stratbox.functional-core-limit-probe/1', 'source_before': before,
        'source_after': after, 'source_unchanged': before == after, 'cases': results,
        'status': 'passed' if before == after else 'source_changed',
        'limits': ['Synthetic 15,000-observation dataset and explicit finite source-use sets.',
            'One elapsed observation per diagnostic scenario; these are not repeated performance statistics.',
            'Source-linked rich records remain intentionally unnormalized in this wave.',
            'A quota refusal must preserve committed journal truth and transactional source-state checkpoints.']}


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--repository', type=Path, default=Path(__file__).resolve().parents[1])
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args(argv)
    repository = args.repository.resolve()
    sys.path.insert(0, str(repository / 'src'))
    sys.modules['wave_ii_limits_fixture'] = sys.modules[__name__]
    report = probe(repository)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(report, indent=2, sort_keys=True) + '\n')
    print(json.dumps({'output': str(args.output), 'status': report['status']}))
    return int(report['status'] != 'passed')


if __name__ == '__main__':
    raise SystemExit(main())
