"""The analytical SDK keeps local inputs, verified deliveries and persistent state distinct."""

import json
from zipfile import ZipFile

import pytest

from stratbox.core.storage.filestore import LocalFileStore
from stratbox.sdk.analytical import AnalyticalWorkspace


def test_analytical_workspace_delivers_distinct_runs_and_advances_owned_projection(tmp_path):
    source = tmp_path / 'input'
    source.mkdir()
    name = 'FRG. Экспресс-мониторинг рынка. Выдачи. 2026-06-01.xlsx'
    (source / name).write_bytes(b'publication')
    workspace = AnalyticalWorkspace(tmp_path / 'state', output_root=tmp_path / 'outputs')
    scope = ('frg.express.issuance',)
    first = workspace.run('frank_rg', input_dir=source, expected_families=scope)
    second = workspace.run('frank_rg', input_dir=source, expected_families=scope)
    assert first.outcome == second.outcome == 'succeeded'
    assert second.manifest['request']['parallelism'] == 100
    assert second.manifest['parallelism']['configured_workers'] == 100
    assert second.manifest['parallelism']['configured_active_runs'] == 100
    assert first.output_dir != second.output_dir
    assert second.manifest['outcome']['coverage'] == 'complete'
    journal = second.manifest['journal']
    assert 0 < journal['after'] < journal['through'] == journal['source_state_applied_through']
    assert json.loads(second.manifest_path.read_text('utf-8')) == second.manifest
    assert set(second.files()) < set(second.files(role=None))
    with ZipFile(second.files()[0]) as archive:
        assert archive.testzip() is None
    assert (source / name).read_bytes() == b'publication'


def test_local_store_additional_location_is_exact_for_a_file(tmp_path):
    root = tmp_path / 'retained'
    root.mkdir()
    mounted = tmp_path / 'original.xlsx'
    mounted.write_bytes(b'body')
    unmounted = tmp_path / 'other.xlsx'
    unmounted.write_bytes(b'outside')
    store = LocalFileStore(str(root), locations=(mounted,))
    store.write_bytes('result.csv', b'result')
    assert (root / 'result.csv').read_bytes() == b'result'
    with store.open_read(str(mounted)) as stream:
        assert stream.read() == b'body'
    with pytest.raises(PermissionError), store.open_read(str(unmounted)):
        pytest.fail('A file mount must not implicitly mount its parent directory.')


def test_bundle_retains_path_members_and_delivers_with_one_open_result(tmp_path):
    from stratbox.core.execution.contracts import ExecutionSettings
    from stratbox.sdk.analytical.execution.context import TaskContext
    from stratbox.sdk.profile import LocalProfile
    from stratbox.shared.data.materials.carriers import Material

    original = tmp_path / 'source.bin'
    original.write_bytes(b'exact local input')
    outputs = tmp_path / 'outputs'
    outputs.mkdir()
    workspace = tmp_path / 'state'
    with LocalProfile(workspace / 'profile', artifact_root=workspace / 'retained',
            file_locations=(original, outputs), settings=ExecutionSettings(max_open_runs=1)) as profile:
        context = TaskContext(profile, workspace, outputs, 'offline')
        path = context.bundle('result.zip', {
            'sources/source.bin': original,
            'report.txt': Material(b'exact report', 'text/plain'),
        })
        assert profile.box.session.statistics()['open_runs'] == 0
        assert context.artifacts['result.zip']['delivery'] == 'confirmed'
    with ZipFile(path) as archive:
        assert archive.read('sources/source.bin') == b'exact local input'
        assert archive.read('report.txt') == b'exact report'
        assert archive.testzip() is None
