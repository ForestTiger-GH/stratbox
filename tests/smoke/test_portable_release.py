"""Admission and packaging checks for the forwarded notebook release."""
from __future__ import annotations

from io import BytesIO
import json
import subprocess
import sys
import tarfile
from zipfile import ZipFile

import pytest

from scripts.installed_notebook_kernel import GUARD, _environment
from scripts.package_analytical_release import package
from scripts.release_qualification import TASK_IDS, check_artifacts, clients, digest, verify_runs


REVISION = 'c' * 40


@pytest.fixture
def candidate(tmp_path):
    notebooks = tmp_path / 'notebooks'
    notebooks.mkdir()
    (notebooks / 'README.md').write_text('Guide', encoding='utf-8')
    for task in TASK_IDS:
        notebook = {'metadata': {'stratbox': {'task': task, 'revision': REVISION}},
                    'cells': [{'id': str(i), 'cell_type': 'code', 'source': ['pass\n'],
                               'execution_count': None, 'outputs': []} for i in range(5)]}
        (notebooks / (task + '.ipynb')).write_text(json.dumps(notebook), encoding='utf-8')
    verified, _ = clients(notebooks, REVISION)
    report = dict(result='passed', qualified=True, source_unchanged=True, clean_inputs=True,
                  mode='qualification', source_commit=REVISION, source_build_identity='candidate',
                  package_version='1', python='3.11.0', provider_matrix={}, notebooks=verified,
                  kernel_profiles={task: ['notebooks'] for task in TASK_IDS},
                  kernel_runs={}, qualification_scope={'forwarding': 'offline preview'})
    steps = ['pytest', 'check_release_integrity', 'check_internal_imports', 'check_readme_links',
             'check_pinned_source_links', 'build', 'reference_assets', 'kernel_wheels', 'provider_matrix']
    for kind in [*('name_' + task for task in sorted(TASK_IDS)), 'wheel', 'sdist']:
        prefix = '' if kind == 'wheel' else kind + '_'
        steps.extend(prefix + stage for stage in ('venv', 'install_clients', 'client_pip_check', 'kernel_preview'))
        minimal = kind.startswith('name_')
        tasks = [kind[5:]] if minimal else TASK_IDS
        extras = ['notebooks'] if minimal else ['excel', 'notebooks']
        proof = None
        if not minimal:
            steps.extend(prefix + stage for stage in ('install_tests', 'pip_check', 'dependencies',
                                                      'installed_contract_smoke', 'installed_example_catalog'))
            path = tmp_path / ('stratbox.whl' if kind == 'wheel' else 'stratbox.tar.gz')
            path.write_bytes(kind.encode())
            proof = digest(path)
            report['release_' + kind] = dict(filename=path.name, sha256=proof,
                                              source_revision=REVISION, build_identity='candidate')
            report[prefix + 'dependencies'] = dict(extras=extras)
            report[prefix + 'installed_example_catalog'] = dict(status='passed', build_identity='candidate',
                client_runs={task: dict(sha256=verified['clients'][task]['sha256'], reopened=True,
                    outputs=['item.csv'], archive_sha256=proof, verified=True, runs=2, zip_members=1)
                    for task in tasks})
        report['kernel_runs'][kind] = dict(
            installation='name' if minimal else kind, installed_archive_sha256=proof, direct_url=not minimal,
            build_identity='candidate', package_version='1', python='3.11.0', platform='local',
            ipykernel='6.29', jupyter_client='8.6', extras=extras, scope='offline_preview', before_tests=True,
            clients={task: dict(sha256=verified['clients'][task]['sha256'], cells=5, unchanged=True,
                               runs=2, phase='previewed', blocked_attempts=0) for task in tasks})
    report['steps'] = [dict(name=name, exit_code=0) for name in steps]
    return report


def test_portable_zip_contains_only_exact_clients_with_external_proof(tmp_path, candidate):
    wheel, archive = tmp_path / 'stratbox.whl', tmp_path / 'clients.zip'
    first = package(candidate, wheel, archive)
    assert package(candidate, wheel, tmp_path / 'second.zip') == first == digest(archive)
    with ZipFile(archive) as bundle:
        assert sorted(bundle.namelist()) == sorted(task + '.ipynb' for task in TASK_IDS)
        for name in bundle.namelist():
            assert bundle.read(name) == (tmp_path / 'notebooks' / name).read_bytes()
    proof = json.loads((tmp_path / 'clients.zip.release.json').read_text('utf-8'))
    assert proof['portable_archive'] == dict(filename=archive.name, sha256=first)
    assert proof['kernel_runs'] == candidate['kernel_runs']
    assert proof['release_wheel']['sha256'] == digest(wheel)
    assert (tmp_path / 'clients.zip.sha256').read_text('utf-8').strip().split() == [first, archive.name]
    with pytest.raises(FileExistsError):
        package(candidate, wheel, archive)


@pytest.mark.parametrize('path', ['notebooks/kep2.ipynb', 'notebooks/README.md', 'stratbox.whl', 'stratbox.tar.gz'])
def test_release_rejects_changes_after_execution(tmp_path, candidate, path):
    with (tmp_path / path).open('ab') as changed:
        changed.write(b' ')
    with pytest.raises(ValueError):
        package(candidate, tmp_path / 'stratbox.whl', tmp_path / 'clients.zip')
    assert not list(tmp_path.glob('clients.zip*'))


@pytest.mark.parametrize('kind,field,value', [
    ('name_kep2', 'direct_url', True), ('name_banking_forms', 'installed_archive_sha256', 'fake'),
    ('wheel', 'installed_archive_sha256', None), ('sdist', 'before_tests', False),
    ('name_regional_mart', 'extras', ['notebooks', 'test']), ('name_frank_rg', 'clients', {}),
])
def test_direct_and_named_provenance_cannot_substitute_for_one_another(candidate, kind, field, value):
    candidate['kernel_runs'][kind][field] = value
    with pytest.raises(ValueError):
        verify_runs(candidate)


def test_preview_after_test_installation_and_missing_warm_run_are_rejected(candidate):
    prior = list(candidate['steps'])
    candidate['steps'].sort(key=lambda step: step['name'] == 'kernel_preview')
    with pytest.raises(ValueError):
        verify_runs(candidate)
    candidate['steps'] = prior
    candidate['kernel_runs']['name_dbf_csv']['clients']['dbf_csv']['runs'] = 1
    with pytest.raises(ValueError):
        verify_runs(candidate)


def test_forwarding_never_replaces_controlled_task_execution(candidate):
    candidate['sdist_installed_example_catalog']['client_runs']['regional_mart']['reopened'] = False
    with pytest.raises(ValueError):
        verify_runs(candidate)


def test_kernel_guard_denies_even_caught_provisioning_and_network_requests(tmp_path, monkeypatch):
    monkeypatch.setenv('STRATBOX_UNRELATED', 'outside')
    monkeypatch.setenv('PYTHONPATH', str(tmp_path / 'outside'))
    env = _environment(tmp_path, tmp_path / 'data')
    assert 'STRATBOX_UNRELATED' not in env and 'PYTHONPATH' not in env
    assert env['STRATBOX_HOST_POLICY'] == 'offline'
    marker = tmp_path / 'marker'
    script = f"exec({GUARD!r}, {{'marker': {str(marker)!r}}})\n" + '''
import sys
for arguments in [('socket.getaddrinfo',), ('socket.connect',), ('import', 'pip'),
                  ('subprocess.Popen', 'python', ['python', '-m', 'pip', 'install'])]:
    try:
        sys.audit(*arguments)
    except PermissionError:
        continue
    raise AssertionError(arguments)
'''
    subprocess.run([sys.executable, '-I', '-B', '-c', script], check=True, env=env, cwd=tmp_path)
    assert marker.read_text('utf-8') == 'subprocess.Popen'


def test_release_checks_python_floor_inside_each_artifact(tmp_path):
    wheel = tmp_path / 'stratbox-1-py3-none-any.whl'
    sdist = tmp_path / 'stratbox-1.tar.gz'
    payload = b'Name: stratbox\nVersion: 1\nRequires-Python: >=3.11\nProvides-Extra: kernel-test\n'
    with ZipFile(wheel, 'w') as archive:
        archive.writestr('stratbox-1.dist-info/METADATA', payload)
    for expected in (True, False):
        raw = payload if expected else payload.replace(b'3.11', b'3.12')
        with tarfile.open(sdist, 'w:gz') as archive:
            header = tarfile.TarInfo('stratbox-1/PKG-INFO')
            header.size = len(raw)
            archive.addfile(header, BytesIO(raw))
        if expected:
            check_artifacts(wheel, sdist, '1')
        else:
            with pytest.raises(ValueError):
                check_artifacts(wheel, sdist, '1')
