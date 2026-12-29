"""Exercise the maintained offline example catalog against one installed package.

Usage: python -I -B scripts/installed_examples_smoke.py INSTALLED_ROOT REPOSITORY

The repository supplies example programs and explicit synthetic test fixtures.
Every loaded stratbox module must come from INSTALLED_ROOT. Standard output is
one JSON report; each child program's output is captured inside that report.
Requires the test extra, including the optional numerical solver.
"""
from __future__ import annotations

import argparse
import ast
from concurrent.futures import ThreadPoolExecutor
from contextlib import redirect_stderr, redirect_stdout
from datetime import date, datetime, timezone
from hashlib import sha256
from io import StringIO
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import time
import traceback


CHILD = '''
import json, os, pathlib, runpy, sys
os.environ['STRATBOX_DEVELOPMENT'] = '1'
runtime, repository, metadata_path = map(pathlib.Path, sys.argv[1:4])
spec = json.loads(sys.argv[4])
sys.path[:0] = [str(runtime), str(repository / 'examples'), str(repository),
    str(repository / 'tests/cbr_sors_restoration')]
import stratbox
from stratbox.shared.build import implementation_identity
metadata = {'package_version': stratbox.__version__, 'build_identity': implementation_identity()}
try:
    path = repository / spec['path']
    if spec['mode'] == 'cli':
        sys.argv = [str(path), *spec['arguments']]
        runpy.run_path(str(path), run_name='__main__')
    else:
        namespace = runpy.run_path(str(path))
        for call in spec['calls']:
            arguments = call.get('arguments', {})
            if 'tmp_path' in call:
                target = pathlib.Path(call['tmp_path'])
                target.mkdir(parents=True)
                result = namespace[call['function']](target, **arguments)
                if call['function'] == 'smoke_generated_notebook':
                    task = arguments['task']
                    runs = metadata.setdefault('client_runs', {})
                    if task in runs:
                        raise ValueError('Duplicate client execution.')
                    from importlib.metadata import distribution
                    client = arguments['client']
                    result['sha256'] = client['sha256']
                    result['archive_sha256'] = None
                    if client['record']:
                        record = json.loads(pathlib.Path(client['record']).read_text('utf-8'))
                        info = json.loads(distribution('stratbox').read_text('direct_url.json') or '{}')
                        archive = info.get('archive_info', {})
                        digest = (archive.get('hashes', {}).get('sha256')
                                  or archive.get('hash', '').removeprefix('sha256='))
                        if (not digest or record['sha256'] != digest
                                or result['build_identity'] != record['build_identity']
                                or result['build_identity'] != metadata['build_identity']
                                or record['source_revision'] != client['revision']):
                            raise ValueError('Installed archive, build or source does not match release evidence.')
                        result['archive_sha256'] = digest
                    runs[task] = result
            else:
                namespace[call['function']](**arguments)
finally:
    origins = {}
    violations = []
    for name, module in tuple(sys.modules.items()):
        if name == 'stratbox' or name.startswith('stratbox.'):
            location = getattr(module, '__file__', None)
            if location is not None:
                location = pathlib.Path(location).resolve()
                if not location.is_relative_to(runtime):
                    violations.append((name, str(location)))
                else:
                    origins[name] = location.relative_to(runtime).as_posix()
            for package_path in getattr(module, '__path__', ()):
                if not pathlib.Path(package_path).resolve().is_relative_to(runtime):
                    violations.append((name, str(package_path)))
    metadata.update(loaded_module_count=len(origins), module_origins=origins,
        origin_violations=violations)
    metadata_path.write_text(json.dumps(metadata, sort_keys=True))
    if violations or not origins:
        raise RuntimeError('Example escaped the selected installed package: ' + repr(violations))
'''


def digest(path: Path) -> dict:
    raw = path.read_bytes()
    return {'bytes': len(raw), 'sha256': sha256(raw).hexdigest()}


def captured_text(text: str) -> dict:
    raw = text.encode('utf-8')
    return {'bytes': len(raw), 'sha256': sha256(raw).hexdigest(),
        'tail': text[-16_384:], 'truncated': len(text) > 16_384}


def check_origins(runtime: Path) -> int:
    count = 0
    for name, module in tuple(sys.modules.items()):
        if name == 'stratbox' or name.startswith('stratbox.'):
            location = getattr(module, '__file__', None)
            if location is not None:
                if not Path(location).resolve().is_relative_to(runtime):
                    raise RuntimeError('Fixture construction escaped the installed package: ' + name)
                count += 1
            for package_path in getattr(module, '__path__', ()):
                if not Path(package_path).resolve().is_relative_to(runtime):
                    raise RuntimeError('Fixture package escaped the installed package: ' + name)
    if not count:
        raise RuntimeError('No installed stratbox modules were inspected')
    return count


def fixtures(repository: Path, root: Path) -> dict[str, Path]:
    """Prepare finite scientific inputs without changing domain admission rules."""
    from openpyxl import Workbook
    from stratbox.domains.russia.minfin.common.semantics import BUDGET_ROWS
    from tests.domains_target.fns.fixtures import encoded, fixture
    from tests.domains_target.minfin.test_static_domain import workbook
    from tests.domains_target.rosstat.fixtures import synthetic_kep2_bytes

    paths = {name: root / name for name in ('original.bin', 'simple.xlsx',
        'fns.json', 'minfin.xlsx', 'kep2.xlsx', 'actions.json', 'sors-source.json')}
    paths['original.bin'].write_bytes(b'Explicit offline byte fixture\x00\xff\n')
    book = Workbook()
    book.active.append(('A', 'B'))
    for row in ((1, 'one'), (2, 'two'), (3, 'three')):
        book.active.append(row)
    book.save(paths['simple.xlsx'])
    book.close()
    paths['fns.json'].write_bytes(encoded(fixture(date(2026, 11, 10))))
    amounts = {'1': ('100.0000', '110'), '2': ('120', '135'), '3': ('-20', '-25')}
    paths['minfin.xlsx'].write_bytes(workbook(tuple(
        (rule.code, rule.label, *amounts[rule.code]) for rule in BUDGET_ROWS)).data)
    paths['kep2.xlsx'].write_bytes(synthetic_kep2_bytes())
    (root / 'scan').mkdir()
    (root / 'scan/unrecognized.txt').write_bytes(b'Preserve unknown source files.')
    (root / 'maintenance').mkdir()
    source = root / 'maintenance/observed.txt'
    source.write_bytes(b'Exact owned maintenance fixture.')
    paths['actions.json'].write_text(json.dumps([{'source': source.name,
        'operation': 'move', 'destination': 'renamed.txt',
        'expected_sha256': digest(source)['sha256'], 'expected_size': source.stat().st_size}]))
    sys.path.insert(0, str(repository / 'tests/cbr_sors_restoration'))
    from test_snapshots import small_complete_bundle
    from stratbox.domains.russia.cbr.calculations.sors.serialization import encode
    paths['sors-source.json'].write_bytes(encode(small_complete_bundle()))
    return paths


def qualify(runtime: Path, repository: Path, *, notebooks=None, record=None) -> dict:
    runtime, repository = runtime.resolve(), repository.resolve()
    if not (runtime / 'stratbox/__init__.py').is_file():
        raise ValueError('INSTALLED_ROOT must contain the selected stratbox package')
    sys.path[:0] = [str(runtime), str(repository)]
    import stratbox
    from stratbox.shared.build import implementation_identity
    build = implementation_identity()
    started = datetime.now(timezone.utc).isoformat()
    parent_stdout, parent_stderr = StringIO(), StringIO()
    with tempfile.TemporaryDirectory(prefix='stratbox-installed-examples-') as temporary:
        root = Path(temporary)
        from scripts.release_qualification import clients, TASK_IDS
        if notebooks is None:
            from scripts.build_analytical_notebooks import build as generate
            notebooks = root / 'notebooks'
            revision = subprocess.check_output(['git', 'rev-parse', 'HEAD'], cwd=repository, text=True).strip()
            generate(notebooks, revision=revision)
        else:
            notebooks = Path(notebooks).resolve()
            if record is None:
                raise ValueError('Expected the installed release record.')
            revision = json.loads(record.read_text('utf-8'))['source_revision']
        package, _ = clients(notebooks, revision)
        selections = {task: {'path': str(notebooks / item['filename']), 'sha256': item['sha256'],
                             'revision': revision, 'record': str(record.resolve()) if record else None}
                      for task, item in package['clients'].items()}
        with redirect_stdout(parent_stdout), redirect_stderr(parent_stderr):
            supplied = fixtures(repository, root)
        scopes = [
            ('data_lifecycle.py', [], 'Declared F102 calendar, controlled independent coverage, exact accepted portable representation and explicit unknown scientific currentness.'),
            ('product_lifecycle.py', ['--workspace', root / 'product-output', '--change-profile'], 'Independent finite local table, exact retained member, qualified edition, conditional publication, verified local delivery and profile-only reform through the common processing planner.'),
            ('typed_overlay.py', [], 'Self-contained SDK success and typed rejection.'),
            ('frg_portable_route.py', [], 'Synthetic exact-decimal workbook, portable replay and rendered product; no publisher layout claim.'),
            ('rosstat_originals_offline.py', [], 'Synthetic HTML/PDF, local retention and an in-memory notification channel.'),
            ('universal_storage_flow.py', [supplied['original.bin'], '--root', root / 'universal-output'], 'Exact supplied binary bytes retained and read back.'),
            ('ioapi_read_excel_example.py', ['--path', supplied['simple.xlsx']], 'Supplied three-row workbook through the spreadsheet dispatcher.'),
            ('ioapi_write_excel_example.py', ['--out', root / 'ioapi-output.xlsx'], 'Three-row workbook written through the spreadsheet dispatcher and checked cell by cell.'),
            ('pandas_read_excel_example.py', ['--path', supplied['simple.xlsx']], 'Supplied three-row workbook through pandas.'),
            ('pandas_write_excel_example.py', ['--out', root / 'pandas-output.xlsx'], 'Three-row workbook written through pandas and checked cell by cell.'),
            ('action_session.py', [supplied['fns.json'], '--issue', '2026-11-10'], 'Synthetic complete 89-region FNS publication in a prepared cascade.'),
            ('source_route.py', ['fns.sme', supplied['fns.json'], '--issue', '2026-11-10'], 'Synthetic complete 89-region FNS publication through the standard scenario.'),
            ('fns_portable_route.py', [supplied['fns.json'], '2026-11-10', root / 'fns-output', '--series', 'fns.sme'], 'FNS original, exact observations, retained portable dataset and rendered artifact.'),
            ('minfin_portable_route.py', [supplied['minfin.xlsx'], '2026-11-01', root / 'minfin-output'], 'Synthetic six-observation budget, retained portable dataset and rendered artifact.'),
            ('rosstat_kep2_offline.py', ['--source', supplied['kep2.xlsx'], '--issue', '2025-01', '--output-root', root / 'kep2-output'], 'Synthetic KEP2 layout through retained physical, observation, view and product stages.'),
            ('frg_scan_example.py', [root / 'scan'], 'Explicit directory containing an unknown file; no recognition of a delivered publisher report is claimed.'),
            ('frg_cleanup_example.py', [root / 'maintenance', '--actions', supplied['actions.json']], 'Preview and apply an exact same-directory move in a temporary directory; byte identity checked after the move.'),
            ('cbr_sors_restoration.py', ['--resume-input', supplied['sors-source.json'], '--as-of', '2026-06-01', '--output-dir', root / 'sors-output'], 'Expected source-admission refusal for an incomplete synthetic publication bundle; successful strict numerical and crosswalk/product routes are checked separately.'),
        ]
        specifications = [{'path': 'examples/' + name, 'mode': 'cli',
            'arguments': list(map(str, arguments)), 'scope': scope} for name, arguments, scope in scopes]
        specifications.extend([
            {'path': 'tests/integration/standard_routes/test_selective_collector_example.py',
                'mode': 'calls', 'example': 'selective_originals.py',
                'calls': [{'function': 'test_explicit_rolling_originals_restart_uses_304_and_retained_archive',
                    'tmp_path': str(root / 'selective-originals')}],
                'scope': 'Actual collect_once function: synthetic HTTP 200 then 304 across restart, exact retained archive and confirmed delivery.'},
            {'path': 'tests/integration/standard_routes/test_selective_form_exports_example.py',
                'mode': 'calls', 'example': 'selective_form_exports.py',
                'calls': [{'function': 'test_selected_form_export_publishes_each_csv_with_full_evidence',
                    'tmp_path': str(root / 'selective-forms')}],
                'scope': 'Actual export_forms_once function: explicit DBF selection, full preservation sidecars, exact CSV lexemes and archive bytes.'},
            {'path': 'tests/integration/standard_routes/test_notebook_task_equivalents.py',
                'mode': 'calls', 'example': 'notebook_tasks.py',
                'calls': [{'function': 'test_notebook_equivalent_executes_an_ordinary_prepared_goal',
                    'tmp_path': str(root / 'notebook-roles' / role), 'arguments': {'role': role}}
                    for role in ('frank_rg', 'cbr_originals', 'dbf_csv', 'kep2',
                        'industry_apk', 'banking_forms', 'escrow_history')],
                'supplemental_profiles': [
                    {'role': role, 'path': 'tests/integration/notebook_tasks/' + filename,
                        'mode': 'calls', 'timeout_seconds': 1800 if role in {'industry_apk', 'generated_clients'} else 600,
                        'calls': [{'function': function, **({'tmp_path': str(root / 'full-task-goals' / role / str(index))}
                            if needs_tmp else {}), **({'arguments': arguments} if arguments else {})}
                            for index, (function, needs_tmp, arguments) in enumerate(calls)]}
                    for role, filename, calls in (
                        ('registry', 'test_task_routes.py', (
                            ('test_full_task_routes_resolve_all_seven_reviewed_application_goals', False, {}),)),
                        ('frank_rg', 'test_frank_directory.py', (
                            ('test_full_frank_preview_resolves_versions_preserves_and_applies_exact_changes', True, {}),
                            ('test_frank_preview_cannot_delete_a_file_changed_after_review', True, {}))),
                        ('cbr_originals', 'test_originals.py', (
                            ('test_full_collector_keeps_requested_failures_and_exact_successful_originals', True, {}),
                            ('test_indexed_original_task_keeps_missing_asset_as_an_explicit_obligation', True, {}),
                            ('test_indexed_original_task_preserves_conflicting_selection_evidence', True, {}))),
                        ('dbf_csv', 'test_dbf_exports.py', (
                            ('test_window_discovers_actual_dates_exports_every_dbf_and_preserves_lexemes', True, {}),
                            ('test_eligible_policy_records_missing_coordinate_and_continues_after_corrupt_dbf', True, {}),
                            ('test_strict_missing_membership_stops_before_acquisition', True, {}),
                            ('test_window_keeps_each_unknown_forms_actual_cadence_without_cross_form_obligations', True, {}))),
                        ('kep2', 'test_kep2.py', (
                            ('test_original_or_physical_entrance_retains_complete_long_data_and_monthly_three_blocks', True,
                                {'entrance': 'original'}),
                            ('test_original_or_physical_entrance_retains_complete_long_data_and_monthly_three_blocks', True,
                                {'entrance': 'physical'}),
                            ('test_task_requires_one_finite_entrance_and_explicit_issue', False, {}))),
                        ('industry_apk', 'test_industry.py', (
                            ('test_four_distinct_workbooks_retain_source_total_and_calculated_apk_histories', False, {}),
                            ('test_missing_family_or_policy_expectation_fails_before_sdk_execution', False, {}))),
                        ('banking_forms', 'test_banking_forms.py', (
                            ('test_caller_cadence_uses_explicit_anchor_and_inclusive_window', False, {}),
                            ('test_selected_bank_financial_workbook_spans_two_issue_dates', False, {}),
                            ('test_required_form_inventory_cannot_be_inferred_from_successful_inputs', False, {}),
                            ('test_selected_subject_absence_is_explicit_and_never_substituted', False, {}))),
                        ('escrow_history', 'test_escrow.py', (
                            ('test_full_escrow_task_discovers_history_exports_ten_measures_and_reuses_accepted_issues', True, {}),
                            ('test_escrow_task_reports_missing_requested_issue_without_promoting_full_history', True, {}),
                            ('test_date_object_late_entrance_runs_without_discovery_or_network', True, {}))),
                        ('generated_clients', 'test_build_analytical_notebooks.py', tuple(
                            ('smoke_generated_notebook', True, {'task': task, 'client': selections[task]})
                            for task in sorted(TASK_IDS))),
                    )],
                'scope': 'Seven primitive entrances, complete reviewed application goals and all generated notebook clients through both installed analytical SDK entrances. Controlled inputs retain explicit scientific and historical limits.'},
        ])

        def execute(spec: dict, label: str) -> tuple[dict, str, str]:
            metadata = root / (label + '.modules.json')
            command = [sys.executable, '-I', '-B', '-c', CHILD, str(runtime),
                str(repository), str(metadata), json.dumps(spec)]
            began = time.perf_counter()
            try:
                process = subprocess.run(command, cwd=root, capture_output=True, text=True,
                    timeout=spec.get('timeout_seconds', 240))
                code, stdout, stderr = process.returncode, process.stdout, process.stderr
            except subprocess.TimeoutExpired as failure:
                code = 124
                stdout = (failure.stdout or b'').decode('utf-8', 'replace') if isinstance(failure.stdout, bytes) else (failure.stdout or '')
                stderr = (failure.stderr or b'').decode('utf-8', 'replace') if isinstance(failure.stderr, bytes) else (failure.stderr or '')
            origins = json.loads(metadata.read_text()) if metadata.exists() else {}
            valid = bool(origins.get('loaded_module_count') and not origins.get('origin_violations')
                and origins.get('build_identity') == build)
            origin_bytes = json.dumps(origins.get('module_origins', {}), sort_keys=True).encode()
            result = {'mode': spec['mode'], 'source_path': spec['path'],
                'arguments': spec.get('arguments'), 'calls': spec.get('calls'),
                'exit_code': code, 'seconds': time.perf_counter() - began,
                'timeout_seconds': spec.get('timeout_seconds', 240),
                'stdout': captured_text(stdout), 'stderr': captured_text(stderr),
                'source': digest(repository / spec['path']), 'installed_origins_verified': valid,
                'loaded_module_count': origins.get('loaded_module_count', 0),
                'module_origins_sha256': sha256(origin_bytes).hexdigest(),
                'build_identity': origins.get('build_identity'),
                'origin_violations': origins.get('origin_violations', []),
                'client_runs': origins.get('client_runs', {})}
            return result, stdout, stderr

        def run(spec: dict) -> dict:
            name = spec.get('example', Path(spec['path']).name)
            execution, stdout, stderr = execute(spec, name)
            executions = [execution]
            checks = {'installed_origins_verified': execution['installed_origins_verified']}
            scope_kind = 'successful_example_route'
            if name == 'notebook_tasks.py':
                scope_kind = 'seven_controlled_complete_application_goals_and_primitive_entrances'
                for profile in spec.get('supplemental_profiles', ()):
                    supplemental, _, _ = execute(profile, name + '.' + profile['role'])
                    executions.append(supplemental)
                    checks['full_goal_' + profile['role']] = (supplemental['exit_code'] == 0
                        and supplemental['installed_origins_verified'])
            if name == 'cbr_sors_restoration.py':
                scope_kind = 'expected_source_refusal_and_successful_numerical_routes'
                checks['expected_source_admission_refusal'] = (execution['exit_code'] != 0
                    and execution['exit_code'] != 124 and "code='sors.source_validation_failed'" in stderr
                    and not (root / 'sors-output').exists())
                strict = {'path': 'tests/cbr_sors_restoration/test_staged_route.py', 'mode': 'calls',
                    'calls': [{'function': 'test_sdk_executes_strict_kernel_with_actual_named_command_contracts'},
                        {'function': 'test_sdk_uses_standard_operation_for_crosswalk_and_product_commands'}]}
                supplemental, _, _ = execute(strict, name + '.numerical')
                executions.append(supplemental)
                checks['strict_kernel_and_crosswalk_product_routes'] = (supplemental['exit_code'] == 0
                    and supplemental['installed_origins_verified'])
            else:
                checks['successful_exit'] = execution['exit_code'] == 0
            if name == 'frg_cleanup_example.py' and checks.get('successful_exit'):
                preview = json.loads(stdout.splitlines()[0])
                applied = dict(spec, arguments=[*spec['arguments'], '--apply-digest', preview['digest']])
                second, _, _ = execute(applied, name + '.applied')
                executions.append(second)
                checks['exact_reviewed_move_applied'] = (second['exit_code'] == 0
                    and second['installed_origins_verified']
                    and not (root / 'maintenance/observed.txt').exists()
                    and (root / 'maintenance/renamed.txt').read_bytes() == b'Exact owned maintenance fixture.')
            if name in ('ioapi_write_excel_example.py', 'pandas_write_excel_example.py') and checks.get('successful_exit'):
                from openpyxl import load_workbook
                book = load_workbook(spec['arguments'][-1], read_only=True, data_only=True)
                try:
                    checks['exact_written_cells'] = tuple(book.active.values) == (
                        ('A', 'B'), (1, 'one'), (2, 'two'), (3, 'three'))
                finally:
                    book.close()
            if name == 'rosstat_kep2_offline.py' and checks.get('successful_exit'):
                summary = ast.literal_eval(stdout.strip().splitlines()[-1])
                checks['source_bytes_and_nonempty_scientific_outputs'] = (summary['source_sha256']
                    == digest(supplied['kep2.xlsx'])['sha256'] and summary['selected_values'] > 0
                    and summary['monthly_values'] > 0)
            return {'example': 'examples/' + name, 'scope': spec['scope'], 'scope_kind': scope_kind,
                'status': 'passed' if all(checks.values()) else 'failed', 'checks': checks,
                'example_source': digest(repository / 'examples' / name), 'executions': executions}

        with ThreadPoolExecutor(max_workers=2) as pool:
            cases = list(pool.map(run, specifications))
        client_runs = {task: row for item in cases for case in item['executions']
                       for task, row in case['client_runs'].items()}
        observed = {Path(item['example']).name for item in cases}
        catalog = {path.name for path in (repository / 'examples').glob('*.py')}
        missing, extra = sorted(catalog - observed), sorted(observed - catalog)
        parent_modules = check_origins(runtime)
        artifacts = {path.relative_to(root).as_posix(): digest(path)
            for path in root.rglob('*') if path.is_file() and not path.name.endswith('.modules.json')}
        return {'schema': 'stratbox.installed-example-qualification/1',
            'client_runs': client_runs,
            'status': 'passed' if set(client_runs) == TASK_IDS and not missing and not extra and all(
                case['status'] == 'passed' for case in cases) else 'failed',
            'started_at': started, 'finished_at': datetime.now(timezone.utc).isoformat(),
            'package_version': stratbox.__version__, 'build_identity': build,
            'runtime_root': str(runtime), 'repository_root': str(repository),
            'catalog_examples': len(catalog), 'cases': cases, 'missing_examples': missing,
            'unexpected_examples': extra, 'fixture_modules_verified': parent_modules,
            'fixture_stdout': captured_text(parent_stdout.getvalue()),
            'fixture_stderr': captured_text(parent_stderr.getvalue()),
            'fixture_bytes': {name: digest(path) for name, path in supplied.items()},
            'artifact_bytes': artifacts,
            'limitations': ['All inputs are explicit offline synthetic fixtures; no live publisher qualification is claimed.',
                'The SORS CLI source entrance is qualified only for refusal of the incomplete bundle. Its full publication-source success path needs a complete real source fixture.',
                'The successful SORS strict kernel begins after publisher admission; the crosswalk/product route uses a separately retained strict numerical context.',
                'Selective collector examples run their actual exported functions through exact offline integration fixtures rather than inventing CLI provider configuration.']}


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('installed_root', type=Path)
    parser.add_argument('repository', type=Path)
    parser.add_argument('--notebooks', type=Path)
    parser.add_argument('--record', type=Path)
    args = parser.parse_args()
    try:
        report = qualify(args.installed_root, args.repository, notebooks=args.notebooks, record=args.record)
    except Exception as error:
        report = {'schema': 'stratbox.installed-example-qualification/1', 'status': 'failed',
            'error_type': type(error).__name__, 'error': str(error), 'traceback': traceback.format_exc()}
    print(json.dumps(report, indent=2, sort_keys=True))
    return 0 if report['status'] == 'passed' else 1


if __name__ == '__main__':
    raise SystemExit(main())
