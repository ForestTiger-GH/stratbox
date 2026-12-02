"""Execute maintained examples with finite controlled inputs and explicit scope.

This verifies the selected example profile. CLI-only checks and controlled
fixtures never establish historical publisher layout or original notebook
compatibility. Source-dependent tests retain their separate qualifications.
"""
from __future__ import annotations

import argparse
from datetime import datetime, timezone
from hashlib import sha256
import json
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
import time


ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
EXAMPLES = (
    'action_session.py', 'cbr_sors_restoration.py', 'data_lifecycle.py',
    'fns_portable_route.py', 'frg_cleanup_example.py', 'frg_portable_route.py',
    'frg_scan_example.py', 'ioapi_read_excel_example.py', 'ioapi_write_excel_example.py',
    'minfin_portable_route.py', 'pandas_read_excel_example.py', 'pandas_write_excel_example.py',
    'product_lifecycle.py', 'rosstat_kep2_offline.py', 'rosstat_originals_offline.py',
    'selective_form_exports.py', 'selective_originals.py', 'source_route.py',
    'typed_overlay.py', 'universal_storage_flow.py',
)


def _fixtures(directory):
    from openpyxl import Workbook
    from tests.domains_target.fns.fixtures import encoded, fixture
    from tests.domains_target.rosstat.fixtures import synthetic_kep2_bytes
    from datetime import date

    original = directory / 'fns.json'
    original.write_bytes(encoded(fixture(date(2026, 11, 10))))
    kep2 = directory / 'kep2.xlsx'
    kep2.write_bytes(synthetic_kep2_bytes())
    frame = directory / 'table.xlsx'
    workbook = Workbook()
    workbook.active.append(('A', 'B'))
    workbook.active.append((1, 'one'))
    workbook.active.append((2, 'two'))
    workbook.save(frame)
    workbook.close()
    fiscal = directory / 'fiscal.xlsx'
    workbook = Workbook()
    workbook.active.title = 'Fiscal source'
    for row in (('Code', 'Indicator', '2025-10', '2026-10'),
                ('1', 'Доходы, всего', '100', '110'),
                ('2', 'Расходы, всего', '120', '135'),
                ('3', 'Дефицит (-)/Профицит (+)', '-20', '-25')):
        workbook.active.append(row)
    workbook.save(fiscal)
    workbook.close()
    cleanup = directory / 'cleanup'
    cleanup.mkdir()
    actions = directory / 'actions.json'
    actions.write_text('[]', encoding='utf-8')
    return original, kep2, frame, fiscal, cleanup, actions


def qualify(output, *, only=()):
    output = output.resolve()
    output.parent.mkdir(parents=True, exist_ok=True)
    logs = output.parent / (output.stem + '-logs')
    logs.mkdir(exist_ok=True)
    selected = set(only) if only else set(EXAMPLES)
    rows = []
    if only and output.is_file():
        rows = [row for row in json.loads(output.read_text(encoding='utf-8'))['rows']
                if row['example'] not in selected]
    with TemporaryDirectory(prefix='stratbox-wave-vi-examples-') as name:
        directory = Path(name)
        original, kep2, frame, fiscal, cleanup, actions = _fixtures(directory)
        specifications = {
            'action_session.py': [str(original), '--issue', '2026-11-10'],
            'cbr_sors_restoration.py': ['--help'],
            'data_lifecycle.py': [],
            'fns_portable_route.py': [str(original), '2026-11-10', str(directory / 'fns-out'), '--series', 'fns.sme'],
            'frg_cleanup_example.py': [str(cleanup), '--actions', str(actions)],
            'frg_portable_route.py': [],
            'frg_scan_example.py': [str(cleanup)],
            'ioapi_read_excel_example.py': ['--path', str(frame), '--sheet', '0'],
            'ioapi_write_excel_example.py': ['--out', str(directory / 'io-written.xlsx')],
            'minfin_portable_route.py': [str(fiscal), '2026-11-01', str(directory / 'fiscal-out'),
                '--series', 'minfin.fedbud.annex3.monthly'],
            'pandas_read_excel_example.py': ['--path', str(frame), '--sheet', '0'],
            'pandas_write_excel_example.py': ['--out', str(directory / 'pandas-written.xlsx')],
            'product_lifecycle.py': ['--workspace', str(directory / 'product-out')],
            'rosstat_kep2_offline.py': ['--source', str(kep2), '--issue', '2025-01',
                '--output-root', str(directory / 'kep2-out')],
            'rosstat_originals_offline.py': [],
            'source_route.py': ['fns.sme', str(original), '--issue', '2026-11-10'],
            'typed_overlay.py': [],
            'universal_storage_flow.py': [str(original), '--root', str(directory / 'retained')],
        }
        tests = {
            'selective_form_exports.py': 'tests/integration/standard_routes/test_selective_form_exports_example.py',
            'selective_originals.py': 'tests/integration/standard_routes/test_selective_collector_example.py',
        }
        for filename in EXAMPLES:
            if filename not in selected:
                continue
            start = time.perf_counter()
            if filename in tests:
                command = [sys.executable, '-m', 'pytest', '-q', tests[filename], '--tb=short']
                profile = 'controlled_function_route'
            else:
                command = [sys.executable, str(ROOT / 'examples' / filename), *specifications[filename]]
                profile = 'cli_contract_only' if filename == 'cbr_sors_restoration.py' else 'controlled_execution'
            try:
                result = subprocess.run(command, cwd=ROOT, capture_output=True, timeout=180)
                exit_code = result.returncode
                data = result.stdout + result.stderr
            except subprocess.TimeoutExpired as error:
                exit_code = None
                data = (error.stdout or b'') + (error.stderr or b'') + b'\nPROFILE TIMEOUT\n'
            log = logs / (Path(filename).stem + '.log')
            log.write_bytes(data)
            rows.append({'example': filename, 'profile': profile,
                'assertion_outcome': 'passed' if exit_code == 0 else 'failed',
                'execution_exit_code': exit_code, 'elapsed_seconds': time.perf_counter() - start,
                'example_sha256': sha256((ROOT / 'examples' / filename).read_bytes()).hexdigest(),
                'log': str(log.relative_to(output.parent)), 'log_sha256': sha256(data).hexdigest(),
                'publisher_qualification': 'not_established',
                'limitations': ['CLI parsing does not qualify SORS source admission or numerical execution.']
                    if profile == 'cli_contract_only' else ['Controlled example inputs do not establish original publisher coverage.']})
            print(filename, profile, rows[-1]['assertion_outcome'], flush=True)
    rows.sort(key=lambda row: EXAMPLES.index(row['example']))
    report = {'schema': 'stratbox.wave-vi-examples/1',
        'evaluated_at': datetime.now(timezone.utc).isoformat(),
        'python': sys.version, 'declared_examples': len(EXAMPLES),
        'passed_profiles': sum(row['assertion_outcome'] == 'passed' for row in rows),
        'original_notebooks': {'count': 7, 'status': 'reviewed_goals_with_separate_full_task_verification',
            'primitive_entrances': 'examples/notebook_tasks.py',
            'full_task_profiles': 'examples/tasks'}, 'rows': rows}
    output.write_text(json.dumps(report, indent=2) + '\n', encoding='utf-8')
    return len(rows) == len(EXAMPLES) and all(row['assertion_outcome'] == 'passed' for row in rows)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output', type=Path, required=True)
    parser.add_argument('--only', action='append', choices=EXAMPLES,
        help='Replace only selected profile outcomes in an existing report after a targeted correction.')
    args = parser.parse_args()
    return 0 if qualify(args.output, only=args.only) else 1


if __name__ == '__main__':
    raise SystemExit(main())
