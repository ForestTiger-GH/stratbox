"""Run explicit offline example fixtures in a selected checkout or installed root.

This diagnostic harness records individual scripts and prerequisites. Synthetic
fixtures establish technical/scientific behavior only for their stated data.
"""
from __future__ import annotations

import argparse
from concurrent.futures import ThreadPoolExecutor
from datetime import date, datetime, timezone
import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import time


CHILD = '''
import pathlib, runpy, sys
repository = pathlib.Path(sys.argv[1]).resolve()
runtime = pathlib.Path(sys.argv[2]).resolve()
script = pathlib.Path(sys.argv[3]).resolve()
arguments = sys.argv[4:]
sys.path[:0] = [str(runtime), str(repository / 'examples'), str(repository)]
sys.argv = [str(script), *arguments]
status = 0
try:
    runpy.run_path(str(script), run_name='__main__')
except SystemExit as stop:
    status = stop.code or 0
finally:
    origins = [(name, getattr(module, '__file__', None)) for name, module in sys.modules.items()
        if name == 'stratbox' or name.startswith('stratbox.')]
    for name, origin in origins:
        if origin is not None:
            assert pathlib.Path(origin).resolve().is_relative_to(runtime), (name, origin)
raise SystemExit(status)
'''


def digest(path):
    raw = path.read_bytes()
    return {'bytes': len(raw), 'sha256': hashlib.sha256(raw).hexdigest()}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--repository', type=Path, required=True)
    parser.add_argument('--runtime', type=Path)
    parser.add_argument('--output', type=Path, required=True)
    parser.add_argument('--include-sors', action='store_true')
    args = parser.parse_args()
    repository = args.repository.resolve()
    runtime = (args.runtime or repository / 'src').resolve()
    sys.path[:0] = [str(runtime), str(repository)]
    import stratbox
    assert Path(stratbox.__file__).resolve().is_relative_to(runtime)
    from tests.domains_target.fns.fixtures import encoded, fixture
    from tests.domains_target.minfin.test_static_domain import workbook
    from tests.domains_target.rosstat.fixtures import synthetic_kep2_bytes
    import openpyxl

    started = datetime.now(timezone.utc).isoformat()
    output = args.output.resolve()
    logs = output.with_name(output.stem + '-samples')
    logs.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(prefix='stratbox-example-qualification-') as temporary:
        directory = Path(temporary)
        original = directory / 'original.txt'
        original.write_bytes(b'Explicit offline byte fixture\x00\xff\n')
        simple = directory / 'simple.xlsx'
        book = openpyxl.Workbook()
        book.active.append(('A', 'B'))
        for row in ((1, 'one'), (2, 'two'), (3, 'three')):
            book.active.append(row)
        book.save(simple)
        book.close()
        fns = directory / 'fns.json'
        fns.write_bytes(encoded(fixture(date(2026, 11, 10))))
        minfin = directory / 'minfin.xlsx'
        minfin.write_bytes(workbook((('1', 'Доходы, всего', '100.0000', '110'),
            ('2', 'Расходы, всего', '120', '135'),
            ('3', 'Дефицит (-)/Профицит (+)', '-20', '-25'))).data)
        kep2 = directory / 'kep2.xlsx'
        kep2.write_bytes(synthetic_kep2_bytes())
        scan = directory / 'scan'
        scan.mkdir()
        (scan / 'unrecognized.txt').write_bytes(b'Preserve unknown source files.')
        maintenance = directory / 'maintenance'
        maintenance.mkdir()
        source = maintenance / 'observed.txt'
        source.write_bytes(b'Exact owned maintenance fixture.')
        actions = directory / 'actions.json'
        actions.write_text(json.dumps([{'source': 'observed.txt', 'operation': 'move',
            'destination': 'archive/observed.txt',
            'expected_sha256': hashlib.sha256(source.read_bytes()).hexdigest(),
            'expected_size': source.stat().st_size}]))
        cases = [
            ('typed_overlay.py', [], 'Self-contained successful and typed rejected SDK calls.'),
            ('frg_portable_route.py', [], 'Self-contained synthetic workbook with exact decimal token and portable replay.'),
            ('rosstat_originals_offline.py', [], 'Synthetic HTML/PDF, local retention and an in-memory notification channel; no live publication claim.'),
            ('universal_storage_flow.py', [str(original), '--root', str(directory / 'universal-output')], 'Exact supplied binary bytes retained and read back.'),
            ('ioapi_read_excel_example.py', ['--path', str(simple)], 'Three-row supplied XLSX, default sheet.'),
            ('ioapi_write_excel_example.py', ['--out', str(directory / 'ioapi-output.xlsx')], 'Local three-row XLSX output.'),
            ('pandas_read_excel_example.py', ['--path', str(simple)], 'Three-row supplied XLSX through pandas.'),
            ('pandas_write_excel_example.py', ['--out', str(directory / 'pandas-output.xlsx')], 'Local three-row XLSX through pandas.'),
            ('action_session.py', [str(fns), '--issue', '2026-11-10'], 'Synthetic complete FNS SME publication in a prepared cascade.'),
            ('source_route.py', ['fns.sme', str(fns), '--issue', '2026-11-10'], 'Synthetic complete FNS SME publication through the standard scenario.'),
            ('fns_portable_route.py', [str(fns), '2026-11-10', str(directory / 'fns-output'), '--series', 'fns.sme'], 'FNS original, exact observations, portable dataset and rendered artifact.'),
            ('minfin_portable_route.py', [str(minfin), '2026-11-01', str(directory / 'minfin-output')], 'Synthetic six-observation budget, portable history and rendered artifact.'),
            ('rosstat_kep2_offline.py', ['--source', str(kep2), '--issue', '2025-01', '--output-root', str(directory / 'kep2-output')], 'Explicit synthetic KEP2 fixture through retained physical/data/view/product stages.'),
            ('frg_scan_example.py', [str(scan)], 'Explicit directory with an unknown file; no unsupported publisher recognition inferred.'),
            ('frg_cleanup_example.py', [str(maintenance), '--actions', str(actions)], 'Preview one exact explicitly supplied move within a temporary owner directory.'),
        ]
        if args.include_sors:
            sys.path.insert(0, str(repository / 'tests/cbr_sors_restoration'))
            from test_snapshots import small_complete_bundle
            from stratbox.domains.cbr.calculations.sors.serialization import encode
            resume = directory / 'sors-source.json'
            resume.write_bytes(encode(small_complete_bundle()))
            cases.append(('cbr_sors_restoration.py', ['--resume-input', str(resume),
                '--as-of', '2026-06-01', '--output-dir', str(directory / 'sors-output')],
                'Explicit synthetic ten-source bundle through the actual retained-input SORS CLI.'))
        fixtures = {path.name: digest(path) for path in (original, simple, fns, minfin, kep2, actions)}

        def run(case):
            name, parameters, scope = case
            command = [sys.executable, '-I', '-B', '-c', CHILD, str(repository), str(runtime),
                str(repository / 'examples' / name), *parameters]
            start = time.perf_counter()
            try:
                result = subprocess.run(command, cwd=directory, capture_output=True, text=True, timeout=180)
                status, stdout, stderr = result.returncode, result.stdout, result.stderr
            except subprocess.TimeoutExpired as error:
                status, stdout, stderr = 124, str(error.stdout or ''), str(error.stderr or '')
            (logs / (name + '.log')).write_text(stdout + '\n' + stderr)
            item = {'example': 'examples/' + name, 'scope': scope, 'exit_code': status,
                'seconds': time.perf_counter() - start, 'arguments': parameters,
                'example_source': digest(repository / 'examples' / name),
                'log': name + '.log', 'summary': stdout[-1500:], 'error': stderr[-2500:]}
            print(json.dumps({'example': name, 'exit_code': status, 'seconds': item['seconds']}), flush=True)
            return item

        with ThreadPoolExecutor(max_workers=2) as pool:
            results = list(pool.map(run, cases))
        # The two stateful collector examples are exercised by their real
        # offline integration fixtures, including original bytes and restart.
        integration = [
            'tests/integration/standard_routes/test_selective_collector_example.py',
            'tests/integration/standard_routes/test_selective_form_exports_example.py',
        ]
        test_command = [sys.executable, '-m', 'pytest', '-q', *integration,
            '--junitxml=' + str(logs / 'selective-examples.xml')]
        environment = dict(os.environ, PYTHONPATH=str(runtime) + os.pathsep + str(repository))
        tested = subprocess.run(test_command, cwd=repository, env=environment, capture_output=True, text=True, timeout=180)
        (logs / 'selective-examples.log').write_text(tested.stdout + '\n' + tested.stderr)
        for name, test in zip(('selective_originals.py', 'selective_form_exports.py'), integration):
            results.append({'example': 'examples/' + name, 'scope': 'Actual offline exported function, via ' + test,
                'exit_code': tested.returncode, 'example_source': digest(repository / 'examples' / name),
                'junit': 'selective-examples.xml', 'log': 'selective-examples.log'})
        artifacts = {path.relative_to(directory).as_posix(): digest(path)
            for root in ('universal-output', 'fns-output', 'minfin-output', 'kep2-output', 'sors-output')
            for path in (directory / root).rglob('*') if path.is_file()}
        missing = sorted({path.name for path in (repository / 'examples').glob('*.py')}
            - {Path(item['example']).name for item in results})
        report = {'schema': 'stratbox.wave-iii-example-qualification/1',
            'status': 'passed' if not missing and all(item['exit_code'] == 0 for item in results) else 'failed_or_incomplete',
            'phase': 'development_diagnostic', 'started_at': started,
            'finished_at': datetime.now(timezone.utc).isoformat(), 'runtime_root': str(runtime),
            'fixtures': fixtures, 'cases': results, 'missing_examples': missing,
            'artifact_byte_digests': artifacts,
            'limitations': ['Synthetic fixture scope only; no live publisher or real-source completeness claim.',
                'This diagnostic does not replace the frozen full-suite and installed distribution gates.']}
        output.write_text(json.dumps(report, indent=2) + '\n')
        print(json.dumps({'status': report['status'], 'cases': len(results), 'missing': missing,
            'failed': [item['example'] for item in results if item['exit_code']]}), flush=True)
        return bool(missing or any(item['exit_code'] for item in results))


if __name__ == '__main__':
    raise SystemExit(main())
