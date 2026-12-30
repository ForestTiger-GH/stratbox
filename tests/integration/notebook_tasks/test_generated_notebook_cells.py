"""Exercise the shared notebook cells through the generated client."""

from hashlib import sha256
import json
from pathlib import Path
import sys
from types import ModuleType, SimpleNamespace
from unittest.mock import Mock, call

import pytest

from scripts.build_analytical_notebooks import build
from stratbox.sdk.analytical import AnalyticalWorkspace, frank_directory
from stratbox.sdk.analytical.results import AnalyticalResult
from stratbox.shared.data.materials.carriers import Material

from stratbox.sdk.notebook_output import present_result


RUN_ID = '20261211T180000Z-0123456789ab'


@pytest.fixture(autouse=True)
def source_checkout(monkeypatch):
    monkeypatch.setenv("STRATBOX_DEVELOPMENT", "1")


@pytest.fixture(scope='module')
def cells(tmp_path_factory):
    notebook, *_ = build(tmp_path_factory.mktemp('notebook-cells'), revision='a' * 40)
    code = [cell for cell in json.loads(notebook.read_text(encoding='utf-8'))['cells']
            if cell['cell_type'] == 'code']
    return {name: compile(''.join(cell['source']), cell['id'], 'exec')
            for name, cell in zip(('settings', 'install', 'workspace', 'run', 'results', 'diagnostics'), code, strict=True)}


@pytest.fixture
def runtime(cells, tmp_path, monkeypatch):
    namespace = {}
    exec(cells['settings'], namespace)
    expected = AnalyticalResult(tmp_path, {'task': {'run_id': RUN_ID}})
    handle = Mock(run_id=RUN_ID)
    handle.result.return_value = expected
    workspace = Mock()
    workspace.routes.entries = ()
    workspace.submit.return_value = handle
    workspace.run.return_value = expected
    from stratbox.sdk import notebook, notebook_tasks
    namespace.update(DATA_ROOT=tmp_path / 'root', KEEP_OPEN=True, display_analytical_progress=Mock())
    monkeypatch.setattr(notebook_tasks.DataSpace, 'open', lambda *args, **kwargs: workspace)
    monkeypatch.setattr(notebook, 'display_analytical_progress', namespace['display_analytical_progress'])
    workspace.incoming.return_value = tmp_path
    exec(cells['install'], namespace)
    exec(cells['workspace'], namespace)
    return namespace, workspace, handle, expected


@pytest.mark.parametrize('detail', ['compact', 'standard', 'detailed'])
def test_progress_options_reach_sdk_before_result(cells, runtime, detail, capsys):
    namespace, workspace, handle, expected = runtime

    before_display = []
    progress = namespace['display_analytical_progress']
    progress.side_effect = lambda *args, **kwargs: before_display.append(capsys.readouterr().out)
    namespace.update(PROGRESS_DETAIL=detail, PROGRESS_POLL_SECONDS=0.125)
    exec(cells['run'], namespace)
    progress.assert_called_once_with(handle, detail=detail, poll_interval=0.125)
    assert RUN_ID in before_display[0]
    workspace.prepare.assert_called_once_with(namespace['TASK'], **namespace['OPTIONS'])
    workspace.preflight.assert_called_once_with(workspace.prepare.return_value)
    workspace.submit.assert_called_once_with(workspace.prepare.return_value)
    workspace.run.assert_not_called()
    assert namespace['result'] is expected


@pytest.mark.parametrize(('setting', 'value'), [
    ('PROGRESS_DETAIL', 'unsupported'), ('PROGRESS_DETAIL', ['standard']),
    ('PROGRESS_POLL_SECONDS', 0), ('PROGRESS_POLL_SECONDS', -1),
    ('PROGRESS_POLL_SECONDS', float('nan')), ('PROGRESS_POLL_SECONDS', float('inf')),
    ('PROGRESS_POLL_SECONDS', True), ('PROGRESS_POLL_SECONDS', '1'),
])
def test_invalid_progress_is_rejected_before_submission(cells, runtime, setting, value):
    namespace, workspace, _, _ = runtime
    namespace[setting] = value
    with pytest.raises(ValueError, match=setting):
        exec(cells['run'], namespace)
    workspace.submit.assert_not_called()
    workspace.run.assert_not_called()
    assert namespace['result'] is None


def test_disabled_progress_returns_the_synchronous_sdk_result(cells, runtime):
    namespace, workspace, _, expected = runtime
    namespace.update(SHOW_PROGRESS=False, PROGRESS_DETAIL='ignored', PROGRESS_POLL_SECONDS=0)
    exec(cells['run'], namespace)
    workspace.prepare.assert_called_once_with(namespace['TASK'], **namespace['OPTIONS'])
    workspace.preflight.assert_called_once_with(workspace.prepare.return_value)
    workspace.run.assert_called_once_with(workspace.prepare.return_value)
    workspace.submit.assert_not_called()
    namespace['display_analytical_progress'].assert_not_called()
    assert namespace['result'] is expected


def test_active_handle_blocks_another_action_without_resetting_state(cells, runtime):
    namespace, workspace, handle, expected = runtime
    handle.done.return_value = False
    namespace.update(task_handle=handle, result=expected, OPEN_RUN_ID=RUN_ID)
    with pytest.raises(RuntimeError, match='still closing'):
        exec(cells['run'], namespace)
    assert namespace['task_handle'] is handle
    assert namespace['result'] is expected
    workspace.run.assert_not_called()
    workspace.submit.assert_not_called()
    workspace.open_result.assert_not_called()


@pytest.mark.parametrize('task_fails', [False, True])
def test_progress_failure_preserves_sdk_result_or_exception(cells, runtime, task_fails):
    namespace, workspace, handle, expected = runtime
    namespace['display_analytical_progress'].side_effect = TypeError('display unavailable')
    if task_fails:
        failure = OSError('controlled task failure')
        handle.result.side_effect = failure
        with pytest.raises(OSError) as exc:
            exec(cells['run'], namespace)
        assert exc.value is failure
        assert namespace['result'] is None
    else:
        exec(cells['run'], namespace)
        assert namespace['result'] is expected
    workspace.submit.assert_called_once()
    handle.cancel.assert_not_called()
    handle.result.assert_called_once_with()


@pytest.mark.parametrize('interrupt_again', [False, True])
def test_cancel_keeps_one_run_and_preserves_handle_for_retrieval(cells, runtime, interrupt_again):
    namespace, workspace, handle, expected = runtime
    progress = namespace['display_analytical_progress']
    progress.side_effect = [KeyboardInterrupt, KeyboardInterrupt if interrupt_again else None]
    namespace.update(PROGRESS_DETAIL='detailed', PROGRESS_POLL_SECONDS=0.25)
    if interrupt_again:
        with pytest.raises(KeyboardInterrupt):
            exec(cells['run'], namespace)
        assert namespace['result'] is None
        assert namespace['task_handle'].result() is expected
    else:
        exec(cells['run'], namespace)
        assert namespace['result'] is expected
    assert namespace['task_handle'] is handle
    assert progress.call_args_list == [call(handle, detail='detailed', poll_interval=0.25)] * 2
    handle.cancel.assert_called_once_with()
    workspace.submit.assert_called_once()
    workspace.run.assert_not_called()
    workspace.open_result.assert_not_called()


def test_failed_workspace_setup_clears_previous_ready_flag(cells, runtime, capsys):
    namespace, _, _, _ = runtime
    namespace.update(INSTALL_VERIFIED=False, WORKSPACE_READY=False, result=None)
    exec(cells['workspace'], namespace)
    exec(cells['run'], namespace)
    exec(cells['results'], namespace)
    assert 'Skipped.' in capsys.readouterr().out
    assert namespace['result'] is None and not namespace['WORKSPACE_READY']


def _manifest(*, execution='partial', coverage='partial', **fields):
    return {
        'schema_version': 3,
        'task': {'name': 'cbr_escrow', 'run_id': RUN_ID},
        'outcome': {'execution': execution, 'coverage': coverage},
        'coverage': {'groups': {}}, 'products': [], 'artifacts': [], **fields,
    }


def _artifact(path, role, *, required=True):
    data = b'Verified product bytes'
    path.write_bytes(data)
    return {'name': path.name, 'product_key': path.stem, 'role': role, 'required': required,
            'delivery': 'confirmed', 'size': len(data), 'sha256': sha256(data).hexdigest()}


def _show_results(cells, result, *, in_colab=False, auto_download=True):
    present_result({'result': result, 'Path': Path, 'IN_COLAB': in_colab,
                           'AUTO_DOWNLOAD': auto_download})


@pytest.mark.parametrize('have_workbook', [False, True])
def test_results_verify_once_and_download_only_available_products(
        cells, tmp_path, monkeypatch, capsys, have_workbook):
    broken, report = tmp_path / 'primary.zip', tmp_path / 'report.json'
    products = [_artifact(broken, 'result'), _artifact(report, 'report', required=False)]
    broken.write_bytes(b'Corrupted after delivery')
    workbook = tmp_path / 'fallback.xlsx'
    if have_workbook:
        products.append(_artifact(workbook, 'workbook'))
    result = AnalyticalResult(tmp_path, _manifest(products=products, artifacts=products))
    presentation = Mock(return_value=result.presentation())
    monkeypatch.setattr(AnalyticalResult, 'presentation', presentation)

    before_download = []

    def download(path):
        before_download.append(capsys.readouterr().out)
        raise OSError('controlled browser failure')

    colab = ModuleType('google.colab')
    colab.files = SimpleNamespace(download=Mock(side_effect=download))
    monkeypatch.setitem(sys.modules, 'google.colab', colab)
    _show_results(cells, result, in_colab=True)
    presentation.assert_called_once_with()
    output = capsys.readouterr().out
    if have_workbook:
        colab.files.download.assert_called_once_with(str(workbook))
        observed, = before_download
        assert 'Coverage or execution is limited' in observed
        assert RUN_ID in observed
        assert 'primary.zip | result | unavailable' in observed
        assert str(broken) not in observed
        assert str(report) in observed
        assert 'Browser download failed (OSError)' in output and RUN_ID in output
        assert str(workbook) in output
    else:
        colab.files.download.assert_not_called()
        assert 'primary.zip | result | unavailable' in output
        assert str(broken) not in output
        assert str(report) in output
    assert products[0]['delivery'] == 'confirmed'

    monkeypatch.chdir(tmp_path)
    ipython_display = ModuleType('IPython.display')
    ipython_display.FileLink = lambda value: value
    ipython_display.display = Mock()
    monkeypatch.setitem(sys.modules, 'IPython.display', ipython_display)
    presentation.reset_mock()
    _show_results(cells, result)
    presentation.assert_called_once_with()
    expected_paths = [workbook.name] if have_workbook else []
    assert ipython_display.display.call_args_list == [
        call(path) for path in [*expected_paths, report.name, result.manifest_path.name]
    ]


def test_recovered_manifest_keeps_output_paths_without_measurements(cells, tmp_path, capsys, monkeypatch):
    def route(context):
        context.require_product('workbook', 'recovered.xlsx', role='workbook')
        context.materialize(Material(b'Completed product'), 'recovered.xlsx', product_key='workbook',
                            role='workbook')

    monkeypatch.setattr(frank_directory, 'run', route)
    workspace = AnalyticalWorkspace(tmp_path / 'state', output_root=tmp_path / 'output',
                                    mode='offline', parallelism=1)
    original = workspace.run('frank_rg')
    original.manifest_path.unlink()
    run_id = original.manifest['task']['run_id']
    result = workspace.open_result('frank_rg', run_id)
    assert 'timing' not in result.manifest
    workbook, = result.downloads()

    _show_results(cells, result, in_colab=True, auto_download=False)
    output = capsys.readouterr().out
    assert run_id in output
    assert 'analytical.interrupted' in output
    assert 'Run time before manifest publication: unavailable' in output
    assert str(workbook) in output
    assert str(result.manifest_path) in output


def test_results_report_zero_and_missing_measurements_independently(cells, tmp_path, capsys):
    manifest = _manifest(
        timing={'total_seconds': 0, 'discovery_seconds': 0, 'extraction_seconds': None,
                'worker_time': {'seconds_by_phase': {'extraction': 2.5},
                                'completed_by_phase': {'extraction': 4}}},
        metrics={'elapsed_seconds': 99},
        parallelism={'configured_workers': 8, 'peak_active_workers': 0, 'peak_active_downloads': 0,
                     'peak_streaming_downloads': 2, 'http_measurement_scope': 'transport_lifetime'},
        progress_work={'logical': {'total_status': 'exact', 'known': 0, 'settled': 0,
                                   'succeeded': 0, 'failed': 0, 'partial': 0, 'cancelled': 0,
                                   'unknown': 0, 'blocked': 0, 'skipped': 0},
                       'physical': {'scope': 'selected_group_producers', 'cache_hits': 0,
                                    'joined_consumers': 1, 'invocations_avoided': 2}},
        physical_work={'service': {'invocations_started': 4, 'invocations_finished': 4, 'backend_raised': 0}},
        resources={'values': {'peak_resident_bytes': 0, 'peak_working_bytes': None, 'peak_owned_bytes': 8},
                   'process_memory_before': {'peak_rss_bytes': 1024},
                   'process_memory_after': {'peak_rss_bytes': 1024},
                   'storage_before': {'physical': {'owner_accounted_bytes': 10, 'object_bytes': 8}},
                   'storage_after': {'physical': {'owner_accounted_bytes': 16}}},
        journal={'action_outcomes': {'succeeded': 1234}},
    )
    _show_results(cells, AnalyticalResult(tmp_path, manifest), in_colab=True, auto_download=False)
    output = capsys.readouterr().out
    assert 'Run time before manifest publication: 0 s' in output
    assert '99 s' not in output
    assert 'discovery=0 s' in output
    assert 'extraction=unavailable' in output
    assert 'extraction=2.5 s (4 completed)' in output
    assert 'peak_active_workers=0' in output
    assert 'peak_active_downloads=0' in output
    assert 'http_measurement_scope=transport_lifetime' in output
    assert 'total_status=exact' in output
    assert 'known=0' in output
    assert 'settled=0' in output
    assert 'invocations_started=4' in output
    assert 'backend_raised=0' in output
    assert 'selected_group_producers' in output
    assert 'cache_hits=0' in output
    assert 'succeeded=0' in output and 'succeeded=1234' not in output
    assert 'peak_resident_bytes=0 B, peak_working_bytes=unavailable' in output
    assert 'Process-lifetime RSS peak (may include earlier runs): before=1024 B, after=1024 B' in output
    assert 'owner_accounted_bytes | before=10 B | after=16 B | change=+6 B' in output
    assert 'object_bytes | before=8 B | after=unavailable | change=unavailable' in output

    del manifest['timing']['total_seconds']
    _show_results(cells, AnalyticalResult(tmp_path, manifest), in_colab=True, auto_download=False)
    assert 'Run time before manifest publication: 99 s' in capsys.readouterr().out


def test_results_match_fulfillment_by_complete_identity(cells, tmp_path, capsys):
    identity = {'run_id': 'route-run', 'scope_id': 'issue-scope', 'rule_id': 'issue-rule', 'phase': 'delivery',
                'basis_identity': 'official-basis', 'expectation_identity': 'requested-expectation'}
    wanted = {**identity, 'status': 'partial', 'coverage': {'counts': {'expected': 4, 'fulfilled': 1}},
              'admission': 'admitted', 'reason_code': 'selected_proof'}
    decoys = [{**wanted, key: 'other-' + value, 'reason_code': 'unrelated_proof'}
              for key, value in identity.items()]
    closed = {'source': 'explicit_requested_issues', 'required': True, 'closed': True, 'expected': 4,
              'known': 4, 'processed': 1, 'missing': 1, 'failed': 1, 'not_attempted': 1, 'remaining': 1}
    opened = {**closed, 'source': 'observed_index_window', 'required': False, 'closed': False,
              'expected': None, 'remaining': None, 'known': 7}
    manifest = _manifest(coverage='unknown')
    manifest['coverage'] = {
        'groups': {'requested': closed, 'observed': opened},
        'fulfillment': {
            'inventory_links': {'requested': list(identity.values()),
                                'observed': [*list(identity.values())[:-1], 'not-on-page']},
            'records': [wanted, *decoys],
        },
    }
    _show_results(cells, AnalyticalResult(tmp_path, manifest), in_colab=True, auto_download=False)
    output = capsys.readouterr().out
    assert 'Coverage: unknown' in output
    requested, = (line for line in output.splitlines() if line.startswith('requested | '))
    observed, = (line for line in output.splitlines() if line.startswith('observed | '))
    assert 'source=explicit_requested_issues, required=True | expected=4, remaining=1' in requested
    assert 'processed=1, missing=1, failed=1, not_attempted=1' in requested
    assert 'source=observed_index_window, required=False | known=7 (open inventory, total unknown)' in observed
    assert 'expected=' not in observed and 'remaining=' not in observed
    assert 'selected_proof' in output and 'unrelated_proof' not in output
    assert 'linked record unavailable in this page' in output
    assert 'issue-rule' in output and 'admitted' in output


def test_temporary_download_can_select_a_managed_folder_subset(cells, tmp_path):
    from zipfile import ZipFile

    from stratbox.sdk import DataSpace
    from stratbox.sdk.space.results.receipts import receipt

    namespace = {}
    exec(cells['settings'], namespace)
    with DataSpace.open(tmp_path / 'data', create=True, mode='offline') as workspace:
        refs = workspace.publish_product('cbr.escrow.history', 'test', {'a.csv': b'a', 'b.csv': b'b'})
        result = receipt(workspace, 'escrow_history', refs,
                         manifest={'outcome': {'execution': 'succeeded', 'coverage': 'complete'}})
        namespace.update(workspace=workspace, result=result, IN_COLAB=False)
        present_result(namespace)
        assert 'download' not in namespace
        namespace['DOWNLOAD_ZIP'] = True
        present_result(namespace)
        full = namespace['download'].path
        with ZipFile(full) as bundle:
            assert bundle.namelist() == ['a.csv', 'b.csv']
        namespace.update(ZIP_FOLDER='wiki', ZIP_MEMBER_IDS=[refs[0].relative_path])
        present_result(namespace)
        assert not full.exists()
        selected = namespace['download'].path
        try:
            with ZipFile(selected) as bundle:
                name, = bundle.namelist()
                assert name == refs[0].relative_path.removeprefix('wiki/')
                assert bundle.read(name) == workspace.read(refs[0])
        finally:
            namespace['download_session'].close()
        assert not selected.exists()
        assert workspace.store.list() == refs


@pytest.mark.parametrize("policy", ["auto", "offline", "routed_only"])
def test_forwarded_file_never_provisions_managed_kernel(cells, tmp_path, monkeypatch, policy):
    from importlib import metadata
    import subprocess

    monkeypatch.chdir(tmp_path)
    monkeypatch.delenv("STRATBOX_DEVELOPMENT")
    monkeypatch.setenv("STRATBOX_HOST_POLICY", policy)
    monkeypatch.setenv("COLAB_RELEASE_TAG", "test")
    monkeypatch.setitem(sys.modules, "google.colab._kernel", ModuleType("google.colab._kernel"))
    monkeypatch.setattr(metadata, "distribution", Mock(side_effect=metadata.PackageNotFoundError))
    install = Mock(side_effect=AssertionError("unexpected installer"))
    monkeypatch.setattr(subprocess, "run", install)
    ns = {"result": object(), "run_id": "old"}
    exec(cells["settings"], ns)
    with pytest.raises(RuntimeError, match="Colab"):
        exec(cells["install"], ns)
    assert ns["client"] is ns["result"] is ns["run_id"] is None
    assert not ns["INSTALL_VERIFIED"] and not ns["WORKSPACE_READY"]
    assert not list(tmp_path.iterdir())
    install.assert_not_called()


@pytest.mark.parametrize('discover', [False, True])
def test_preflight_only_never_executes_or_offers_stale_results(cells, runtime, capsys, discover):
    namespace, workspace, _, previous = runtime
    namespace.update(PREFLIGHT_ONLY=True, DISCOVER=discover, result=previous, DOWNLOAD_ZIP=True)
    exec(cells['workspace'], namespace)
    workspace.preflight.return_value.summary.return_value = {'reuse': 3, 'missing': 1}
    exec(cells['run'], namespace)
    exec(cells['results'], namespace)
    assert namespace['result'] is None
    workspace.preflight.assert_called_once_with(workspace.prepare.return_value,
                                                **({'discover': True} if discover else {}))
    workspace.submit.assert_not_called()
    workspace.run.assert_not_called()
    workspace.export_zip.assert_not_called()
    assert "'missing': 1" in capsys.readouterr().out


def test_jupyter_requires_trusted_source_before_network(cells, tmp_path, monkeypatch):
    import subprocess
    from urllib import request

    monkeypatch.delenv("STRATBOX_DEVELOPMENT")
    monkeypatch.chdir(tmp_path)
    monkeypatch.setattr(subprocess, "run", Mock(side_effect=AssertionError("unexpected installer")))
    monkeypatch.setattr(request, "urlopen", Mock(side_effect=AssertionError("unexpected network")))
    ns = {}
    exec(cells["settings"], ns)
    ns.update(IN_COLAB=False)
    with pytest.raises(RuntimeError, match="STRATBOX_GIT_CORE"):
        exec(cells["install"], ns)
    assert not ns["INSTALL_VERIFIED"] and ns["client"] is None
    assert not list(tmp_path.iterdir())


def test_denied_collection_and_local_pause_are_reported_separately(cells, tmp_path, capsys):
    traffic = dict(forbidden=4, responses=5, origin_suspended=193)
    metrics = dict(publication_status='eligible', processed_publications=1,
                   failed_publications=196, reused_publications=0, exported_dbf_members=3)
    manifest = _manifest(parallelism={'http_traffic': traffic}, metrics=metrics)
    result = AnalyticalResult(tmp_path, manifest)
    _show_results(cells, result)
    output = capsys.readouterr().out
    assert 'HTTP 403: 4 denied responses out of 5 responses' in output
    assert 'Not sent after repeated denials: 193' in output
    assert 'verified CSV pairs: 3' in output


def test_regional_exclusion_shows_even_after_many_warnings():
    from stratbox.sdk.notebook import publication_review
    rejection = {'target': 'cbr.project_finance.escrow', 'issue': '2020-01-01',
                 'name': '01012020.xlsx', 'code': 'cbr.escrow_table_unresolved'}
    manifest = dict(warnings=['another warning'] * 25, rejected=[rejection], metrics={
        'acquisition': {'denied_targets': ['a', 'b'], 'folders': ['originals/source']}})
    summary = '\n'.join(publication_review(manifest))
    assert 'HTTP 403 affected 2 regional sources' in summary
    assert '2020-01-01 | 01012020.xlsx | cbr.escrow_table_unresolved' in summary
    assert 'originals/source' in summary


def test_publisher_totals_are_reported_once_and_skips_stay_distinct():
    from stratbox.sdk.notebook import publication_review
    manifest = {'publisher_access': {'www.cbr.ru': {'forbidden': 5, 'skipped': 185}},
                'parallelism': {'http_traffic': {'forbidden': 5, 'responses': 13, 'origin_suspended': 185}},
                'metrics': {'acquisition': {'denied_targets': ['one'], 'paused_targets': ['two']}}}
    summary = '\n'.join(publication_review(manifest))
    assert summary.count('HTTP 403') == 1
    assert '5 denied responses' in summary and '185 requests' in summary


def test_failed_cell_raises_only_after_printing_diagnostics(cells, tmp_path, runtime, capsys):
    namespace, workspace, _, _ = runtime
    manifest = _manifest(execution='failed', coverage='none', publisher_access={
        'www.cbr.ru': dict(forbidden=5, skipped=151, suspended=True,
                           last_media='text/html', last_body_bytes=712)})
    result = AnalyticalResult(tmp_path, manifest)
    workspace.run.return_value = result
    namespace.update(SHOW_PROGRESS=False, RAISE_ON_FAILURE=True, AUTO_DOWNLOAD=False, DOWNLOAD_ZIP=True)
    exec(cells['workspace'], namespace)
    exec(cells['run'], namespace)
    assert namespace['result'] is result
    assert 'STRATBOX FAILED' in capsys.readouterr().out
    with pytest.raises(RuntimeError, match=RUN_ID):
        exec(cells['results'], namespace)
    output = capsys.readouterr().out
    assert 'Run manifest:' in output and '5 denied responses' in output and '151 requests' in output
    workspace.export_zip.assert_not_called()


def test_notebook_root_override_does_not_create_files(cells, tmp_path, monkeypatch):
    root = tmp_path / 'saved data'
    monkeypatch.setenv('STRATBOX_DATA_ROOT', str(root))
    namespace = {}
    exec(cells['settings'], namespace)
    assert namespace['DATA_ROOT'] is None and not root.exists()


@pytest.mark.parametrize("overrides", [{"OPEN_RUN_ID": "saved"},
                                      {"RESUME_PUBLICATION": True}, {"NETWORK": "offline"},
                                      {"RUN_MODE": "rebuild"}, {"RUN_MODE": "offline"},
                                      {"HTTP_POLICY": "routed_only"}])
def test_hosted_local_request_does_not_provision(cells, tmp_path, monkeypatch, overrides):
    from importlib import metadata, util
    import subprocess

    monkeypatch.delenv("STRATBOX_DEVELOPMENT")
    monkeypatch.setitem(sys.modules, "google.colab._kernel", ModuleType("google.colab._kernel"))
    monkeypatch.setenv("COLAB_RELEASE_TAG", "hosted")
    monkeypatch.setattr(metadata, "distribution", Mock(side_effect=metadata.PackageNotFoundError))
    monkeypatch.setattr(util, "find_spec", lambda name: None)
    installer = Mock(side_effect=AssertionError("unexpected installer"))
    monkeypatch.setattr(subprocess, "run", installer)
    ns = {}
    exec(cells['settings'], ns)
    ns.update(overrides)
    with pytest.raises(RuntimeError, match="Colab|публичная версия"):
        exec(cells['install'], ns)
    installer.assert_not_called()


def test_hosted_fetches_only_pinned_public_source_once(cells, tmp_path, monkeypatch):
    from io import BytesIO
    from urllib import request
    from zipfile import ZipFile

    monkeypatch.delenv("STRATBOX_DEVELOPMENT")
    ns = {}
    exec(cells["settings"], ns)
    ns["IN_COLAB"] = False
    with pytest.raises(RuntimeError, match="STRATBOX_GIT_CORE"):
        exec(cells["install"], ns)
    ns["IN_COLAB"] = True
    content = BytesIO()
    prefix = "stratbox-" + ns["REVISION"]
    with ZipFile(content, "w") as files:
        files.writestr(prefix + "/src/stratbox/sdk/notebook_source.py", "# sample")
        files.writestr(prefix + "/pyproject.toml", "[project]")
        files.writestr(prefix + "/LICENSE", "Original notice")
        files.writestr(prefix + "/docs/other", "unused")
    fetch = Mock(return_value=BytesIO(content.getvalue()))
    monkeypatch.setattr(request, "urlopen", fetch)
    for _ in range(2):
        root = ns["_hosted_source"](tmp_path)
        assert root == tmp_path / prefix and not (root / "docs").exists()
        assert (root / "pyproject.toml").is_file()
        assert (root / "LICENSE").read_bytes() == b"Original notice"
    fetch.assert_called_once()
    assert fetch.call_args.args[0].endswith("/zip/" + ns["REVISION"])
    (root / "src/stratbox/sdk/notebook_source.py").write_text("changed")
    with pytest.raises(RuntimeError, match="Colab"):
        ns["_hosted_source"](tmp_path)
    ns.pop("_STRATBOX_HOSTED_TREE")
    ns["NETWORK"] = "offline"
    with pytest.raises(RuntimeError, match="Colab"):
        ns["_hosted_source"](tmp_path)
    fetch.assert_called_once()
    ns["NETWORK"] = "cbr"
    fetch.return_value = BytesIO(content.getvalue())
    fresh = ns["_hosted_source"](tmp_path)
    assert fresh != root and ns["_hosted_source"](tmp_path) == fresh
    assert (fresh / "src/stratbox/sdk/notebook_source.py").read_text() == "# sample"
    assert (root / "src/stratbox/sdk/notebook_source.py").read_text() == "changed"
    assert fetch.call_count == 2


def test_changed_host_disposes_the_old_attempt(cells, runtime, monkeypatch):
    state, space, _, _ = runtime
    monkeypatch.setenv("STRATBOX_HOST_POLICY", "offline")
    with pytest.raises(RuntimeError, match="environment or task"):
        exec(cells["run"], state)
    assert not state["WORKSPACE_READY"] and state["result"] is None
    space.close.assert_called_once()


def test_provider_change_requires_a_new_workspace(cells, runtime):
    state, space, _, _ = runtime
    state["PROVIDERS"] = {}
    exec(cells["workspace"], state)
    state["PROVIDERS"]["http"] = None
    with pytest.raises(RuntimeError, match="Review"):
        exec(cells["run"], state)
    space.submit.assert_not_called()
    assert state["result"] is None and not state["WORKSPACE_READY"]


@pytest.mark.parametrize("condition, message", [
    ("duplicate", "ровно одна"),
    ("stale", "другая копия"),
    ("incomplete", "Неполный"),
    ("missing", "ровно одна"),
])
def test_jupyter_source_errors_precede_processing(cells, tmp_path, monkeypatch, condition, message):
    import subprocess

    home = tmp_path / "Рабочая папка"
    home.mkdir()
    monkeypatch.delenv("STRATBOX_DEVELOPMENT")
    monkeypatch.setenv("STRATBOX_HOME", str(home))
    if condition != "missing":
        project = home / "stratbox"
        package = project / "src/stratbox"
        (package / "sdk").mkdir(parents=True)
        (package / "__init__.py").write_text("raise AssertionError()", encoding="utf-8")
        (project / "pyproject.toml").write_text('[project]\nname = "stratbox"')
        if condition != "incomplete":
            (package / "sdk/notebook_source.py").touch()
        if condition == "duplicate":
            (home / ("stratbox-" + "a" * 40)).mkdir()
    mock = Mock(side_effect=AssertionError("unexpected installer"))
    monkeypatch.setattr(subprocess, "run", mock)
    ns = {}
    exec(cells["settings"], ns)
    ns.update(IN_COLAB=False)
    with pytest.raises(RuntimeError, match=message):
        exec(cells["install"], ns)
    mock.assert_not_called()
    assert ns["client"] is None and not ns["INSTALL_VERIFIED"] and ns["result"] is None


@pytest.mark.parametrize("layout,version", [
    ("sibling", None), ("copied", "0.2.1"), ("nested", "26.1221.1705"),
    ("sibling", "26.1221.1705"), ("checkout", None),
])
def test_cold_interpreter_uses_extracted_sources_and_real_binding(tmp_path, layout, version):
    import os
    from shutil import copytree, copyfile, ignore_patterns
    import subprocess
    import stratbox

    home = tmp_path / "Проекты с пробелами"
    src = Path(stratbox.__file__).resolve().parents[2]
    project = home / ("stratbox-" + "a" * 40)
    copytree(src / "src/stratbox", project / "src/stratbox", ignore=ignore_patterns("__pycache__"))
    copyfile(src / "pyproject.toml", project / "pyproject.toml")
    from shutil import rmtree
    # Both projects are initially independent, with no packaging metadata.
    for stem in ("unit-host", "unit-extra"):
        repo = home / ("stratbox-" + stem)
        package = repo / "src" / ("stratbox_" + stem.replace("-", "_"))
        package.mkdir(parents=True)
        (package / "__init__.py").write_text("answer = 42", encoding="utf-8")
        (repo / "src/json.py").write_text("raise AssertionError('leaked checkout')")
    package = home / "stratbox-unit-host/src/stratbox_unit_host"
    (package / "_stratbox_runtime.py").write_text(
        'from stratbox.extensions import install_location_resolver\n'
        'def create_providers(): raise AssertionError("no discovery needed")\n'
        'def resolve(request):\n'
        '    assert request.action == "run" and request.task\n'
        '    global reached\n'
        '    reached = True\n'
        '    raise RuntimeError("verified selector")\n'
        'def activate(): install_location_resolver(resolve)\n')
    for stem in ("unit-host", "unit-extra"):
        repo = home / ("stratbox-" + stem)
        package = repo / "src" / ("stratbox_" + stem.replace("-", "_"))
        if layout == "copied":
            copytree(package, project / "src" / package.name)
            rmtree(repo)
        elif layout == "nested":
            repo.rename(project / "src" / repo.name)
    shadow = tmp_path / "old"
    shadow.mkdir()
    if version:
        (shadow / "stratbox.py").write_text('raise AssertionError("stale import")')
        meta = shadow / ("stratbox-" + version + ".dist-info")
        meta.mkdir()
        (meta / "METADATA").write_text("Name: stratbox\nVersion: " + version + "\n")
    path = build(home / "notebooks", revision="a" * 40)[0]
    check = """
import json, sys, pathlib
sys.path.insert(0, sys.argv[1])
before = list(sys.path)
cells = [c for c in json.loads(pathlib.Path(sys.argv[2]).read_text(encoding="utf-8"))["cells"]
         if c["cell_type"] == "code"]
ns = {}
for run in range(2):
    exec("".join(cells[0]["source"]), ns)
    ns.update(IN_COLAB=False)
    try:
        exec("".join(cells[1]["source"]), ns)
    except RuntimeError as err:
        assert "STORAGE_CONNECTION_FAILED" in str(err) and "verified selector" not in str(err)
        assert sys.modules["stratbox_unit_host._stratbox_runtime"].reached
    else:
        raise AssertionError("selector not reached")
    import stratbox
    from stratbox.sdk.notebook_requirements import source_project
    assert pathlib.Path(stratbox.__file__).resolve().is_relative_to(pathlib.Path(sys.argv[3]))
    assert source_project() == pathlib.Path(sys.argv[3]) / "pyproject.toml"
    assert ns["client"] is None and not ns["INSTALL_VERIFIED"]
    assert sys.path == before
    if run == 0:
        assert 'stratbox_unit_extra' not in sys.modules
    import stratbox_unit_extra
    assert stratbox_unit_extra.answer == 42
    import stratbox_unit_host
    assert pathlib.Path(stratbox_unit_host.__file__).is_file()
"""
    env = {k: v for k, v in os.environ.items() if not k.startswith(("STRATBOX_", "COLAB_"))}
    env["STRATBOX_HOME"] = str(project if layout == "checkout" else home)
    subprocess.run([sys.executable, "-I", "-B", "-c", check, str(shadow), str(path), str(project)],
                   cwd=tmp_path, env=env, check=True, timeout=90)


def test_diagnostics_after_failed_bootstrap_do_not_reopen_settings(cells, tmp_path, monkeypatch, capsys):
    monkeypatch.delenv("STRATBOX_DEVELOPMENT")
    file = tmp_path / "only.env"
    file.write_text("OTHER=1\nGITLAB_PAT_TOKEN=opaque-marker\nGITLAB_PAT_TOKEN=again\n")
    file.chmod(0o600)
    ns = {}
    exec(cells["settings"], ns)
    ns.update(IN_COLAB=False, environ={"STRATBOX_SETTINGS_FILE": str(file)})
    with pytest.raises(RuntimeError, match="CONFIG_DUPLICATE_KEY.*3") as exc:
        exec(cells["install"], ns)
    file.unlink()
    ns["read_settings"] = Mock(side_effect=AssertionError("unexpected read"))
    exec(cells["diagnostics"], ns)
    output = capsys.readouterr().out
    assert "CONFIG_DUPLICATE_KEY" in output and "не проверено" in output
    assert "opaque-marker" not in output + str(exc.value)
    assert str(tmp_path) not in output and not ns["INSTALL_VERIFIED"]
    assert ns["client"] is None


@pytest.mark.parametrize("kernel", [True, False])
def test_all_permission_failures_before_read_or_git(cells, tmp_path, monkeypatch, capsys, kernel):
    import os
    import stat
    import subprocess
    from types import SimpleNamespace

    monkeypatch.delenv("STRATBOX_DEVELOPMENT")
    file = tmp_path / "keys/stratbox.env"
    file.parent.mkdir()
    file.write_bytes(b"GITLAB_PAT_TOKEN=opaque-marker\n")
    file.chmod(0o644)
    real = Path.lstat

    def metadata(path):
        if path in (file.parent, tmp_path):
            owner, mode = ((os.getuid(), 0o2755) if path == file.parent else (os.getuid() + 100, 0o2775))
            return SimpleNamespace(st_dev=1, st_ino=mode, st_uid=owner, st_gid=12, st_mode=stat.S_IFDIR | mode)
        return real(path)

    ns = {}
    exec(cells["settings"], ns)
    ns.update(IN_COLAB=False, environ=os.environ if kernel else {})
    with monkeypatch.context() as m:
        for name in tuple(os.environ):
            if name.startswith("STRATBOX_"):
                m.delenv(name)
        for name in ("google.colab", "google.colab._kernel"):
            m.delitem(sys.modules, name, raising=False)
        shell = SimpleNamespace(kernel=object())
        m.setitem(sys.modules, "IPython", SimpleNamespace(get_ipython=lambda: shell))
        m.setattr(Path, "home", lambda: tmp_path)
        m.setattr(Path, "lstat", metadata)
        m.setattr(os, "open", lambda *a, **k: pytest.fail("read before permission checks"))
        m.setattr(subprocess, "run", lambda *a, **k: pytest.fail("unexpected Git request"))
        expected = "CONFIG_FILE_PERMISSIONS.*0644" if kernel else "CONFIG_OWNER.*3"
        with pytest.raises(RuntimeError, match="Владельцы и права.*" + expected) as exc:
            exec(cells["install"], ns)
    file.unlink()
    exec(cells["diagnostics"], ns)
    output = capsys.readouterr().out
    assert ns["STARTUP"]["Блокирующих нарушений"] == ("1" if kernel else "3")
    for code in ("CONFIG_OWNER", "CONFIG_DIRECTORY_PERMISSIONS"):
        assert (code in output) == (not kernel)
    assert ("справочно" in output) == kernel
    for part in ("CONFIG_FILE_PERMISSIONS",
                 "уровня 2 (HOME)", "2755 · допустимо", "0644", "2775", "заблокировано", "не выполнялся"):
        assert part in output
    assert "opaque-marker" not in output + str(exc.value)
    assert str(tmp_path) not in output and ns["client"] is None


@pytest.mark.skipif(sys.platform == "win32", reason="POSIX kernel")
@pytest.mark.parametrize("bits", [0o600, 0o400])
def test_generated_binding_crosses_into_sdk_and_state(tmp_path, monkeypatch, bits):
    import os
    from scripts.build_analytical_notebooks import START
    from stratbox.sdk import launch_settings as sdk

    for name in tuple(os.environ):
        if name.startswith("STRATBOX_"):
            monkeypatch.delenv(name)
    for name in ("google.colab", "google.colab._kernel"):
        monkeypatch.delitem(sys.modules, name, raising=False)
    shell = SimpleNamespace(kernel=object())
    monkeypatch.setitem(sys.modules, "IPython", SimpleNamespace(get_ipython=lambda: shell))
    monkeypatch.setattr(Path, "home", lambda: tmp_path)
    monkeypatch.setattr(sdk, "_binding", None)
    monkeypatch.setattr(sdk, "_policy_path", lambda: tmp_path / "absent")
    tmp_path.chmod(0o2775)
    file = tmp_path / "keys/stratbox.env"
    file.parent.mkdir()
    file.parent.chmod(0o2755)
    file.write_bytes(b"GITLAB_PAT_TOKEN=opaque-marker\nSTRATBOX_GROUP=second\n")
    file.chmod(bits)
    ns = dict(environ=os.environ, Path=Path)
    exec(START.split("def _start():")[0], ns)
    ns["_policy_path"] = sdk._policy_path
    selected = ns["_notebook_settings"](os.environ, ns["STARTUP"])
    assert ns["_bootstrap_settings"](selected) == {"GITLAB_PAT_TOKEN": "opaque-marker"}
    assert "opaque-marker" not in repr(ns["STARTUP"])
    sdk.bind_settings(selected)
    assert sdk.read_settings(sdk.selected_settings(), {"GROUP"}) == {"GROUP": "second"}
    _, check = sdk.private_state_directory()
    check()
    file.chmod(0o644)
    with pytest.raises(sdk.LaunchError, match="CONFIG_CHANGED"):
        check()


def test_missing_project_addresses_after_successful_read(cells, tmp_path, monkeypatch, capsys):
    monkeypatch.delenv("STRATBOX_DEVELOPMENT")
    file = tmp_path / "only.env"
    file.write_bytes(b"GITLAB_PAT_TOKEN=opaque-marker\n")
    file.chmod(0o600)
    ns = {}
    exec(cells["settings"], ns)
    ns.update(IN_COLAB=False, environ={"STRATBOX_SETTINGS_FILE": str(file)})
    with pytest.raises(RuntimeError, match="CONFIG_MISSING_KEY.*STRATBOX_GIT_CORE.*STRATBOX_GIT_HOST"):
        exec(cells["install"], ns)
    assert ns["STARTUP"]["Этап"] == "Параметры Git"
    assert ns["STARTUP"]["Чтение файла"] == "прочитан"
    file.unlink()
    exec(cells["diagnostics"], ns)
    assert "opaque-marker" not in capsys.readouterr().out


def test_catalog_failure_survives_run_all_and_repeated_diagnostics(cells, runtime, monkeypatch, capsys):
    from stratbox.actions import catalog
    from stratbox.shared.errors import StratboxValueError

    state, space, _, old_result = runtime
    state.update(result=old_result, downloads=("stale",))
    broken = Mock(side_effect=StratboxValueError("domain.lifecycle_rule_scope", context={
        "reason": "stale_identity", "record_ref": "cbr.sample", "action_ref": "command.observations.align"}))
    with monkeypatch.context() as patch:
        patch.setattr(catalog, "catalog_snapshot", broken)
        with pytest.raises(StratboxValueError, match="domain.lifecycle_rule_scope"):
            exec(cells["workspace"], state)
        assert not state["WORKSPACE_READY"] and state["workspace"] is None
        assert state["result"] is None and not state.get("downloads")
        space.close.assert_called_once()
        saved = dict(state["STARTUP"])
        assert saved["Этап"] == "Каталог" and "stale_identity" in saved["Каталог"]
        for cell in ("run", "results", "diagnostics", "diagnostics"):
            exec(cells[cell], state)
        assert state["STARTUP"] == saved and "domain.lifecycle_rule_scope" in capsys.readouterr().out
        broken.assert_called_once()
        space.run.assert_not_called()
        space.submit.assert_not_called()
    exec(cells["workspace"], state)
    assert state["WORKSPACE_READY"] and "Сбой проверки" not in state["STARTUP"]
