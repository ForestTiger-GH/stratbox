"""Reproduce one allocation-only GC observation using unchanged carrier fixtures.

Run with the qualification interpreter, --repository pointing to either source
checkout, --driver pointing to scripts/benchmark_wave_ii.py, and --output JSON.
This diagnostic does not replace any timing or separate peak-allocation sample.
"""
from __future__ import annotations

import argparse
from datetime import datetime, timezone
import gc
from hashlib import sha256
import importlib.util
import json
from pathlib import Path
import sys
import tracemalloc


def observe(operation, samples, *, summarize=lambda value: value, **options):
    operation()  # Load the same fixture once before tracing allocations.
    gc.collect()
    tracemalloc.start()
    try:
        value = operation()
        before, peak = tracemalloc.get_traced_memory()
        collected = gc.collect()
        after, _ = tracemalloc.get_traced_memory()
        observation = summarize(value)
        state = observation['values_after_reader_result_close']
        released = all(state[name] == 0 for name in (
            'owners', 'live_values', 'resident_bytes', 'working_bytes'))
        return {'status': 'observed', 'allocation_repetitions': 1,
            'warmup_repetitions': 1, 'timing_measured': False,
            'before_explicit_gc_bytes': before, 'after_explicit_gc_bytes': after,
            'reclaimed_traced_bytes': before - after,
            'peak_traced_bytes': peak, 'gc_collected_objects': collected,
            'owned_values_released': released, 'observation': observation}
    finally:
        tracemalloc.stop()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--repository', required=True, type=Path)
    parser.add_argument('--driver', required=True, type=Path)
    parser.add_argument('--output', required=True, type=Path)
    args = parser.parse_args()
    repository, driver_path = args.repository.resolve(), args.driver.resolve()
    sys.path.insert(0, str(driver_path.parent))
    sys.path.insert(0, str(repository / 'src'))
    spec = importlib.util.spec_from_file_location('wave_ii_allocation_driver', driver_path)
    driver = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = driver
    spec.loader.exec_module(driver)
    sys.modules['wave_ii_benchmark_fixture'] = driver
    driver.measured = observe  # Process-local instrumentation; no file mutation.
    captured = driver.benchmark(repository, 1,
        {'PERF03_material_ram', 'PERF03_material_staged'})
    result = {'schema': 'stratbox.functional-core-retained-allocation-probe/1',
        'recorded_at': datetime.now(timezone.utc).isoformat(),
        'source_before': captured['source_before'],
        'source_after': captured['source_after'],
        'source_unchanged': captured['source_unchanged'],
        'environment': captured['environment'],
        'driver_sha256': sha256(driver_path.read_bytes()).hexdigest(),
        'procedure_sha256': sha256(Path(__file__).read_bytes()).hexdigest(),
        'gc_enabled': gc.isenabled(), 'gc_thresholds': gc.get_threshold(),
        'cases': captured['cases'],
        'limits': [
            'One allocation-only observation per carrier and revision; no timing sample is replaced.',
            'Before-GC traced bytes include objects awaiting collection and interpreter allocations.',
            'After-GC bytes are an observed Python allocation total, not a native-RSS or universal leak bound.',
            'The fixture asserts public result/reader behavior and records owned-state release separately.']}
    result['status'] = 'passed' if (result['source_unchanged']
        and all(row['owned_values_released'] for row in result['cases'].values())) else 'failed'
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(result, indent=2, sort_keys=True) + '\n')
    print(json.dumps({'status': result['status'], 'output': str(args.output)}))
    return int(result['status'] != 'passed')


if __name__ == '__main__':
    raise SystemExit(main())
