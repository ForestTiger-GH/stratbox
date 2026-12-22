"""Dependency admission and the saved report across generated notebook stages."""
import json
from types import SimpleNamespace
import sys

import pytest

from scripts.build_analytical_notebooks import build
from stratbox.core.runtime import dependencies
from stratbox.sdk import notebook_requirements as kernel


@pytest.fixture
def versions(monkeypatch):
    """Override visible versions without changing selected distribution origins."""
    selected = {}
    actual = dependencies.distribution

    def lookup(name):
        dist = actual(name)
        if name not in selected:
            return dist
        return SimpleNamespace(version=selected[name], locate_file=dist.locate_file, files=dist.files)

    monkeypatch.setattr(dependencies, 'distribution', lookup)

    def set_version(name, installed, loaded=None):
        module = __import__(name)
        monkeypatch.setattr(module, '__version__', loaded or installed, raising=False)
        selected[name] = installed

    return set_version


@pytest.fixture(scope='module')
def steps(tmp_path_factory):
    path = next(p for p in build(tmp_path_factory.mktemp('clients'), revision='a' * 40)
                if 'File_Archiver' in p.name)
    cells = json.loads(path.read_text(encoding='utf-8'))['cells']
    return [compile(''.join(cell['source']), cell['id'], 'exec')
            for cell in cells if cell['cell_type'] == 'code']


@pytest.fixture
def session(steps, tmp_path, monkeypatch):
    monkeypatch.setenv('STRATBOX_DEVELOPMENT', '1')
    monkeypatch.delenv('STRATBOX_HOST_POLICY', raising=False)
    state = {}
    exec(steps[0], state)
    state.update(DATA_ROOT=tmp_path / 'unused', PREFLIGHT_ONLY=True)
    return state


@pytest.mark.parametrize('version,ok', [('2.0.7', False), ('2.2.0', True), ('2.8.1', True), ('3.0.0', False)])
def test_http_interval(versions, version, ok):
    versions('urllib3', version)
    rows = {r.module: r for r in kernel.inspect_requirements(('notebooks', 'http'))}
    assert (rows['urllib3'].status == 'ready') is ok
    assert rows['urllib3'].installed == version
    if ok:
        assert rows['requests'].status == 'ready'
    else:
        assert rows['urllib3'].action == 'update'
        assert rows['requests'].blocked_by == 'urllib3'


def test_snapshot_survives_failed_start_and_never_rereads_environment(
        steps, session, versions, monkeypatch, capsys):
    versions('urllib3', '2.0.7+private.label')
    with pytest.raises(RuntimeError, match='RUNTIME_DEPENDENCY_INCOMPATIBLE') as failure:
        exec(steps[1], session)
    message = str(failure.value)
    for expected in ('cbr_originals', 'urllib3', 'http', '2.0.7', '>=2.2', '<3'):
        assert expected in message
    assert session['STARTUP']['Библиотеки'] == message
    assert session['STARTUP']['Ошибок библиотек'] == '1'
    assert not session['INSTALL_VERIFIED'] and not session['WORKSPACE_READY']
    assert session['client'] is None and not session['DATA_ROOT'].exists()
    assert any(row['reason'] == 'version_incompatible' for row in session['DEPENDENCY_CHECKS'])
    monkeypatch.setattr(dependencies, 'distribution', lambda name: pytest.fail('unexpected recheck'))
    exec(steps[5], session)
    printed = capsys.readouterr().out
    assert message in printed and 'requests' in printed
    assert 'private.label' not in printed + repr(session['DEPENDENCY_CHECKS'])


def test_failed_online_review_invalidates_offline_admission(steps, session, versions):
    versions('urllib3', '2.8.1', '2.0.7')
    session.update(NETWORK='offline', RUN_MODE='offline')
    exec(steps[1], session)
    assert session['INSTALL_VERIFIED']
    assert set(session['INSTALLATION']['versions']) == {'packaging'}
    assert session['STARTUP']['Группа HTTP'] == 'не требуется'
    session.update(NETWORK='cbr', RUN_MODE='update')
    with pytest.raises(RuntimeError, match='RUNTIME_DEPENDENCY_RESTART'):
        exec(steps[2], session)
    assert not session['INSTALL_VERIFIED'] and not session['WORKSPACE_READY']
    assert session['INSTALLATION'] == {}
    rows = {row['module']: row for row in session['DEPENDENCY_CHECKS']}
    assert rows['urllib3']['loaded'] == '2.0.7' and rows['urllib3']['installed'] == '2.8.1'
    assert rows['urllib3']['action'] == 'restart'
    versions('urllib3', '2.8.1')
    exec(steps[1], session)
    assert session['INSTALL_VERIFIED'] and session['STARTUP']['Ошибок библиотек'] == '0'
    assert session['INSTALLATION']['versions']['urllib3'] == '2.8.1'
    assert session['STARTUP']['Группа HTTP'] == 'выбрана'
    assert '2.0.7' not in str(session['STARTUP'])


def test_multiple_version_failures_one_pass(steps, session, versions, capsys):
    versions('requests', '2.30.0')
    versions('urllib3', '2.0.7')
    with pytest.raises(RuntimeError, match='RUNTIME_DEPENDENCY_FAILED') as failure:
        exec(steps[1], session)
    assert session['STARTUP']['Ошибок библиотек'] == '2'
    exec(steps[5], session)
    printed = capsys.readouterr().out
    for value in ('2.0.7', '2.30.0', '>=2.32', '>=2.2'):
        assert value in str(failure.value) and value in printed


def test_bootstrap_failure_blocks_checks_without_guesses(monkeypatch):
    def missing(name):
        assert name == 'packaging'
        raise dependencies.PackageNotFoundError('private-location')

    monkeypatch.setattr(dependencies, 'distribution', missing)
    rows = kernel.inspect_requirements(('http', 'notebooks', 'excel'))
    assert [row.module for row in rows if row.status == 'failed'] == ['packaging']
    assert len(rows) == 5 and all(row.blocked_by == 'packaging' for row in rows[1:])
    assert 'private-location' not in repr(rows)


def test_shadow_cannot_be_executed_through_requests(tmp_path, monkeypatch):
    bad = tmp_path / 'urllib3.py'
    bad.write_text('raise AssertionError("shadow executed")', encoding='utf-8')
    monkeypatch.delitem(sys.modules, 'urllib3', raising=False)
    monkeypatch.delitem(sys.modules, 'requests', raising=False)
    monkeypatch.syspath_prepend(str(tmp_path))
    actual = dependencies.import_module

    def guarded(name):
        assert name not in {'requests', 'urllib3'}
        return actual(name)

    monkeypatch.setattr(dependencies, 'import_module', guarded)
    rows = {row.module: row for row in kernel.inspect_requirements(('notebooks', 'http', 'dbf'))}
    assert rows['urllib3'].reason == 'shadowed_module'
    assert rows['requests'].blocked_by == 'urllib3'
    assert rows['dbfread'].status == 'ready'
    assert str(tmp_path) not in repr(rows)


@pytest.mark.parametrize('mandatory,status', [(True, 'failed'), (False, 'optional')])
def test_archive_reader_severity_depends_on_selected_formats(monkeypatch, mandatory, status):
    monkeypatch.setattr(kernel, 'rar_diagnostic', lambda: 'process_denied')
    rows = kernel.inspect_requirements(('notebooks', 'rar'), rar_required=mandatory)
    assert rows[-1].reason == 'rar_reader_unavailable' and rows[-1].status == status


def test_import_failure_is_safe_and_does_not_hide_independent_modules(monkeypatch):
    original = dependencies.import_module

    def load(name):
        if name == 'urllib3':
            raise OSError('private-loader-path')
        return original(name)

    monkeypatch.setattr(dependencies, 'import_module', load)
    rows = {row.module: row for row in kernel.inspect_requirements(('notebooks', 'http', 'dbf'))}
    assert rows['urllib3'].reason == 'native_import_failed'
    assert rows['dbfread'].status == 'ready' and rows['requests'].status == 'blocked'
    assert 'private-loader-path' not in repr(rows)


def test_public_startup_boundary_reports_the_same_error_in_step_six(
        steps, session, tmp_path, monkeypatch, versions, capsys):
    from stratbox.sdk import notebook_source

    project = kernel.source_project().parent
    monkeypatch.delenv('STRATBOX_DEVELOPMENT')
    monkeypatch.setenv('STRATBOX_LAUNCH', 'local')
    monkeypatch.setenv('STRATBOX_HOME', str(project))
    monkeypatch.setenv('STRATBOX_DATA_ROOT', str(tmp_path))
    monkeypatch.setattr(notebook_source, 'bind_source_factory', lambda *args: None)
    versions('urllib3', '2.0.7')
    with pytest.raises(RuntimeError, match='RUNTIME_DEPENDENCY_INCOMPATIBLE') as failure:
        exec(steps[1], session)
    assert str(failure.value) == 'Библиотеки · ' + session['STARTUP']['Библиотеки']
    assert session['STARTUP']['Готовность'] == 'остановлено'
    exec(steps[5], session)
    printed = capsys.readouterr().out
    assert session['STARTUP']['Библиотеки'] in printed
    assert str(tmp_path) not in printed and '2.0.7' in printed


def test_inactive_groups_and_untrusted_import_details_stay_out_of_report(
        monkeypatch, session, steps, capsys):
    original = dependencies.import_module

    def load(name):
        assert name not in {'pandas', 'openpyxl', 'rarfile'}
        if name == 'urllib3':
            raise ModuleNotFoundError('private loader details', name='private_dependency')
        return original(name)

    monkeypatch.setattr(dependencies, 'import_module', load)
    with pytest.raises(RuntimeError) as failure:
        exec(steps[1], session)
    exec(steps[5], session)
    row = next(item for item in session['DEPENDENCY_CHECKS'] if item['module'] == 'urllib3')
    assert row['reason'] == 'missing_dependency'
    assert 'private' not in str(failure.value) + capsys.readouterr().out + str(session['DEPENDENCY_CHECKS'])
