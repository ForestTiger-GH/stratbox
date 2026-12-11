"""Measure short prepared commands on the normal Stratbox execution service."""

import argparse
from collections import Counter
from contextlib import ExitStack
from dataclasses import replace
from hashlib import sha256
from itertools import chain
import json
from math import ceil, isfinite
import os
from pathlib import Path
import platform
import resource
from statistics import median
import subprocess
import sys
from tempfile import TemporaryDirectory
from threading import Event, Lock
from time import monotonic, perf_counter_ns, process_time_ns, sleep

from qualification_inventory import git, source_digest


def increment(inputs, settings, context):
    return {'value': inputs['value'] + 1}


def gated_increment(inputs, settings, context):
    _ENTERED.set()
    if not _RELEASE.wait(15):
        raise TimeoutError('Follower did not join the physical invocation')
    return increment(inputs, settings, context)


_ENTERED, _RELEASE = Event(), Event()


def workload(kind, size, workers):
    from stratbox.actions.catalog import ActionCatalog
    from stratbox.actions.model import (Call, CommandDefinition, GraphBody, InputRef, MapCall,
        MethodRef, OperationDefinition, OutputRef, PortContract, ReuseContract)

    scalar = PortContract('benchmark.scalar', int)
    member = CommandDefinition('command.benchmark.increment', inputs={'value': scalar}, outputs={'value': scalar},
        method=MethodRef('benchmark_execution:increment'), resources={'cpu': 1},
        reuse=ReuseContract(shareable=False, completed=False))
    if kind == 'reuse':
        member = replace(member, method=MethodRef('benchmark_execution:gated_increment', work_dependencies=()),
                         reuse=ReuseContract.deterministic_work(completed=True))
        return (member.id, ActionCatalog({member.id: member}), {'value': 0}, {'value': 1}, 1)
    definitions = [member]
    if kind == 'map':
        items = PortContract('result_collection', tuple)
        nested = OperationDefinition('operation.benchmark.member', inputs={'value': scalar}, outputs={'value': scalar},
            body=GraphBody((Call('leaf', member.id, {'value': InputRef('value')}),), {'value': OutputRef('leaf')}))
        definitions.append(nested)
        steps = (MapCall('members', nested.id, tuple(range(size)), item_input='value', output_port='value',
                         window=workers),)
        outputs, aliases = {'items': OutputRef('members', 'items')}, {'items': items}
        expected = {'items': tuple(range(1, size + 1))}
    else:
        serial = kind == 'chain'
        names = tuple(f'item{index}' for index in range(size))
        arguments = chain((0,), map(OutputRef, names[:-1])) if serial else range(size)
        steps = tuple(Call(name, member.id, {'value': value}) for name, value in zip(names, arguments, strict=True))
        outputs = {'value': OutputRef(names[-1])} if serial else {name: OutputRef(name) for name in names}
        aliases = dict.fromkeys(outputs, scalar)
        expected = {'value': size} if serial else dict(zip(names, range(1, size + 1), strict=True))
    operation = OperationDefinition('operation.benchmark.run', inputs={}, outputs=aliases,
                                    body=GraphBody(steps, outputs))
    definitions.append(operation)
    return operation.id, ActionCatalog({item.id: item for item in definitions}), {}, expected, size


def counters(service):
    measured = Counter()
    inclusive_ns = Counter()
    guard = Lock()
    coordinator = service._coordinator

    def wrap(owner, name, key):
        method = getattr(owner, name)

        def measure(*args, **kwargs):
            started = perf_counter_ns()
            try:
                return method(*args, **kwargs)
            finally:
                elapsed = perf_counter_ns() - started
                with guard:
                    measured[key] += 1
                    inclusive_ns[key] += elapsed

        setattr(owner, name, measure)

    wrap(coordinator.graph, 'ready', 'readiness_checks')
    wrap(coordinator.graph, 'compact_unused_outputs', 'coordination_passes')
    wrap(coordinator, '_pending', 'pending_checks')
    wrap(coordinator, '_available_work_claims', 'claim_checks')
    wrap(coordinator, '_settle', 'settlement_passes')
    wrap(coordinator.scheduler, 'acquire', 'claim_acquisitions')
    wrap(coordinator, 'acceptance_commit', 'acceptance_commit_attempts')
    wrap(coordinator.facts, 'append', 'journal_appends')
    return measured, inclusive_ns


def sample(args, directory):
    from stratbox.actions.catalog import DomainCatalog
    from stratbox.core.execution.contracts import ExecutionSettings
    from stratbox.core.execution.results import RunHandle
    from stratbox.core.storage.evidence.store import StateEvidenceStore
    from stratbox.sdk import StrategyBox
    from stratbox.sdk.machine import progress_view

    action, catalog, inputs, expected, invocations = workload(args.case, args.commands, args.workers)
    settings = replace(ExecutionSettings(event_capacity=50000).with_parallelism(args.workers), active_runs=2)
    corpus = json.dumps({'case': args.case, 'inputs': inputs, 'output': expected}, sort_keys=True).encode()
    with ExitStack() as stack:
        started = perf_counter_ns()
        store = (StateEvidenceStore.memory(capacity=settings.event_capacity) if args.profile == 'memory'
                 else StateEvidenceStore.open(directory, capacity=settings.event_capacity))
        stack.callback(store.close)
        box = stack.enter_context(StrategyBox(catalog=catalog, domains=DomainCatalog({}),
            store=store, settings=settings, provider_discovery=False))
        startup_ns = perf_counter_ns() - started
        measurements, inclusive_ns = (Counter(), Counter()) if args.no_counters else counters(box.session)
        started = perf_counter_ns()
        plan = box.prepare(action, inputs=inputs)
        preparation_ns = perf_counter_ns() - started
        _ENTERED.clear()
        _RELEASE.clear()
        started, cpu_started = perf_counter_ns(), process_time_ns()
        handles = [box.submit(plan)]
        if args.case == 'concurrent':
            handles.append(box.submit(plan))
        elif args.case == 'reuse':
            try:
                if not _ENTERED.wait(15):
                    raise TimeoutError('The producer did not enter the backend')
                follower = box.submit(plan)
                handles.append(follower)
                deadline = monotonic() + 15
                while not follower.work_accounting(group_by=None).total.counts.joined_consumers:
                    if monotonic() >= deadline or follower.done():
                        raise RuntimeError('The follower did not join the active producer')
                    sleep(0.001)
            finally:
                _RELEASE.set()
        polling_ns = []
        if args.poll_interval is not None:
            deadline = monotonic() + 120
            active = [handle for handle in handles if not handle.done()]
            while active:
                for handle in active:
                    query_started = perf_counter_ns()
                    progress_view(handle, parent_id='root', limit=10)
                    polling_ns.append(perf_counter_ns() - query_started)
                remaining = deadline - monotonic()
                if remaining <= 0:
                    raise TimeoutError('Execution did not settle during progress measurement')
                RunHandle.wait_any(active, timeout=min(remaining, args.poll_interval))
                active = [handle for handle in active if not handle.done()]
        results = [stack.enter_context(handle.result(120)) for handle in handles]
        if args.case == 'reuse':
            results.append(stack.enter_context(box.submit(plan).result(120)))
        wall_ns, cpu_ns = perf_counter_ns() - started, process_time_ns() - cpu_started
        for result in results:
            if result.outcome != 'succeeded' or dict(result.outputs) != expected:
                raise RuntimeError((result.outcome, result.diagnostic_codes))
        accounting = [result.work_accounting.as_dict() for result in results]
        session = box.session.physical_work_accounting().as_dict()
        physical_count = invocations * (2 if args.case == 'concurrent' else 1)
        if session['invocations_started'] != physical_count:
            raise RuntimeError('Unexpected physical work count')
        if args.case == 'reuse' and (
                results[1].work_accounting.total.counts.joined_with_invocation != 1
                or results[2].work_accounting.total.counts.cache_hits != 1):
            raise RuntimeError('Expected one active join and one completed hit')
        return {'startup_ns': startup_ns, 'preparation_ns': preparation_ns, 'wall_ns': wall_ns,
            'cpu_ns': cpu_ns, 'peak_rss_bytes': resource.getrusage(resource.RUSAGE_SELF).ru_maxrss *
                (1 if sys.platform == 'darwin' else 1024),
            'peak_rss_scope': 'process_lifetime',
            'fixture_sha256': sha256(corpus).hexdigest(), 'counts': dict(measurements),
            'inclusive_ns': dict(inclusive_ns), 'progress_queries_ns': polling_ns,
            'storage_bytes': sum(path.stat().st_size for path in directory.rglob('*') if path.is_file()),
            'logical': accounting, 'physical': session, 'scheduler': box.session.statistics()['parallelism']}


def catalog_sample():
    from stratbox.actions.catalog import catalog_snapshot
    from stratbox.sdk import StrategyBox
    from stratbox.shared.data.materials.carriers import Material

    began = perf_counter_ns()
    snapshot = catalog_snapshot()
    cold = perf_counter_ns() - began
    began = perf_counter_ns()
    warm = catalog_snapshot()
    lookup = perf_counter_ns() - began
    if warm is not snapshot:
        raise RuntimeError('The standard catalog was not reused')
    began = perf_counter_ns()
    with StrategyBox(provider_discovery=False) as box:
        startup = perf_counter_ns() - began
        inputs = {'material': Material(b'catalog benchmark')}
        plans = []
        for _ in range(10):
            began = perf_counter_ns()
            box.prepare('command.material.identify', inputs=inputs)
            plans.append(perf_counter_ns() - began)
    return {'catalog_identity': snapshot.identity, 'cold_catalog_ns': cold,
            'warm_catalog_lookup_ns': lookup, 'warm_startup_ns': startup,
            'first_preparation_ns': plans[0], 'warm_preparation_ns': plans[1:]}


def catalog_cold_startup():
    from stratbox.sdk import StrategyBox

    began = perf_counter_ns()
    with StrategyBox(provider_discovery=False):
        return {'cold_startup_ns': perf_counter_ns() - began}


def main():
    if len(sys.argv) == 4 and sys.argv[1] == '--catalog-worker':
        sys.path.insert(0, str(Path(sys.argv[2]) / 'src'))
        print(json.dumps({'snapshot': catalog_sample, 'startup': catalog_cold_startup}[sys.argv[3]]()))
        return
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--case', choices=('fanout', 'chain', 'map', 'concurrent', 'reuse', 'catalog'), required=True)
    parser.add_argument('--commands', type=int, choices=(20, 100, 300, 1000), default=20)
    parser.add_argument('--workers', type=int, choices=(1, 4, 10, 16, 20, 50, 100), default=4)
    parser.add_argument('--profile', choices=('memory', 'disk'), default='memory')
    parser.add_argument('--samples', type=int, default=5)
    parser.add_argument('--no-counters', action='store_true', help='Measure latency without internal method wrappers.')
    parser.add_argument('--poll-interval', type=float,
        help='Measure a progress summary with one branch page at this interval in seconds.')
    parser.add_argument('--repository', type=Path, default=Path(__file__).resolve().parents[1])
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    if not 1 <= args.samples <= 25 or args.output.exists():
        parser.error('Choose 1–25 samples and a fresh output path')
    if args.poll_interval is not None and (not isfinite(args.poll_interval)
            or not 0.05 <= args.poll_interval <= 60 or args.case == 'catalog'):
        parser.error('Progress polling requires an execution case and an interval between 0.05 and 60 seconds')
    repository = args.repository.resolve(strict=True)
    sys.path.insert(0, str(repository / 'src'))
    from stratbox import __version__

    sys.modules.setdefault('benchmark_execution', sys.modules[__name__])
    before = source_digest(repository)
    if args.case == 'catalog':
        command = [sys.executable, str(Path(__file__).resolve()), '--catalog-worker', str(repository)]
        runs = []
        for _ in range(args.samples + 1):
            run = {}
            for kind in ('snapshot', 'startup'):
                run.update(json.loads(subprocess.check_output([*command, kind], text=True, timeout=120)))
            runs.append(run)
        warmup, *samples = runs
    else:
        with TemporaryDirectory(prefix='stratbox-execution-benchmark-') as temporary:
            root = Path(temporary)
            warmup = sample(args, root / 'warmup')
            samples = [sample(args, root / str(index)) for index in range(args.samples)]
    if source_digest(repository) != before:
        raise RuntimeError('Source contents changed during measurement')
    report = {'schema': 'stratbox.execution-benchmark/1', 'git_revision': git(repository, 'rev-parse', 'HEAD'),
        'source_sha256': before, 'harness_sha256': sha256(Path(__file__).read_bytes()).hexdigest(),
        'python': sys.version, 'platform': platform.platform(), 'stratbox': __version__, 'cpu_count': os.cpu_count(),
        'number_threads': {key: os.getenv(key) for key in ('OPENBLAS_NUM_THREADS', 'OMP_NUM_THREADS')},
        'case': args.case, 'warmup': warmup, 'samples': samples,
        'instrumented': args.case != 'catalog' and not args.no_counters}
    if args.case == 'catalog':
        report['cold_catalog_ns'] = {name: operation(row['cold_catalog_ns'] for row in samples)
                                     for name, operation in (('min', min), ('median', median), ('max', max))}
    else:
        report.update(commands=1 if args.case == 'reuse' else args.commands,
                      workers=args.workers, profile=args.profile)
        report['wall_ns'] = {name: operation(row['wall_ns'] for row in samples)
                              for name, operation in (('min', min), ('median', median), ('max', max))}
        latencies = sorted(latency for row in samples for latency in row['progress_queries_ns'])
        if args.poll_interval is not None:
            report['polling'] = {'interval_seconds': args.poll_interval, 'branch_page_limit': 10,
                'sample_count': len(latencies), 'p95_ns': latencies[ceil(len(latencies) * .95) - 1] if latencies else None}
    with args.output.open('x') as output:
        json.dump(report, output, indent=2, sort_keys=True)
        output.write('\n')


if __name__ == '__main__':
    main()
