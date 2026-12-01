"""Measure finite calendar and exact membership workloads in fresh processes.

These synthetic workloads qualify their declared pure algorithms and refusal
bounds. They do not qualify publisher science, canonical persistence, numerical
arrays or the complete lifecycle scale matrix. Existing state/evidence and
composite probes measure those separate owners.
"""
from __future__ import annotations

import argparse
from datetime import date, datetime, timedelta, timezone
from hashlib import sha256
import json
from pathlib import Path
import platform
import resource
import statistics
import subprocess
import sys
from time import perf_counter
import tracemalloc

if __package__:
    from .qualification_inventory import source_digest
else:
    from qualification_inventory import source_digest


CASES = (
    *(('calendar', size) for size in (1, 100, 1000, 10000)),
    ('calendar_dense_exceptions', 10000),
    *(('coverage', size) for size in (15000, 100000)),
)


def workload(kind, size):
    if kind in {'calendar', 'calendar_dense_exceptions'}:
        from stratbox.shared.time.calendars import CalendarRule, CalendarSegment, CalendarException, enumerate_expectations
        start = date(1990, 1, 1)
        end = start + timedelta(days=size)
        exceptions = tuple(CalendarException(start + timedelta(days=i), 'exclude', 'controlled-fixture')
            for i in range(0, size, 2)) if kind == 'calendar_dense_exceptions' else ()
        rule = CalendarRule('fixture.daily', 'fixture.daily', (
            CalendarSegment(start, end, 'day', due_after_days=0, evidence_ref='controlled-fixture'),
        ), status='qualified', evidence_ref='controlled-fixture', exceptions=exceptions)
        value = enumerate_expectations(rule, start, end - timedelta(days=1),
            evaluated_at=datetime(2030, 1, 1, tzinfo=timezone.utc), max_items=size)
        expected = size - len(exceptions)
        assert value.closed and len(value.issues) == expected
        assert value.issues[0].issue_date == start + timedelta(days=bool(exceptions))
        assert value.issues[-1].issue_date == end - timedelta(days=1)
        # A finite refusal is a required safety observation, not a faster
        # successful execution of the declared full workload.
        if size > 1 and not exceptions:
            try:
                enumerate_expectations(rule, start, end - timedelta(days=1),
                    evaluated_at=datetime(2030, 1, 1, tzinfo=timezone.utc), max_items=size - 1)
            except Exception as error:
                from stratbox.shared.errors import StratboxValueError
                assert isinstance(error, StratboxValueError)
                refusal = error.code
            else:
                raise AssertionError('The declared calendar issue limit was not enforced.')
        else:
            refusal = 'separate_calendar_limit_case' if exceptions else 'not_applicable_single_issue'
        return {'issues': len(value.issues), 'closed': value.closed,
            'exact_date_endpoints': True, 'exception_count': len(exceptions),
            'over_limit_refusal': refusal}
    if kind == 'coverage':
        from stratbox.shared.data.expectations import ExpectationSet, MemberKey, evaluate_coverage
        members = tuple(MemberKey('coordinate', 'fixture.scope', (('row', str(i)),)) for i in range(size))
        expected = ExpectationSet('fixture.scope', 'controlled-fixture', members, closed=True)
        complete = evaluate_coverage(expected, members, phase='accepted', observation_closed=True,
            max_members=size)
        assert complete.status == 'complete' and complete.counts.required == size
        assert complete.counts.satisfied == size and complete.counts.missing == 0
        sparse = tuple(member for i, member in enumerate(members) if i % 10)
        incomplete = evaluate_coverage(expected, sparse, phase='accepted', observation_closed=True,
            max_members=size, examples_limit=8)
        assert incomplete.status == 'partial' and incomplete.counts.missing == size // 10
        assert len(incomplete.missing_examples) == 8 and incomplete.examples_truncated
        unclosed = evaluate_coverage(expected, sparse, phase='accepted', observation_closed=False,
            max_members=size, examples_limit=8)
        assert unclosed.status != 'complete' and unclosed.counts.not_observed == size // 10
        # Exercise optional membership and duplicate conflict at the measured
        # cardinality, rather than borrowing a small unit fixture's result.
        # The omitted optional tenth creates no obligation; the omitted
        # required tenth remains missing even when a duplicate is observed.
        required = tuple(member for i, member in enumerate(members) if i % 10 != 9)
        optional = tuple(member for i, member in enumerate(members) if i % 10 == 9)
        mixed_expectation = ExpectationSet('fixture.scope', 'controlled-mixed-fixture',
            required, optional, closed=True)
        mixed_actual = tuple(member for i, member in enumerate(members) if i % 10 not in (0, 9))
        mixed = evaluate_coverage(mixed_expectation, (*mixed_actual, mixed_actual[0]),
            phase='accepted', observation_closed=True, max_members=size, examples_limit=8)
        assert mixed.status == 'conflicted' and mixed.counts.conflicted == 1
        assert mixed.counts.required == size * 9 // 10
        assert mixed.counts.satisfied == size * 8 // 10
        assert mixed.counts.missing == size // 10 and mixed.counts.unexpected == 0
        assert len(mixed.missing_examples) == 8 and len(mixed.conflicted_examples) == 1
        return {'required': size, 'satisfied_complete': complete.counts.satisfied,
            'missing_partial': incomplete.counts.missing,
            'unknown_unclosed': unclosed.counts.not_observed,
            'bounded_missing_examples': len(incomplete.missing_examples),
            'examples_truncated': incomplete.examples_truncated,
            'mixed_required': mixed.counts.required, 'mixed_optional': len(optional),
            'mixed_missing': mixed.counts.missing, 'mixed_conflicted': mixed.counts.conflicted,
            'mixed_unexpected': mixed.counts.unexpected}
    raise ValueError('Unknown lifecycle workload.')


def sample(repository, kind, size, allocations):
    sys.path.insert(0, str(repository / 'src'))
    before = source_digest(repository)
    from stratbox import __version__
    report = {'kind': kind, 'size': size, 'python': platform.python_version(),
        'package_version': __version__, 'source_sha256': before,
        'harness_sha256': sha256(Path(__file__).read_bytes()).hexdigest(),
        'fixture_kind': 'controlled_synthetic', 'allocation_tracking': allocations}
    started = perf_counter()
    if allocations:
        tracemalloc.start()
    try:
        report['observation'] = workload(kind, size)
        report['status'] = 'passed'
    except Exception as error:
        report.update(status='failed', exception_type=type(error).__name__,
            code=getattr(error, 'code', None), reason=str(error)[:512])
    finally:
        report['elapsed_seconds'] = perf_counter() - started
        if allocations:
            report['tracemalloc_peak_bytes'] = tracemalloc.get_traced_memory()[1]
            tracemalloc.stop()
    report['rss_peak_bytes'] = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss * 1024
    report['source_unchanged'] = before == source_digest(repository)
    if not report['source_unchanged']:
        report['status'] = 'failed'
    return report


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--repository', type=Path, default=Path(__file__).resolve().parents[1])
    parser.add_argument('--output', type=Path, required=True)
    parser.add_argument('--samples', type=int, default=5)
    parser.add_argument('--no-allocations', action='store_true')
    parser.add_argument('--worker', choices=('calendar', 'calendar_dense_exceptions', 'coverage'), help=argparse.SUPPRESS)
    parser.add_argument('--size', type=int, help=argparse.SUPPRESS)
    args = parser.parse_args(argv)
    if args.worker:
        report = sample(args.repository.resolve(), args.worker, args.size, not args.no_allocations)
    else:
        if not 1 <= args.samples <= 100:
            parser.error('--samples must be between 1 and 100.')
        if args.output.exists():
            raise FileExistsError(args.output)
        raw = args.output.with_name(args.output.stem + '-samples')
        raw.mkdir(parents=True, exist_ok=False)
        frozen = source_digest(args.repository.resolve())
        harness_identity = sha256(Path(__file__).read_bytes()).hexdigest()
        results = []
        for kind, size in CASES:
            for index in range(args.samples + 1):
                path = raw / f'{kind}-{size}-{index:02d}.json'
                command = [sys.executable, str(Path(__file__).resolve()),
                    '--repository', str(args.repository.resolve()), '--worker', kind,
                    '--size', str(size), '--output', str(path)]
                if args.no_allocations:
                    command.append('--no-allocations')
                completed = subprocess.run(command, cwd=args.repository, capture_output=True, text=True)
                if path.is_file():
                    item = json.loads(path.read_text(encoding='utf-8'))
                else:
                    item = {'kind': kind, 'size': size, 'status': 'failed',
                        'returncode': completed.returncode, 'stderr': completed.stderr[-4096:]}
                    path.write_text(json.dumps(item, indent=2) + '\n', encoding='utf-8')
                item.update(role='warmup' if index == 0 else 'measured',
                    index=index, path=path.name, sha256=sha256(path.read_bytes()).hexdigest())
                results.append(item)
                print(json.dumps({key: item[key] for key in ('kind', 'size', 'role', 'status')}), flush=True)
        summary = []
        for kind, size in CASES:
            items = [item for item in results if item['kind'] == kind and item['size'] == size
                and item['role'] == 'measured']
            valid = [item for item in items if item['status'] == 'passed']
            row = {'kind': kind, 'size': size, 'measured_samples': len(items),
                'passed_samples': len(valid), 'status': 'passed' if len(valid) == args.samples else 'failed'}
            for metric in ('elapsed_seconds', 'rss_peak_bytes', 'tracemalloc_peak_bytes'):
                values = [item[metric] for item in valid if metric in item]
                if values:
                    ordered = sorted(values)
                    row[metric] = {'median': statistics.median(values),
                        'p95_observed': ordered[min(len(ordered) - 1, int(.95 * len(ordered)))],
                        'minimum': min(values), 'maximum': max(values)}
            summary.append(row)
        report = {'schema': 'stratbox.data-lifecycle-benchmark/1',
            'created_at': datetime.now(timezone.utc).isoformat(),
            'source_sha256': frozen, 'samples': results, 'summary': summary,
            'harness_sha256': harness_identity,
            'source_unchanged': frozen == source_digest(args.repository.resolve()),
            'scope': ['Pure finite calendar enumeration with over-limit refusal.',
                'Exact closed and unclosed coverage comparisons, bounded examples.',
                'Synthetic algorithm qualification only; no publisher, persistence or full-wave claim.'],
            'status': 'passed' if all(item['status'] == 'passed' and
                item.get('source_sha256') == frozen and item.get('harness_sha256') == harness_identity
                for item in results) else 'failed'}
        if not report['source_unchanged']:
            report['status'] = 'failed'
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(report, indent=2, sort_keys=True) + '\n', encoding='utf-8')
    return report['status'] != 'passed'


if __name__ == '__main__':
    raise SystemExit(main())
