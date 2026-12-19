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


RUN_ID = '20261211T180000Z-0123456789ab'


@pytest.fixture(scope='module')
def cells(tmp_path_factory):
    notebook, *_ = build(tmp_path_factory.mktemp('notebook-cells'), revision='a' * 40)
    code = [cell for cell in json.loads(notebook.read_text(encoding='utf-8'))['cells']
            if cell['cell_type'] == 'code']
    return {name: compile(''.join(cell['source']), cell['id'], 'exec')
            for name, cell in zip(('settings', 'install', 'workspace', 'run', 'results'), code)}


@pytest.fixture
def runtime(cells, tmp_path):
    namespace = {}
    exec(cells['settings'], namespace)
    expected = AnalyticalResult(tmp_path, {'task': {'run_id': RUN_ID}})
    handle = Mock(run_id=RUN_ID)
    handle.result.return_value = expected
    workspace = Mock()
    workspace.submit.return_value = handle
    workspace.run.return_value = expected
    namespace.update(WORKSPACE_READY=True, workspace=workspace, display_analytical_progress=Mock())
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


def test_failed_workspace_setup_clears_previous_ready_flag(cells, runtime):
    namespace, _, _, _ = runtime
    namespace['INSTALL_VERIFIED'] = False
    with pytest.raises(RuntimeError, match='Run Install successfully'):
        exec(cells['workspace'], namespace)
    assert namespace['WORKSPACE_READY'] is False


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
    exec(cells['results'], {'result': result, 'Path': Path, 'IN_COLAB': in_colab,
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
        exec(cells['results'], namespace)
        assert 'download' not in namespace
        namespace['DOWNLOAD_ZIP'] = True
        exec(cells['results'], namespace)
        full = namespace['download'].path
        with ZipFile(full) as bundle:
            assert bundle.namelist() == ['a.csv', 'b.csv']
        namespace.update(ZIP_FOLDER='wiki', ZIP_MEMBER_IDS=[refs[0].relative_path])
        exec(cells['results'], namespace)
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


def test_local_wheel_uses_offline_dependencies_and_skips_system_install(tmp_path, monkeypatch):
    from importlib import metadata
    import subprocess

    client = next(path for path in build(tmp_path / 'clients', revision='a' * 40)
                  if 'DBF_to_CSV' in path.name)
    settings, install, *_ = (''.join(cell['source']) for cell in json.loads(client.read_text('utf-8'))['cells']
                             if cell['cell_type'] == 'code')
    namespace = {}
    exec(settings, namespace)
    wheel = tmp_path / 'stratbox-1.0-py3-none-any.whl'
    wheel.write_bytes(b'local wheel fixture')
    digest = sha256(wheel.read_bytes()).hexdigest()
    namespace.update(LOCAL_WHEEL=wheel, IN_COLAB=True)
    from stratbox.shared.build import implementation_identity
    record = dict(source_revision='a' * 40, sha256=digest, build_identity=implementation_identity())
    (tmp_path / 'release.json').write_text(json.dumps(record))
    metadata_json = json.dumps({'archive_info': {'hashes': {'sha256': digest}}})
    dist = SimpleNamespace(version='1.0', read_text=lambda name: metadata_json)
    monkeypatch.setattr(metadata, 'distribution', lambda package: dist)
    commands = []

    def capture(command, **options):
        commands.append(command)
        return SimpleNamespace(returncode=1 if '-c' in command else 0)

    monkeypatch.setattr(subprocess, 'run', capture)
    exec(install, namespace)
    pip, probe = commands
    assert '--no-index' in pip and '--only-binary=:all:' in pip
    assert pip[pip.index('--find-links') + 1] == str(wheel.parent)
    assert pip[-1].endswith(wheel.as_uri() + '#sha256=' + digest)
    assert '-c' in probe and not namespace['INSTALLATION']['compressed_rar_verified']
    assert namespace['INSTALL_VERIFIED'] and namespace['INSTALLATION']['revision_verified']
    assert namespace['release_record'] == record
    (tmp_path / 'release.json').write_text(json.dumps(dict(record, sha256='0' * 64)))
    with pytest.raises(RuntimeError, match='release record'):
        exec(install, namespace)
    assert commands == [pip, probe]


@pytest.mark.parametrize('discover', [False, True])
def test_preflight_only_never_executes_or_offers_stale_results(cells, runtime, capsys, discover):
    namespace, workspace, _, previous = runtime
    namespace.update(PREFLIGHT_ONLY=True, DISCOVER=discover, result=previous, DOWNLOAD_ZIP=True)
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


def test_jupyter_uses_its_installed_package_without_network(tmp_path, monkeypatch):
    from importlib import metadata
    import subprocess

    client = next(path for path in build(tmp_path / 'clients', revision='a' * 40)
                  if 'DBF_to_CSV' in path.name)
    settings, install, *_ = (''.join(cell['source']) for cell in json.loads(client.read_text('utf-8'))['cells']
                             if cell['cell_type'] == 'code')
    namespace = {}
    exec(settings, namespace)
    assert namespace['INSTALL_FROM_GIT'] is False
    dist = SimpleNamespace(version='1.0', read_text=lambda name: None)
    monkeypatch.setattr(metadata, 'distribution', lambda package: dist)
    commands = []

    def capture(command, **options):
        commands.append(command)
        return SimpleNamespace(returncode=1)

    monkeypatch.setattr(subprocess, 'run', capture)
    assert namespace['STRICT_INSTALL']
    with pytest.raises(RuntimeError, match='Supply the release record'):
        exec(install, namespace)
    assert not namespace['INSTALL_VERIFIED'] and not commands
    namespace['STRICT_INSTALL'] = False
    exec(install, namespace)
    assert len(commands) == 1 and '-c' in commands[0]  # Local RAR capability probe only.
    assert namespace['INSTALL_VERIFIED']
    assert namespace['INSTALLATION']['source_revision'] is None
    assert not namespace['INSTALLATION']['revision_verified']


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
    assert namespace['DATA_ROOT'] == root and not root.exists()
