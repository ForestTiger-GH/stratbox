"""Task composition preserves exact product and inventory authorities."""

from concurrent.futures import TimeoutError
from threading import Event

import pytest

from stratbox.sdk.analytical import AnalyticalWorkspace
from stratbox.sdk.analytical import frank_directory
from stratbox.sdk.analytical import workspace as workspace_module
from stratbox.shared.data.materials.carriers import Material


def _workspace(tmp_path):
    return AnalyticalWorkspace(tmp_path / 'state', output_root=tmp_path / 'output', parallelism=2)


def _book(context, key, *, role='result'):
    name = f'{key}.bin'
    context.require_product(key, name, role=role)
    context.materialize(Material(key.encode()), name, product_key=key)


def test_partial_inventory_and_missing_product_have_different_outcomes(monkeypatch, tmp_path):
    def route(context, *, fail):
        context.allow_partial = True
        context.expect('issues', ('a', 'b'), source='explicit')
        context.record('a', group='issues')
        context.record('b', group='issues', status='processed' if fail else 'missing')
        _book(context, 'delivered')
        if fail:
            context.require_product('second', 'second.bin')
            context.fail_product('second', diagnostic='render_failed')

    monkeypatch.setattr(frank_directory, 'run', route)
    workspace = _workspace(tmp_path)
    partial = workspace.run('frank_rg', fail=False)
    assert partial.manifest['outcome'] == {'execution': 'partial', 'coverage': 'partial'}
    assert partial.downloads()[0].read_bytes() == b'delivered'
    failed = workspace.run('frank_rg', fail=True)
    assert failed.manifest['outcome'] == {'execution': 'failed', 'coverage': 'complete'}
    assert failed.manifest['coverage']['groups']['issues']['processed'] == 2
    assert {item['delivery'] for item in failed.manifest['products']} == {'failed', 'confirmed'}


def test_async_cancellation_preserves_confirmations_and_closed_inventory(monkeypatch, tmp_path):
    entered, finish = Event(), Event()

    def route(context):
        context.expect('issues', ('a', 'b'), source='explicit')
        _book(context, 'confirmed')
        entered.set()
        assert finish.wait(20)
        with context.phase('calculation'):
            pytest.fail('A cancelled task reached a new action boundary.')

    monkeypatch.setattr(frank_directory, 'run', route)
    workspace = _workspace(tmp_path)
    handle = workspace.submit('frank_rg')
    try:
        assert entered.wait(30)
        live = handle.progress()
        assert live.run_id == handle.run_id
        assert live.coverage['issues']['expected'] == 2
        assert live.phases['delivery']['products'] == {'confirmed': 1}
        assert live.logical['settled'] > 0
        with pytest.raises(TimeoutError):
            handle.result(timeout=0)
        assert handle.cancel()
        assert handle.progress().cancel_requested
    finally:
        finish.set()
    result = handle.result(timeout=30)
    assert result.outcome == 'cancelled'
    assert result.downloads()[0].read_bytes() == b'confirmed'
    final = handle.progress()
    assert final.outcome == result.manifest['outcome']
    assert final.coverage == result.manifest['coverage']['groups']
    assert final.coverage['issues']['not_attempted'] == 2
    assert final.physical['invocations_finished'] == result.manifest['physical_work']['service']['invocations_finished']


def test_reopen_checks_product_bytes_and_never_promotes_a_report(monkeypatch, tmp_path):
    def route(context):
        _book(context, 'primary')
        _book(context, 'report', role='report')
    monkeypatch.setattr(frank_directory, 'run', route)
    workspace = _workspace(tmp_path)
    result = workspace.run('frank_rg')
    run_id = result.manifest['task']['run_id']
    assert workspace.open_result('frank_rg', run_id).downloads() == result.downloads()
    result.downloads()[0].write_bytes(b'tamper!')
    reopened = workspace.open_result('frank_rg', run_id)
    assert reopened.outcome == 'failed'
    assert not reopened.downloads()
    assert [file.name for file in reopened.files(role='report')] == ['report.bin']


def test_manifest_publication_failure_has_terminal_handle_and_recoverable_result(monkeypatch, tmp_path):
    def route(context):
        context.expect('issues', ('a',), source='explicit')
        context.record('a', group='issues')
        _book(context, 'primary')
    monkeypatch.setattr(frank_directory, 'run', route)
    workspace = _workspace(tmp_path)
    original_write = workspace_module.write_json

    def fail_manifest(path, value):
        if path.name == 'manifest.json':
            raise OSError('manifest close failed')
        original_write(path, value)

    monkeypatch.setattr(workspace_module, 'write_json', fail_manifest)
    handle = workspace.submit('frank_rg')
    with pytest.raises(OSError, match='manifest close failed'):
        handle.result(timeout=30)
    assert handle.done()
    assert handle.progress().status == 'failed'
    monkeypatch.setattr(workspace_module, 'write_json', original_write)
    reopened = workspace.open_result('frank_rg', handle.run_id)
    assert reopened.outcome == 'succeeded'
    assert reopened.manifest_path.exists()
    assert reopened.downloads()[0].read_bytes() == b'primary'


def test_reopen_after_process_death_preserves_the_exact_delivery(tmp_path):
    import json
    from pathlib import Path
    import subprocess
    import sys

    child = r"""
import os
import sys
from pathlib import Path
from stratbox.sdk.analytical import AnalyticalWorkspace
from stratbox.sdk.analytical import frank_directory
from stratbox.sdk.analytical.execution.context import TaskContext
from stratbox.shared.data.materials.carriers import Material

def route(context):
    context.require_product('primary', 'primary.bin')
    context.materialize(Material(b'durable value'), 'primary.bin', product_key='primary')

original = TaskContext._product

def interrupt_after_delivery(context, product):
    if product['delivery'] == 'confirmed':
        os._exit(73)
    original(context, product)

frank_directory.run = route
TaskContext._product = interrupt_after_delivery
root = Path(sys.argv[1])
AnalyticalWorkspace(root / 'state', output_root=root / 'output', parallelism=1).run('frank_rg')
"""
    process = subprocess.run([sys.executable, '-c', child, str(tmp_path)], timeout=90)
    assert process.returncode == 73
    workspace = _workspace(tmp_path)
    run = next((tmp_path / 'state' / 'frank_rg' / 'runs').iterdir())
    before = json.loads(next((run / 'products').glob('*.json')).read_text())
    assert before['delivery'] == 'initiated'
    assert not (Path(tmp_path) / 'output' / 'frank_rg' / run.name / 'manifest.json').exists()
    recovered = workspace.open_result('frank_rg', run.name)
    [product] = recovered.manifest['products']
    assert product['delivery'] == 'confirmed'
    assert product['effect_id'] == before['effect_id']
    assert recovered.downloads()[0].read_bytes() == b'durable value'
    assert recovered.outcome == 'failed'  # The route did not finish its other obligations.


def test_logical_failure_after_confirmed_delivery_keeps_the_file(monkeypatch, tmp_path):
    def route(context):
        invoke = context.invoke

        def fail_after_physical_write(action, **arguments):
            with invoke(action, **arguments) as result:
                assert result.require().output('receipt').status == 'confirmed'
            raise RuntimeError('Logical result could not be collected')

        context.invoke = fail_after_physical_write
        _book(context, 'delivered')

    monkeypatch.setattr(frank_directory, 'run', route)
    workspace = _workspace(tmp_path)
    result = workspace.run('frank_rg')
    assert result.outcome == 'failed'
    assert result.manifest['products'][0]['delivery'] == 'confirmed'
    assert result.downloads()[0].read_bytes() == b'delivered'
    assert workspace.open_result('frank_rg', result.manifest['task']['run_id']).downloads() == result.downloads()
