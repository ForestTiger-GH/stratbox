"""Cold startup probes independent of publisher access and the running test catalog."""
import json
from pathlib import Path
import subprocess
import sys

import pytest

import stratbox
from stratbox.core.runtime import dependencies
from stratbox.sdk import notebook_requirements as kernel


def test_workbook_service_leaves_the_qualified_alignment_intact():
    from stratbox.domains.russia.cbr.common.service import declare
    from stratbox.domains.russia.cbr.series.funding.budget_all import BUDGET_ALL

    key = 'command.observations.align'
    assert declare(BUDGET_ALL).commands[key] == BUDGET_ALL.commands[key]


def test_fresh_catalog_and_offline_workspace(tmp_path):
    probe = """
import json, sys
sys.path.insert(0, sys.argv[1])
from stratbox.actions.catalog import catalog_snapshot
from stratbox.sdk import DataSpace
snapshot = catalog_snapshot()
assert 'cbr.funding.budget_all' in snapshot.domains.domains['cbr'].series
assert {'cbr', 'fns', 'minfin', 'rosstat', 'frank_rg'} <= snapshot.domains.domains.keys()
with DataSpace.open(sys.argv[2], mode='offline', network='offline', provider_discovery=False):
    assert catalog_snapshot() is snapshot
print(json.dumps(snapshot.identity))
"""
    identities = []
    for _ in range(2):
        result = subprocess.run(
            [sys.executable, '-I', '-c', probe, str(Path(stratbox.__file__).resolve().parents[1]),
             str(tmp_path / 'space')], text=True, capture_output=True, timeout=180)
        assert result.returncode == 0, result.stderr
        identities.append(json.loads(result.stdout.splitlines()[-1]))
    assert identities[0] and identities[0] == identities[1]


@pytest.mark.parametrize('task,missing', [
    ('escrow_history', {'xlsxwriter', 'olefile'}),
    ('industry_apk', {'xlsxwriter', 'olefile'}),
    ('banking_forms', {'xlsxwriter', 'dbfread'}),
])
def test_full_group_inventory_still_diagnoses_absent_distributions(monkeypatch, task, missing):
    original = dependencies.distribution

    def lookup(name):
        if name.lower() in missing:
            raise dependencies.PackageNotFoundError(name)
        return original(name)

    monkeypatch.setattr(dependencies, 'distribution', lookup)
    groups = kernel.installation_extras(task)
    rows = kernel.inspect_requirements(groups)
    assert {row.module for row in rows
            if row.module in missing and row.reason == 'missing_distribution'} == missing


@pytest.mark.parametrize('task,expected', [
    ('cbr_originals', set()), ('frank_rg', set()), ('kep2', {'openpyxl'}),
    ('escrow_history', {'numpy', 'pandas', 'openpyxl'}),
    ('industry_apk', {'numpy', 'pandas', 'openpyxl'}),
    ('banking_forms', {'numpy', 'pandas', 'openpyxl'}), ('dbf_csv', set()),
])
def test_local_runtime_admits_only_actual_modules(task, expected, monkeypatch):
    actual = dependencies.distribution

    def lookup(name):
        assert name.lower() not in {'olefile', 'xlrd', 'xlsxwriter', 'dbfread', 'rarfile'}
        return actual(name)

    monkeypatch.setattr(dependencies, 'distribution', lookup)
    options = {'format_preference': ('zip', 'dbf')} if task in {'dbf_csv', 'banking_forms'} else {}
    rows = kernel.inspect_task(task, local=True, options=options)
    assert {row.module for row in rows} == expected | {'packaging'}
    assert all(row.status == 'ready' and row.purpose for row in rows)
    assert [row.module for row in kernel.inspect_task(task, reopen=True)] == ['packaging']


def test_period_writer_required_and_independent_of_conditional_readers(monkeypatch):
    actual = dependencies.distribution

    def lookup(name):
        if name.lower() in {'olefile', 'xlrd', 'xlsxwriter', 'rarfile'}:
            raise dependencies.PackageNotFoundError(name)
        return actual(name)

    monkeypatch.setattr(dependencies, 'distribution', lookup)
    rows = kernel.inspect_task('regional_mart', local=True, profile='ru-core-escrow')
    assert {r.module for r in rows if r.status == 'failed'} == {'xlsxwriter'}
    assert {r.module for r in rows if r.status == 'optional'} == {'olefile', 'xlrd', 'rarfile'}
    assert 'http' not in {r.group for r in kernel.inspect_task('escrow_history', options={'records_only': True})}


def test_missing_openpyxl_is_still_fatal_for_the_workbook(monkeypatch):
    actual = dependencies.distribution

    def lookup(name):
        if name == 'openpyxl':
            raise dependencies.PackageNotFoundError(name)
        return actual(name)

    monkeypatch.setattr(dependencies, 'distribution', lookup)
    rows = kernel.inspect_task('escrow_history', local=True)
    assert [(r.module, r.reason) for r in rows if r.status == 'failed'] == [('openpyxl', 'missing_distribution')]


def test_quota_evidence_survives_without_raw_error_or_unknown_fields():
    from stratbox.sdk.notebook_diagnostics import failure_details
    context = dict(dimension='records', current=40, required=2, projected=42, limit=41)
    failure = dict(code='source_state.capacity_exhausted', message='sensitive', context=context)
    manifest = {'journal': {'source_state_failure': failure}, 'diagnostics': [failure]}
    line, = failure_details(manifest)
    assert 'sensitive' not in line and all(f'{key}={value}' in line for key, value in context.items())
    context['untrusted'] = 'sensitive'
    assert failure_details(manifest) == ('source_state.capacity_exhausted',)


def test_form_totals_distinguish_reused_subject_data_and_unattempted_work():
    from types import SimpleNamespace
    from stratbox.sdk.notebook_diagnostics import record_outcome
    from stratbox.sdk.notebook import publication_review
    issues = {'2026-04-01': {'status': 'processed', 'original': {'kind': 'technical'}},
              '2026-05-01': {'status': 'failed', 'diagnostics': ['archive.rar_provider_missing']},
              '2026-06-01': {'status': 'not_attempted'}}
    state = {}
    manifest = {'outcome': {'execution': 'partial', 'coverage': 'partial'},
                'metrics': {'forms': {'101': {'issues': issues}}}}
    record_outcome(state, SimpleNamespace(manifest=manifest))
    counts = state['STARTUP']['Публикации источника']
    for item in ('selected=3', 'reused=1', 'processed=1', 'failed=1', 'not_attempted=1'):
        assert item in counts
    assert '2026-05-01/form-0409101' in state['STARTUP']['Чтение архивов']
    lines = publication_review(manifest)
    assert '2026-05-01/form-0409101 | archive.rar_provider_missing' in lines
    assert not any('HTTP 403' in line for line in lines)


def test_regional_readers_wait_for_real_inputs(monkeypatch):
    from types import SimpleNamespace
    seen = {}

    def inspect(module, group, name, *, specifier, load):
        seen[module] = load
        return SimpleNamespace(installed='4.2', loaded=None)

    monkeypatch.setattr(kernel, 'inspect_extra', inspect)
    monkeypatch.setattr(kernel, 'rar_diagnostic', lambda: pytest.fail('unexpected extractor probe'))
    rows = kernel.inspect_task('regional_mart', local=True, profile='ru-core-escrow')
    assert {row.module for row in rows if row.status == 'deferred'} == {'xlrd', 'olefile', 'rarfile'}
    assert all(not seen[name] for name in ('xlrd', 'olefile', 'rarfile'))
    assert seen['xlsxwriter'] and seen['openpyxl']


def test_saved_http_summary_omits_host_names_and_resets_before_retry():
    from types import SimpleNamespace
    from stratbox.sdk.notebook_diagnostics import clear_outcome, record_outcome
    state = {}
    manifest = {'publisher_access': {'unused.example': {'forbidden': 3, 'skipped': 12}},
                'reused_from': 'previous'}
    record_outcome(state, SimpleNamespace(manifest=manifest))
    saved = state['STARTUP']['Доступ к публикациям']
    assert 'HTTP 403 = 3' in saved and 'без отправки = 12' in saved
    assert 'сохранённый' in saved and 'unused.example' not in saved
    clear_outcome(state['STARTUP'])
    assert not state['STARTUP']
