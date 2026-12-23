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
    from stratbox.domains.cbr.common.service import declare
    from stratbox.domains.cbr.series.funding.budget_all import BUDGET_ALL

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
