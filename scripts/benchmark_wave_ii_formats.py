"""Qualify the same offline DBF -> CSV/evidence -> ZIP route on two checkouts.

Four independently executed pipelines use one or four worker/CPU/parse slots.
Both commands disable physical reuse. Five timings and a separate allocation
sample verify exact CSV lexemes, deleted ordinals, member bytes and ZIP identity.
"""
from __future__ import annotations

import argparse
from collections import Counter
from dataclasses import replace
from datetime import datetime, timezone
from hashlib import sha256
from io import BytesIO
import json
from pathlib import Path
import platform
import resource
import sys
from zipfile import ZipFile

if __package__:
    from .benchmark_wave_i_closure import measured, source_state
    from .benchmark_wave_ii import _dbf, _facts, _settings_class
else:
    from benchmark_wave_i_closure import measured, source_state
    from benchmark_wave_ii import _dbf, _facts, _settings_class


BUILD = 'functional-core-format-performance'


def benchmark(repository, samples):
    import stratbox
    from stratbox.actions.catalog import catalog_snapshot
    from stratbox.actions.model import Call, GraphBody, InputRef, OperationDefinition, OutputRef, ReuseContract
    from stratbox.sdk import StrategyBox
    from stratbox.shared.build import implementation_identity
    from stratbox.shared.data.dbf import DBFPreservationPolicy
    from stratbox.shared.data.materials.carriers import Material

    if not Path(stratbox.__file__).resolve().is_relative_to(repository / 'src'):
        raise RuntimeError('Imported package is not from the selected checkout')
    before = source_state(repository, implementation_identity)
    data = _dbf(1000)
    material, policy = Material(data), DBFPreservationPolicy()
    expected_csv = ('CODE,VALUE\n' + ''.join(f'{number:08d},{number}.125\n' for number in range(1000))).encode()
    deleted = tuple(number + 1 for number in range(0, 1000, 17))
    expected_names = ('source.dbf', 'table.csv', 'preservation.json')
    standard, Settings = catalog_snapshot(), _settings_class()
    export = replace(standard.actions.definitions['command.dbf.export_csv'],
        id='command.benchmark.formats_csv', reuse=ReuseContract(shareable=False, completed=False))
    pack = replace(standard.actions.definitions['command.archive.pack'],
        id='command.benchmark.formats_zip', reuse=ReuseContract(shareable=False, completed=False))
    route = OperationDefinition('operation.benchmark.formats',
        inputs={'material': export.inputs['material'], 'policy': export.inputs['policy']},
        outputs={'archive': pack.outputs['material'], 'summary': export.outputs['summary']},
        body=GraphBody((
            Call('export', export.id, {'material': InputRef('material'), 'policy': InputRef('policy')},
                parameters={'placement': 'buffered'}),
            Call('pack', pack.id, {'members': (
                {'name': expected_names[0], 'material': InputRef('material')},
                {'name': expected_names[1], 'material': OutputRef('export', 'csv')},
                {'name': expected_names[2], 'material': OutputRef('export', 'evidence')})},
                parameters={'placement': 'buffered', 'compression': 'deflated'})),
            {'archive': OutputRef('pack', 'material'), 'summary': OutputRef('export', 'summary')}))
    snapshot = catalog_snapshot(actions=standard.actions.with_definitions(export, pack, route),
        domains=standard.domains, errors=standard.errors)

    def execute(workers):
        settings = Settings(max_workers=workers, capacities={**dict(Settings().capacities),
            'cpu': workers, 'parse': workers})
        with StrategyBox(snapshot=snapshot, settings=settings, build_identity=BUILD) as box:
            handles = [box.submit(route.id, inputs={'material': material, 'policy': policy}) for _ in range(4)]
            results = []
            archives, members = [], None
            try:
                for handle in handles:
                    result = handle.result(timeout=120)
                    results.append(result)
                    result.require()
                    archive = result.output('archive')
                    with ZipFile(BytesIO(archive.data)) as stored:
                        assert tuple(stored.namelist()) == expected_names
                        assert stored.read(expected_names[0]) == data
                        assert stored.read(expected_names[1]) == expected_csv
                        evidence = json.loads(stored.read(expected_names[2]))
                        assert tuple(evidence['deleted_record_ordinals']) == deleted
                        assert evidence['counts'] == {'physical_records': 1000, 'exported_records': 1000,
                            'deleted_records': len(deleted), 'fields': 2}
                        assert evidence['csv']['sha256'] == sha256(expected_csv).hexdigest()
                        assert evidence['preservation']['deleted_ordinals_basis'] == 'one_based_physical_record'
                        current_members = {name: {'sha256': sha256(stored.read(name)).hexdigest(),
                            'bytes': stored.getinfo(name).file_size} for name in stored.namelist()}
                    if members is not None:
                        assert members == current_members
                    members = current_members
                    archives.append(archive.identity.sha256)
                assert len(set(archives)) == 1
                calls, records, reused = Counter(), 0, False
                for fact in _facts(box.session.journal):
                    records += 1
                    if fact.kind == 'work.started':
                        calls[fact.data.get('action_id')] += 1
                    elif fact.kind in {'work.joined', 'work.reused'}:
                        reused = True
                assert calls[export.id] == calls[pack.id] == 4
                assert not reused
                return {'input_sha256': sha256(data).hexdigest(), 'input_bytes': len(data),
                    'physical_records': 1000, 'exported_records': 1000,
                    'deleted_record_ordinals': deleted, 'runs': len(results), 'worker_slots': workers,
                    'parse_slots': workers, 'cpu_slots': workers,
                    'physical_command_calls': dict(sorted(calls.items())),
                    'archive_sha256': archives[0], 'member_names': expected_names, 'members': members,
                    'journal_records': records}
            finally:
                for result in results:
                    result.close()

    cases = {}
    for name, workers in (('PERF06_dbf_csv_zip_serial', 1), ('PERF06_dbf_csv_zip_parallel', 4)):
        print(json.dumps({'case': name, 'phase': 'starting'}), flush=True)
        cases[name] = measured(lambda workers=workers: execute(workers), samples, summarize=lambda value: value)
        print(json.dumps({'case': name, 'status': cases[name]['status'],
            'median_seconds': cases[name].get('median_seconds')}), flush=True)
    after = source_state(repository, implementation_identity)
    return {'schema': 'stratbox.functional-core-format-performance/1',
        'recorded_at': datetime.now(timezone.utc).isoformat(), 'source_before': before, 'source_after': after,
        'source_unchanged': before == after,
        'environment': {'python': sys.version, 'executable': sys.executable, 'platform': platform.platform(),
            'machine': platform.machine(), 'process_peak_rss_kib': resource.getrusage(resource.RUSAGE_SELF).ru_maxrss},
        'parameters': {'samples': samples, 'runs_per_sample': 4, 'physical_reuse': False, 'offline': True,
            'placement': 'buffered', 'compression': 'deflated',
            'allocation_sample': 'One separate tracemalloc repetition after timing samples.'},
        'cases': cases,
        'limits': ['This fixed lexical fixture qualifies preservation and deterministic ZIP bytes, not all DBF dialects.',
            'Timing includes session admission, execution, acceptance, journal facts, result reads and cleanup.',
            'Process RSS is a cumulative native high-water mark, not a per-case allocation measurement.',
            'Four admitted worker slots do not imply CPU speedup for Python work on this interpreter.']}


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--repository', type=Path, default=Path(__file__).resolve().parents[1])
    parser.add_argument('--samples', type=int, default=5)
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args(argv)
    if args.samples < 1:
        parser.error('--samples must be positive')
    repository = args.repository.resolve()
    sys.path.insert(0, str(repository / 'src'))
    report = benchmark(repository, args.samples)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(report, sort_keys=True, indent=2) + '\n')
    failures = [name for name, result in report['cases'].items() if result['status'] != 'measured']
    print(json.dumps({'output': str(args.output), 'failed': failures, 'source_unchanged': report['source_unchanged']}))
    return int(bool(failures) or not report['source_unchanged'])


if __name__ == '__main__':
    raise SystemExit(main())
