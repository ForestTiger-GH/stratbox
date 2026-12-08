"""Probe compact fact growth and transactional limits on offline source data."""
from __future__ import annotations

import argparse
from collections import Counter
import json
from pathlib import Path
import subprocess
import sys
import tempfile
from time import perf_counter

if __package__:
    from .benchmark_wave_i_closure import source_state
else:
    from benchmark_wave_i_closure import source_state


def forward(inputs, settings, context):
    return {'value': inputs['value']}


def probe(repository, *, observation_count=15000):
    from stratbox.actions.catalog import ActionCatalog, DomainCatalog, catalog_snapshot
    from stratbox.actions.model import CommandDefinition, MethodRef, PortContract, ReuseContract
    from stratbox.core.runtime.source_projection import advance_source_state
    from stratbox.core.storage.evidence.fact_stream import _record_bytes
    from stratbox.core.storage.evidence.store import StateEvidenceStore
    from stratbox.core.storage.source_state.errors import SourceStateCapacityExceeded
    from stratbox.core.storage.source_state.sqlite import SQLiteSourceState
    from stratbox.sdk import StrategyBox
    from stratbox.shared.build import implementation_identity
    from stratbox.shared.data.datasets.models import SourceDataset
    from stratbox.shared.data.source_context import SourceCoordinate, SourceUse
    from stratbox.shared.errors import StratboxValueError

    before = source_state(repository, implementation_identity)
    definition = CommandDefinition('command.fixture.limit_probe',
        inputs={'value': PortContract('dataset', SourceDataset)},
        outputs={'value': PortContract('dataset', SourceDataset)},
        method=MethodRef('wave_ii_limits_fixture:forward'),
        action_stage='calculate', data_stages={'value': 'observations'},
        reuse=ReuseContract(shareable=False, completed=False))
    snapshot = catalog_snapshot(actions=ActionCatalog({definition.id: definition}), domains=DomainCatalog({}))
    rows = tuple({'subject': str(index), 'value': index} for index in range(observation_count))
    record_limit = 4096
    results = {}
    for name, count in (('projection_growth', 50), ('compact_journal_growth', 4000)):
        dataset = SourceDataset('fixture.large', rows,
            source_uses=tuple(SourceUse(SourceCoordinate('fixture.source.' + str(index)),
                'interpreted_source', 'domain_validated') for index in range(count)))
        with tempfile.TemporaryDirectory(prefix='stratbox-limits-') as directory:
            with StateEvidenceStore.memory(max_record_bytes=record_limit) as store, SQLiteSourceState(
                    Path(directory) / 'state.sqlite', max_record_bytes=record_limit) as state:
                journal = store.journal
                started = perf_counter()
                with StrategyBox(snapshot=snapshot, store=store, providers={'source_state': state},
                        build_identity='functional-core-limits') as box:
                    with box.invoke(definition.id, inputs={'value': dataset}) as result:
                        outcome = result.outcome
                        codes = tuple(sorted(result.diagnostic_codes))
                        diagnostics = [{'code': value.code, 'context': dict(value.context)} for value in result.diagnostics]
                        assert outcome == 'succeeded', diagnostics
                        reference = result.accepted_use('value')
                elapsed = perf_counter() - started
                facts = journal.read(limit=1000)
                counts = Counter(fact.kind for fact in facts)
                acceptance, = (fact for fact in facts if fact.kind == 'acceptance.committed')
                acceptance_bytes = len(_record_bytes(acceptance))
                assert max(len(_record_bytes(fact)) for fact in facts) <= record_limit
                assert store.evidence.accepted_record(reference)['source_uses'] == dataset.source_uses
                canonical = store.usage()
                reconcile = store.capacity.reconcile_projection_capacity
                started = perf_counter()
                checkpoint = advance_source_state(state, journal, store.evidence, reconcile)
                projection_seconds = perf_counter() - started
                usage = state.storage_usage()
                assert usage['logical_rows']['result_index'] == 1
                assert usage['logical_rows']['source_links'] == count
                assert checkpoint.applied_through == journal.checkpoint().tail
                results[name] = {'observations': len(rows), 'source_uses': count, 'outcome': outcome,
                    'accepted_output': True, 'diagnostic_codes': codes, 'diagnostics': diagnostics,
                    'journal': {'max_record_bytes': record_limit, 'max_records': canonical['max_records'],
                        'max_bytes': canonical['max_bytes'], 'retained_bytes': canonical['bytes'],
                        'records': canonical['records'], 'kinds': dict(counts),
                        'acceptance_record_bytes': acceptance_bytes},
                    'projection': {'max_record_bytes': state.max_record_bytes, 'usage': usage,
                        'applied_through': checkpoint.applied_through},
                    'execution_seconds': elapsed, 'projection_seconds': projection_seconds}
                print(json.dumps({'case': name, 'outcome': outcome, 'event_bytes': acceptance_bytes}), flush=True)

                if name == 'projection_growth':
                    # The detached consumer tests replay rollback independently of
                    # the live store's projection capacity admission.
                    with SQLiteSourceState(Path(directory) / 'refused.sqlite', max_records=count,
                            max_record_bytes=record_limit) as refused:
                        head_before = journal.checkpoint()
                        try:
                            advance_source_state(refused, journal, store.evidence, reconcile,
                                consumer_id='limit-probe')
                        except SourceStateCapacityExceeded as error:
                            assert error.dimension == 'records'
                            report = {'code': error.code, 'context': dict(error.context)}
                        else:
                            raise AssertionError('The undersized projection accepted the page')
                        usage = refused.storage_usage()
                        assert usage['hot_records'] == usage['hot_bytes'] == 0
                        assert refused.checkpoint(journal.stream_id) is None
                        head_after = journal.checkpoint()
                        assert head_after.tail == head_before.tail and head_after.consumers['limit-probe'] == 0
                        assert all(head_after.consumers[consumer] == cursor
                            for consumer, cursor in head_before.consumers.items())
                    results['projection_record_quota'] = report
                else:
                    head_before = journal.checkpoint()
                    try:
                        journal.append(kind='probe.oversize', run_id='x' * record_limit)
                    except StratboxValueError as error:
                        assert error.code == 'journal.record_limit'
                        assert error.context['actual_bytes'] > record_limit
                        report = {'code': error.code, 'context': dict(error.context)}
                    else:
                        raise AssertionError('The oversized fact was appended')
                    assert journal.checkpoint() == head_before
                    following = journal.append(kind='probe.complete', run_id='limit-probe')
                    assert following.sequence == head_before.tail + 1
                    results['journal_record_quota'] = report
    after = source_state(repository, implementation_identity)
    return {'schema': 'stratbox.functional-core-limit-probe/2', 'source_before': before,
        'source_after': after, 'source_unchanged': before == after, 'cases': results,
        'status': 'passed' if before == after else 'source_changed',
        'limits': [f'Synthetic dataset with {observation_count:,} observations and explicit finite source-use sets.',
            'One elapsed observation per diagnostic scenario.',
            'A quota refusal must preserve committed journal truth and transactional source-state checkpoints.']}


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--repository', type=Path, default=Path(__file__).resolve().parents[1])
    parser.add_argument('--output', type=Path, required=True)
    parser.add_argument('--observations', type=int,
        help='Use a smaller synthetic scientific body for a smoke run')
    args = parser.parse_args(argv)
    repository = args.repository.resolve()
    if args.observations is not None and not 1 <= args.observations <= 15000:
        parser.error('--observations must be within 1..15000')
    driver = repository / 'scripts' / Path(__file__).name
    if driver.resolve() != Path(__file__).resolve():
        if not driver.is_file():
            parser.error(f'The selected checkout has no probe driver at {driver}')
        command = [sys.executable, str(driver), '--output', str(args.output.resolve())]
        if args.observations is not None:
            command.extend(('--observations', str(args.observations)))
        return subprocess.run(command, cwd=repository, check=False).returncode
    sys.path.insert(0, str(repository / 'src'))
    sys.modules['wave_ii_limits_fixture'] = sys.modules[__name__]
    report = probe(repository, observation_count=args.observations or 15000)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(report, indent=2, sort_keys=True) + '\n')
    print(json.dumps({'output': str(args.output), 'status': report['status']}))
    return int(report['status'] != 'passed')


if __name__ == '__main__':
    raise SystemExit(main())
