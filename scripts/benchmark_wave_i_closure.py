"""Reproduce Wave I identity, preparation, discovery and bounded-state costs.

Run this same script against separate source checkouts with one interpreter:
    python scripts/benchmark_wave_i_closure.py --repository /path/to/checkout \
        --samples 5 --output /path/to/evidence.json

No handler, provider, network request or execution session is started. Timings
exclude tracemalloc; allocation peaks come from a separate repetition after
collection. Source identities are measured outside timed work, before and after
all cases. Unsupported historical API capabilities are reported explicitly.
The four scientific identity fixtures match the 0.28 qualification inputs.
"""
from __future__ import annotations

import argparse
from dataclasses import replace
from datetime import datetime, timezone
from decimal import Decimal
import gc
import inspect
import json
from pathlib import Path
import platform
import statistics
import subprocess
import sys
from time import get_clock_info, perf_counter
import tracemalloc


FIXTURE_BUILD = 'baseline-build'
MAP_SIZES = (1, 1000, 10000)


class UnsupportedBenchmark(Exception):
    """The target revision has no equivalent API for this individual case."""


def git(repository, *arguments):
    result = subprocess.run(('git', *arguments), cwd=repository,
        capture_output=True, text=True, check=False, timeout=10)
    return result.stdout.strip() if result.returncode == 0 else None


def source_state(repository, identity):
    status = git(repository, 'status', '--porcelain', '--untracked-files=all', '--', 'src/stratbox')
    return {'commit': git(repository, 'rev-parse', 'HEAD'),
        'source_tree': git(repository, 'rev-parse', 'HEAD:src/stratbox'),
        'source_dirty': None if status is None else bool(status),
        'build_identity': identity()}


def measured(operation, samples, *, summarize=lambda value: None, iterations=1, warmup=True):
    """Keep timing and allocation experiments separate and retain every sample."""
    try:
        if warmup:
            operation()
        times = []
        for _ in range(samples):
            started = perf_counter()
            value = operation()
            times.append(perf_counter() - started)
        details = summarize(value)
        value = None
        gc.collect()
        tracemalloc.start()
        try:
            allocation_value = operation()
            current, peak = tracemalloc.get_traced_memory()
            allocation_value = None
        finally:
            tracemalloc.stop()
        return {'status': 'measured', 'sample_count': samples,
            'iterations_per_sample': iterations, 'samples_seconds': times,
            'median_seconds': statistics.median(times), 'minimum_seconds': min(times),
            'maximum_seconds': max(times), 'mean_seconds': statistics.fmean(times),
            'median_seconds_per_iteration': statistics.median(times) / iterations,
            'tracemalloc_peak_bytes': peak, 'tracemalloc_retained_bytes_at_return': current,
            'observation': details}
    except UnsupportedBenchmark as error:
        return {'status': 'unsupported', 'reason': str(error)}
    except Exception as error:
        return {'status': 'failed', 'exception_type': type(error).__name__,
            'code': getattr(error, 'code', None), 'detail': str(error)[:512]}


def json_bytes(value):
    return len(json.dumps(value, sort_keys=True, ensure_ascii=True, allow_nan=False).encode())


def benchmark(repository, samples):
    import stratbox
    from stratbox.actions.catalog import ActionCatalog, DomainCatalog, catalog_snapshot
    from stratbox.actions.catalog.assembly import CatalogSnapshot
    from stratbox.actions.model import (
        Call, CommandDefinition, GraphBody, InputRef, MapCall, MethodRef,
        OperationDefinition, OutputRef, PortContract,
    )
    from stratbox.actions.model.immutable import fingerprint as metadata_fingerprint
    from stratbox.actions.plan.seal import verify_plan
    from stratbox.actions.preparation import prepare
    from stratbox.sdk import StrategyBox
    from stratbox.shared.build import implementation_identity
    from stratbox.shared.data.codecs.identity import fingerprint
    from stratbox.shared.data.datasets.models import SourceDataset
    from stratbox.shared.data.materials.carriers import Material
    from stratbox.shared.data.processing import processing_input_identity
    from stratbox.shared.errors import Diagnostic, DiagnosticBuffer

    package_file = Path(stratbox.__file__).resolve()
    if not package_file.is_relative_to(repository / 'src'):
        raise RuntimeError('The imported package is outside the selected source checkout')
    before = source_state(repository, implementation_identity)
    cases = {}
    dataset = SourceDataset('fixture.series', tuple({'subject': str(i % 50), 'period': '2026-10',
        'value': Decimal(i) / 100, 'ratio': i / 7, 'unit': 'RUB'} for i in range(3000)))
    cases['dataset_identity_3000'] = measured(lambda: dataset.identity, samples,
        summarize=lambda value: {'identity': str(value), 'rows': 3000})
    cases['processing_identity_3000'] = measured(lambda: processing_input_identity(dataset), samples,
        summarize=lambda value: {'identity': str(value), 'rows': 3000})
    # Construction of Material and its 4 MiB byte value is intentionally inside
    # the measured call, matching the original identity qualification fixture.
    cases['material_identity_4mib'] = measured(lambda: fingerprint(Material(b'x' * (4 * 1024 * 1024))),
        samples, summarize=lambda value: {'identity': str(value), 'bytes': 4 * 1024 * 1024})
    try:
        import numpy as np
        import pandas as pd
        frame = pd.DataFrame({'value': np.arange(3000, dtype='f8') / 7,
            'count': np.arange(3000, dtype='i4'),
            'region': pd.Series([str(i % 50) for i in range(3000)], dtype=object)})
        cases['dataframe_identity_3000'] = measured(lambda: fingerprint(frame), samples,
            summarize=lambda value: {'identity': str(value), 'rows': 3000})
    except ImportError as error:
        cases['dataframe_identity_3000'] = {'status': 'unsupported', 'reason': str(error)}

    number = PortContract('integer', int)
    leaf = CommandDefinition('command.baseline.echo', inputs={'value': number}, outputs={'value': number},
        method=MethodRef('operator:neg'))
    chain = OperationDefinition('operation.baseline.chain', inputs={'value': number}, outputs={'value': number},
        body=GraphBody((Call('one', leaf.id, {'value': InputRef('value')}),
            Call('two', leaf.id, {'value': OutputRef('one', 'value')})), {'value': OutputRef('two', 'value')}))
    maps = {count: OperationDefinition('operation.baseline.map' + str(count),
        outputs={'items': PortContract('items', tuple)}, body=GraphBody((MapCall('map', leaf.id,
            tuple(range(count)), item_input='value', output_port='value', window=4, max_items=count),),
            {'items': OutputRef('map', 'items')})) for count in MAP_SIZES}
    actions = ActionCatalog({item.id: item for item in (leaf, chain, *maps.values())})
    domains = DomainCatalog({})
    started = perf_counter()
    selected = catalog_snapshot(actions=actions, domains=domains)
    fixture_cold_seconds = perf_counter() - started
    cases['fixture_catalog_assembly'] = measured(lambda: catalog_snapshot(actions=actions, domains=domains),
        samples, summarize=lambda value: {'actions': len(value.actions.definitions),
            'catalog_identity': value.identity,
            'simple_command_system_refs': len(value.contract_for(leaf.id).diagnostic_contract.system_errors)})
    started = perf_counter()
    standard = catalog_snapshot()
    standard_cold_seconds = perf_counter() - started
    cases['standard_catalog_assembly'] = measured(lambda: CatalogSnapshot(standard.actions,
        standard.domains, standard.errors), samples, summarize=lambda value: {
            'actions': len(value.actions.definitions), 'errors': len(value.errors),
            'domains': len(value.domains.domains), 'catalog_identity': value.identity})

    plans = {}
    def plan_summary(plan):
        return {'identity': plan.fingerprint, 'root_tasks': len(plan.tasks), 'root_scopes': len(plan.scopes),
            'template_tasks': sum(len(task.template.tasks) for task in plan.tasks if hasattr(task, 'template')),
            'template_scopes': sum(len(task.template.scopes) for task in plan.tasks if hasattr(task, 'template')),
            'scope_contract_available': hasattr(plan.scopes[-1], 'diagnostic_contract'),
            'scope_system_refs': len(plan.scopes[-1].diagnostic_contract.system_errors)
                if hasattr(plan.scopes[-1], 'diagnostic_contract') else None}
    with StrategyBox(snapshot=selected, build_identity=FIXTURE_BUILD) as box:
        fixtures = [('direct', leaf.id, {'value': 7}), ('chain', chain.id, {'value': 7})]
        fixtures.extend(('map' + str(count), item.id, {}) for count, item in maps.items())
        for name, identifier, inputs in fixtures:
            def prepare_fixture(identifier=identifier, inputs=inputs):
                return prepare(identifier, inputs=inputs, snapshot=selected, build_identity=FIXTURE_BUILD)
            cases['prepare_' + name] = measured(prepare_fixture, samples, summarize=plan_summary)
            plans[name] = box.prepare(identifier, inputs=inputs)
            plan = plans[name]
            cases['verify_' + name] = measured(lambda plan=plan: verify_plan(plan,
                expected_build=FIXTURE_BUILD, expected_catalog=selected.identity), samples)
        cases['scope_fingerprint_chain'] = measured(lambda: metadata_fingerprint(plans['chain'].scopes[-1]),
            samples, summarize=lambda value: {'identity': value,
                'resolved_contract_available': hasattr(plans['chain'].scopes[-1], 'diagnostic_contract')})
        def scope_contract_identity():
            contract = getattr(plans['chain'].scopes[-1], 'diagnostic_contract', None)
            if contract is None:
                raise UnsupportedBenchmark('PreparedScope has no resolved diagnostic_contract on this revision')
            return contract.fingerprint
        cases['scope_diagnostic_identity_chain'] = measured(scope_contract_identity, samples)
        cases['plan_page_map10000'] = measured(lambda: box.describe_plan(plans['map10000'], offset=0, limit=10),
            samples, summarize=lambda value: {'json_bytes': json_bytes(value), 'requested_limit': 10})
        cases['preflight_map10000'] = measured(lambda: box.preflight(plans['map10000'], resolve_methods=False),
            samples, summarize=lambda value: {'checks': len(value.checks), 'diagnostics': len(value.diagnostics),
                'status': value.status, 'admissible': value.admissible, 'truncated': getattr(value, 'truncated', None)})
        if box._session is not None:
            raise RuntimeError('Preparation or discovery started an execution session')

    with StrategyBox(snapshot=standard, build_identity=FIXTURE_BUILD) as box:
        cases['action_description_page'] = measured(lambda: box.describe('operation.source.check', offset=0, limit=10),
            samples, summarize=lambda value: {'json_bytes': json_bytes(value), 'requested_limit': 10})
        def lookup_batch():
            for _ in range(1000):
                definition = standard.errors.resolve('http.forbidden')
            return definition
        cases['error_lookup_1000'] = measured(lookup_batch, samples, iterations=1000,
            summarize=lambda value: {'code': value.code})

    # A flat retained graph distinguishes bounded projection from a map whose
    # immutable template has only one command, regardless of item count.
    dense_count = 1000
    dense = OperationDefinition('operation.baseline.dense', outputs={'value': number},
        body=GraphBody(tuple(Call('item' + str(i), leaf.id, {'value': i}) for i in range(dense_count)),
            {'value': OutputRef('item' + str(dense_count - 1))},
            required_completions=tuple('item' + str(i) for i in range(dense_count))))
    dense_snapshot = catalog_snapshot(actions=actions.with_definitions(dense), domains=domains)
    with StrategyBox(snapshot=dense_snapshot, build_identity=FIXTURE_BUILD) as box:
        dense_plan = box.prepare(dense.id)
        cases['plan_page_dense1000'] = measured(lambda: box.describe_plan(dense_plan, offset=0, limit=10),
            samples, summarize=lambda value: {'json_bytes': json_bytes(value), 'requested_limit': 10,
                'total_tasks': len(dense_plan.tasks), 'total_scopes': len(dense_plan.scopes)})
        cases['preflight_dense1000'] = measured(lambda: box.preflight(dense_plan, resolve_methods=False),
            samples, summarize=lambda value: {'checks': len(value.checks), 'diagnostics': len(value.diagnostics),
                'status': value.status, 'admissible': value.admissible, 'truncated': getattr(value, 'truncated', None)})
        def bounded_preflight():
            if 'max_commands' not in inspect.signature(box.preflight).parameters:
                raise UnsupportedBenchmark('Preflight has no explicit command/check/byte budgets on this revision')
            return box.preflight(dense_plan, resolve_methods=False, max_commands=25,
                max_checks=100, max_diagnostics=16, max_bytes=32768)
        cases['bounded_preflight_dense1000'] = measured(bounded_preflight, samples,
            summarize=lambda value: {'checks': len(value.checks), 'diagnostics': len(value.diagnostics),
                'status': value.status, 'admissible': value.admissible, 'truncated': getattr(value, 'truncated', None),
                'max_commands': 25, 'max_bytes': 32768})
        if box._session is not None:
            raise RuntimeError('Preflight started an execution session')

    def diagnostics(count):
        buffer = DiagnosticBuffer(capacity=128, max_bytes=128 * 1024,
            emergency_capacity=16, max_emergency_bytes=16 * 1024)
        for index in range(count):
            buffer.append(Diagnostic('internal.error', diagnostic_id='fixture-' + str(index)))
        return {'submitted': count, 'retained': len(buffer), 'omitted': buffer.omitted_count,
            'retained_bytes': buffer.byte_size, 'identity_index_entries': len(buffer._ids),
            'recent_omission_index_entries': len(buffer._recent_omissions)
                if hasattr(buffer, '_recent_omissions') else None,
            'capacity': 128, 'max_bytes': 128 * 1024}
    for count in (1000, 10000):
        cases['bounded_diagnostics_' + str(count)] = measured(lambda count=count: diagnostics(count),
            samples, summarize=lambda value: value)

    def temporary_overlays():
        with StrategyBox(snapshot=selected, build_identity=FIXTURE_BUILD) as box:
            retained_plans = []
            observed_peak = len(box._snapshots)
            for index in range(40):
                definition = replace(leaf, id='command.baseline.temporary' + str(index))
                plan = box.prepare(definition, inputs={'value': index})
                if index < 3:
                    retained_plans.append(plan)
                observed_peak = max(observed_peak, len(box._snapshots))
            plan = None
            gc.collect()
            while_three_plans_live = len(box._snapshots)
            for plan in retained_plans:
                box.describe_plan(plan, limit=1)
            plan = None
            retained_plans.clear()
            gc.collect()
            after_release = len(box._snapshots)
            result = {'temporary_definitions': 40, 'externally_retained_plans': 3,
                'observed_peak_snapshot_entries': observed_peak,
                'snapshots_with_three_live_plans': while_three_plans_live,
                'snapshots_after_release': after_release,
                'weak_registry': type(box._snapshots).__name__ == 'WeakValueDictionary'}
            if box._session is not None:
                raise RuntimeError('Overlay preparation started an execution session')
            return result
    cases['temporary_overlay_lifecycle_40'] = measured(temporary_overlays, samples,
        summarize=lambda value: value)
    after = source_state(repository, implementation_identity)
    unchanged = before['build_identity'] == after['build_identity']
    failed = [name for name, value in cases.items() if value['status'] == 'failed']
    unsupported = [name for name, value in cases.items() if value['status'] == 'unsupported']
    return {'schema': 'stratbox.wave-i-closure-benchmark/1',
        'measured_at': datetime.now(timezone.utc).isoformat(), 'repository': str(repository),
        'package_version': stratbox.__version__, 'sample_count': samples,
        'source_before': before, 'source_after': after, 'source_unchanged': unchanged,
        'valid': unchanged and not failed, 'failed_cases': failed, 'unsupported_cases': unsupported,
        'environment': {'python': platform.python_version(), 'platform': platform.platform(),
            'python_runtime': sys.version, 'executable': sys.executable, 'machine': platform.machine(),
            'implementation': platform.python_implementation(),
            'clock_resolution_seconds': get_clock_info('perf_counter').resolution},
        'methodology': {'handlers_executed': False, 'execution_sessions_started': False,
            'source_hashing_in_timed_work': False, 'tracemalloc_in_timed_work': False,
            'warmup_repetitions': 1, 'allocation_repetitions': 1,
            'timing_repetitions': samples, 'fixed_fixture_build': FIXTURE_BUILD,
            'identity_fixture_rows': 3000, 'material_fixture_bytes': 4 * 1024 * 1024,
            'note': 'Same script, interpreter and fixtures should be used for both checkouts. '
                'Changed contracts and bounded surfaces have different output sizes; use the observations alongside timings. '
                'These samples are measurements, not latency guarantees or a statistically isolated experiment.'},
        'cold_setup_seconds': {'fixture_catalog': fixture_cold_seconds, 'standard_catalog': standard_cold_seconds},
        'cases': cases}


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument('--repository', type=Path, default=Path(__file__).resolve().parents[1])
    parser.add_argument('--samples', type=int, default=5)
    parser.add_argument('--output', type=Path, required=True)
    arguments = parser.parse_args(argv)
    if not 1 <= arguments.samples <= 100:
        parser.error('--samples must be between 1 and 100')
    repository = arguments.repository.resolve()
    if not (repository / 'src/stratbox').is_dir():
        parser.error('--repository must contain src/stratbox')
    sys.path.insert(0, str(repository / 'src'))
    report = benchmark(repository, arguments.samples)
    arguments.output.parent.mkdir(parents=True, exist_ok=True)
    arguments.output.write_text(json.dumps(report, indent=2, sort_keys=True, allow_nan=False) + '\n', encoding='utf-8')
    print(json.dumps({'output': str(arguments.output.resolve()), 'valid': report['valid'],
        'cases': len(report['cases']), 'failed': report['failed_cases'],
        'unsupported': report['unsupported_cases'], 'source_unchanged': report['source_unchanged']}, sort_keys=True))
    return 0 if report['valid'] else 2


if __name__ == '__main__':
    raise SystemExit(main())
