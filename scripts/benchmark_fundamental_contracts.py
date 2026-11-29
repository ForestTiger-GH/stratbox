"""Measure preparation and sealed-plan verification without executing handlers.

Run from a checkout with its ordinary dependencies installed:
    python scripts/benchmark_fundamental_contracts.py --samples 5 --output report.json

Three fixed fixtures cover a direct command, a two-command chain and a Map
with 1,000 selected items. Preparation is measured with a freshly assembled
snapshot, an explicitly reused snapshot and the SDK's retained snapshot.
The first snapshot and subsequent snapshot assembly are measured separately.

The fixed plan build token keeps source-tree hashing outside the timed work.
Actual build identities and Git revisions are recorded before and after the
measurements. A changing source tree makes the report invalid and exits with
status 2. Results are local samples, not a service-level performance guarantee.
"""
from __future__ import annotations

import argparse
from datetime import datetime, timezone
import json
from pathlib import Path
import platform
import statistics
import subprocess
import sys
from time import get_clock_info, perf_counter


FIXTURE_BUILD = 'baseline-build'
MAP_ITEMS = 1000


def _git_value(repository, *arguments):
    try:
        result = subprocess.run(('git', *arguments), cwd=repository,
            capture_output=True, text=True, check=False, timeout=5)
    except (OSError, subprocess.TimeoutExpired):
        return None
    return result.stdout.strip() if result.returncode == 0 else None


def _source_state(repository, identity):
    status = _git_value(repository, 'status', '--porcelain', '--untracked-files=all', '--', 'src/stratbox')
    return {
        'build_identity': identity(),
        'git_commit': _git_value(repository, 'rev-parse', 'HEAD'),
        'git_source_dirty': None if status is None else bool(status),
    }


def _measure(operation, samples):
    observed = []
    value = None
    for _ in range(samples):
        started = perf_counter()
        value = operation()
        observed.append(perf_counter() - started)
    return value, {
        'samples_seconds': observed,
        'minimum_seconds': min(observed),
        'maximum_seconds': max(observed),
        'mean_seconds': statistics.fmean(observed),
        'median_seconds': statistics.median(observed),
    }


def benchmark(*, samples, repository):
    """Return current implementation evidence; no historical package is needed."""
    from stratbox import __version__
    from stratbox.actions.catalog import ActionCatalog, DomainCatalog, catalog_snapshot
    from stratbox.actions.model import (
        Call, CommandDefinition, GraphBody, InputRef, MapCall, MethodRef,
        OperationDefinition, OutputRef, PortContract,
    )
    from stratbox.actions.plan.seal import verify_plan
    from stratbox.actions.preparation import prepare
    from stratbox.sdk import StrategyBox
    from stratbox.shared.build import implementation_identity

    source_before = _source_state(repository, implementation_identity)
    leaf = CommandDefinition('command.baseline.echo',
        inputs={'value': PortContract('integer', int)},
        outputs={'value': PortContract('integer', int)}, method=MethodRef('operator:neg'))
    chain = OperationDefinition('operation.baseline.chain',
        inputs={'value': PortContract('integer', int)}, outputs={'value': PortContract('integer', int)},
        body=GraphBody((Call('one', leaf.id, {'value': InputRef('value')}),
            Call('two', leaf.id, {'value': OutputRef('one', 'value')})),
            {'value': OutputRef('two', 'value')}))
    mapped = OperationDefinition('operation.baseline.map',
        outputs={'items': PortContract('items', tuple)},
        body=GraphBody((MapCall('map', leaf.id, tuple(range(MAP_ITEMS)),
            item_input='value', output_port='value', window=4, max_items=MAP_ITEMS),),
            {'items': OutputRef('map', 'items')}))
    actions = ActionCatalog({item.id: item for item in (leaf, chain, mapped)})
    domains = DomainCatalog({})

    started = perf_counter()
    snapshot = catalog_snapshot(actions=actions, domains=domains)
    cold_seconds = perf_counter() - started
    _, fresh_assembly = _measure(lambda: catalog_snapshot(actions=actions, domains=domains), samples)

    results = []
    with StrategyBox(snapshot=snapshot, build_identity=FIXTURE_BUILD) as box:
        for fixture, identifier, inputs in (
                ('direct', leaf.id, {'value': 7}),
                ('chain', chain.id, {'value': 7}),
                ('map1000', mapped.id, {})):
            operations = {
                'fresh_snapshot': lambda: prepare(identifier, inputs=inputs, catalog=actions,
                    domains=domains, build_identity=FIXTURE_BUILD),
                'reused_snapshot': lambda: prepare(identifier, inputs=inputs, snapshot=snapshot,
                    build_identity=FIXTURE_BUILD),
                'sdk_reused_snapshot': lambda: box.prepare(identifier, inputs=inputs),
            }
            timings, identities = {}, []
            for name, operation in operations.items():
                plan, timings[name] = _measure(operation, samples)
                identities.append(plan.fingerprint)
            if len(set(identities)) != 1:
                raise RuntimeError('Preparation paths produced different plan identities')
            _, verification = _measure(lambda: verify_plan(plan,
                expected_build=FIXTURE_BUILD, expected_catalog=snapshot.identity), samples)
            results.append({
                'fixture': fixture, 'action_id': identifier,
                'selected_items': MAP_ITEMS if fixture == 'map1000' else None,
                'plan_identity': plan.fingerprint, 'root_task_count': len(plan.tasks),
                'equivalent_preparation_plans': True,
                'preparation': timings, 'verify_plan': verification,
            })
        # Preparation and verification must not start an execution coordinator.
        if box._session is not None:
            raise RuntimeError('The preparation benchmark started an execution session')

    source_after = _source_state(repository, implementation_identity)
    source_unchanged = source_before['build_identity'] == source_after['build_identity']
    return {
        'schema': 'stratbox.fundamental-contracts-benchmark/1',
        'measured_at': datetime.now(timezone.utc).isoformat(),
        'package_version': __version__, 'sample_count': samples,
        'environment': {
            'python_version': platform.python_version(),
            'python_implementation': platform.python_implementation(),
            'platform': platform.platform(),
            'clock_resolution_seconds': get_clock_info('perf_counter').resolution,
        },
        'source_before': source_before, 'source_after': source_after,
        'source_unchanged': source_unchanged, 'valid': source_unchanged,
        'fixed_fixture_build': FIXTURE_BUILD,
        'catalog_identity': snapshot.identity,
        'snapshot': {
            'cold_assembly_seconds': cold_seconds,
            'fresh_assembly_after_imports': fresh_assembly,
            'action_count': len(actions.definitions), 'domain_count': len(domains.domains),
        },
        'methodology': {
            'handlers_executed': False, 'execution_session_started': False,
            'source_hashing_in_timed_work': False,
            'cold_assembly_includes': 'First catalog assembly, including error catalog imports and initialization.',
            'fresh_preparation_includes': 'Catalog assembly, request normalization, graph validation and sealing.',
            'reused_preparation_includes': 'Request normalization, graph validation and sealing using one immutable snapshot.',
            'verify_plan_includes': 'Structural validation and verification of the submitted and normalized plan seals.',
            'comparison': 'This report measures the current checkout only; compare archived baseline samples separately.',
        },
        'results': results,
    }


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument('--output', type=Path,
        help='Optional JSON output path; the complete report is also printed.')
    parser.add_argument('--samples', type=int, default=5,
        help='Measured repetitions for each warm operation (1–1000; default 5).')
    arguments = parser.parse_args(argv)
    if not 1 <= arguments.samples <= 1000:
        parser.error('--samples must be between 1 and 1000')

    repository = Path(__file__).resolve().parents[1]
    sys.path.insert(0, str(repository / 'src'))
    report = benchmark(samples=arguments.samples, repository=repository)
    serialized = json.dumps(report, indent=2, sort_keys=True, allow_nan=False) + '\n'
    if arguments.output is not None:
        arguments.output.parent.mkdir(parents=True, exist_ok=True)
        arguments.output.write_text(serialized, encoding='utf-8')
    print(serialized, end='')
    if not report['valid']:
        print('Source files changed during measurement; repeat after source freeze.', file=sys.stderr)
        return 2
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
