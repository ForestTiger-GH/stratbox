"""Notebook startup checks use the request and the running interpreter."""
from importlib.metadata import PackageNotFoundError, version
import json
from pathlib import Path
import subprocess
from types import SimpleNamespace

import pytest

from stratbox.core.runtime.dependencies import MissingExtra
from stratbox.sdk import notebook_requirements as kernel
from stratbox.sdk.analytical.catalog import TASKS


@pytest.mark.parametrize('task,groups', [
    ('cbr_originals', ('http',)),
    ('escrow_history', ('http', 'dataframe', 'excel', 'excel-legacy')),
    ('industry_apk', ('http', 'dataframe', 'excel', 'excel-legacy')),
    ('frank_rg', ()),
    ('dbf_csv', ('http', 'rar')),
    ('banking_forms', ('http', 'dataframe', 'excel', 'dbf', 'rar')),
    ('kep2', ('excel',)),
    ('regional_mart', ('http', 'dataframe', 'excel', 'excel-legacy', 'rar')),
])
def test_local_requests_keep_readers_and_writers_but_reopening_needs_neither(task, groups):
    project = kernel.installation_extras
    assert project(task) == ('notebooks', *groups)
    assert project(task, local=True) == ('notebooks', *(group for group in groups if group != 'http'))
    assert project(task, reopen=True) == ('notebooks',)
    assert project(task, local=True, reopen=True) == ('notebooks',)
    assert TASKS[task].installation_extras(mode='rebuild') == project(task, local=True)[1:]


@pytest.mark.parametrize('task', ['dbf_csv', 'banking_forms'])
def test_direct_dbf_and_zip_do_not_require_a_rar_decoder(task):
    project = kernel.installation_extras
    for formats in (('dbf',), ['zip'], ('zip', 'dbf')):
        options = dict(format_preference=formats, originals_dir='local')
        extras = project(task, options=options)
        assert 'rar' not in extras and 'http' not in extras
        assert ('dbf' in extras) == (task == 'banking_forms')
    assert 'rar' in project(task, local=True, options=dict(format_preference=['zip', 'rar']))
    for bad in ((), ['dbf', 'dbf'], ['unreviewed'], 'rar'):
        with pytest.raises(ValueError):
            project(task, options=dict(format_preference=bad))


def test_regional_profile_is_selected_before_provisioning():
    project = kernel.installation_extras
    pilot = 'regional-mart-pilot-1'
    assert project('regional_mart', profile=pilot) == ('notebooks', 'excel')
    assert project('regional_mart', options=dict(profile=pilot)) == ('notebooks', 'excel')
    for profile in ('ru-macro', 'ru-core'):
        assert 'http' in project('regional_mart', profile=profile)
        for choice in (dict(prepare='local'), dict(snapshot_id='selected')):
            assert project('regional_mart', profile=profile, options=choice) == project('regional_mart', local=True)
    with pytest.raises(ValueError):
        project('regional_mart', profile=pilot, options=dict(profile='ru-core'))
    with pytest.raises(ValueError):
        project('regional_mart', profile='unknown')


def _metadata(monkeypatch, *rows):
    # Exercise the installed-distribution branch even when pytest imports src.
    monkeypatch.setattr(kernel, 'source_project', lambda: None)
    actual = kernel.distribution

    def lookup(name):
        if name != 'stratbox':
            return actual(name)
        if not rows:
            raise PackageNotFoundError(name)
        return SimpleNamespace(requires=rows)

    monkeypatch.setattr(kernel, 'distribution', lookup)


def test_checks_use_full_markers_and_every_active_constraint(monkeypatch):
    _metadata(monkeypatch,
              'packaging>=23; extra == "notebooks"',
              'packaging<1; extra == "notebooks" and python_version < "3"',
              'packaging<1; extra == "http"')
    assert kernel.check_requirements(('notebooks',)) == {'packaging': version('packaging')}
    _metadata(monkeypatch,
              'packaging<1; extra == "notebooks"',
              'packaging>=23; extra == "notebooks"')
    with pytest.raises(MissingExtra) as failure:
        kernel.check_requirements(('notebooks',))
    assert failure.value.reason == 'version_incompatible'
    assert version('packaging') in failure.value.detail and '<1' in failure.value.detail


@pytest.mark.parametrize('row,detail', [
    ('other>=23; extra == "notebooks"', 'requirement_missing'),
    ('packaging>=23; extra == "notebooks" and python_version < "3"', 'inactive_marker'),
    ('invalid >= ?', 'invalid_requirement'),
])
def test_unusable_requirement_blocks_before_execution(monkeypatch, row, detail):
    _metadata(monkeypatch, row)
    with pytest.raises(MissingExtra) as error:
        kernel.check_requirements(('notebooks',))
    assert error.value.detail == detail


def test_missing_installed_metadata_is_reported(monkeypatch):
    _metadata(monkeypatch)
    with pytest.raises(MissingExtra) as missing:
        kernel.check_requirements(('notebooks',))
    assert missing.value.reason == 'missing_distribution'


def test_source_project_wins_over_stale_distribution_and_cwd(tmp_path, monkeypatch):
    monkeypatch.delenv('STRATBOX_DEVELOPMENT', raising=False)
    root = tmp_path.resolve() / 'selected project'
    package = root / 'src/stratbox'
    (package / 'sdk').mkdir(parents=True)
    (package / '__init__.py').touch()
    (root / 'pyproject.toml').write_text(
        '[project]\nname = "stratbox"\n[project.optional-dependencies]\n'
        'notebooks = ["packaging>=23"]\nexcel = ["openpyxl", "XlsxWriter"]\n'
        'excel-legacy = ["xlrd", "olefile"]\n', encoding='utf-8')
    monkeypatch.setattr(kernel, '__file__', str(package / 'sdk/notebook_requirements.py'))
    fake = tmp_path / 'pyproject.toml'
    fake.write_text('broken', encoding='utf-8')
    monkeypatch.chdir(tmp_path)
    actual = kernel.distribution

    def lookup(name):
        if name == 'stratbox':
            pytest.fail('A source checkout must not read an installed Stratbox record.')
        return actual(name)

    monkeypatch.setattr(kernel, 'distribution', lookup)
    assert kernel.source_project() == root / 'pyproject.toml'
    versions = kernel.check_requirements(('notebooks', 'excel', 'excel-legacy'))
    assert set(versions) == {'packaging', 'openpyxl', 'xlsxwriter', 'xlrd', 'olefile'}
    assert versions['xlsxwriter'] == version('XlsxWriter')


@pytest.mark.parametrize('content', [None, '[project]\nname = "other"', '[project]\nname = "stratbox"'])
def test_invalid_source_metadata_never_falls_back_to_installed_data(tmp_path, monkeypatch, content):
    package = tmp_path / 'src/stratbox'
    (package / 'sdk').mkdir(parents=True)
    (package / '__init__.py').touch()
    monkeypatch.setattr(kernel, '__file__', str(package / 'sdk/notebook_requirements.py'))
    if content is not None:
        (tmp_path / 'pyproject.toml').write_text(content, encoding='utf-8')
    monkeypatch.setattr(kernel, 'distribution', lambda _: pytest.fail('Used installed requirements'))
    with pytest.raises(MissingExtra) as failure:
        kernel._requirements(('notebooks',))
    assert failure.value.detail == 'invalid_source_metadata'


@pytest.mark.parametrize('status,ready', [
    ('ready', True), ('archive.rar_extractor_unavailable', False),
    ('archive.invalid_rar', False), ('origin_mismatch', False),
])
def test_rar_probe_reproduces_kernel_search_roots_and_classifies_results(monkeypatch, tmp_path, status, ready):
    monkeypatch.syspath_prepend(str(tmp_path))

    def probe(command, **options):
        roots, origins = json.loads(options['input'])
        assert command[0] == kernel.sys.executable and options['timeout'] == 20
        assert str(tmp_path) in roots and len(origins) == 2
        assert all(Path(path).is_file() for path in origins)
        return SimpleNamespace(stdout=status, returncode=0)

    monkeypatch.setattr(kernel.subprocess, 'run', probe)
    if ready:
        assert kernel.check_rar()
    else:
        with pytest.warns(RuntimeWarning, match=status):
            assert not kernel.check_rar()


@pytest.mark.parametrize('failure,reason', [
    (PermissionError(), 'process_denied'),
    (subprocess.TimeoutExpired('probe', 20), 'timeout'),
    (OSError(), 'process_unavailable'),
])
def test_probe_failure_is_not_reported_as_a_missing_decoder(monkeypatch, failure, reason):
    def fail(*args, **kwargs):
        raise failure

    monkeypatch.setattr(kernel.subprocess, 'run', fail)
    assert kernel.rar_diagnostic() == reason
