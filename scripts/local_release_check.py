"""Local smoke checks and release qualification against isolated installed distributions."""
from __future__ import annotations

import argparse
from datetime import datetime, timezone
from hashlib import sha256
import json
from pathlib import Path
import platform
from shutil import copyfileobj, copytree
import subprocess
import sys
import tempfile

ROOT = Path(__file__).resolve().parents[1]
if not __package__:
    sys.path.insert(0, str(ROOT))

from scripts.release_qualification import check_artifacts, clients, digest, verify_runs


PACKAGE_INPUTS = ('src/stratbox', 'README.md', 'pyproject.toml', 'MANIFEST.in',
                  'scripts', 'tests', 'examples', 'docs')
METADATA = '''
import sys
sys.path.insert(0, sys.argv[1])
from stratbox.actions.catalog import standard_action_catalog
from stratbox.actions.catalog.domains import load_domains
from stratbox.sdk import StrategyBox
from stratbox.shared.reference.assets import load_reference
from stratbox.shared.build import implementation_identity
assert implementation_identity() == sys.argv[2]
assert standard_action_catalog().definitions
assert set(load_domains().domains) == {
    'cbr', 'fns', 'frank_rg', 'minfin', 'rosstat', 'domrf', 'jpmorgan', 'mineconomy', 'moex'}
for family in ('banks','geography','okved2'):
    load_reference('stratbox.shared.reference.'+family).validate_all()
with StrategyBox() as box:
    assert box.discover(kind='command', limit=1).entries
'''

DEPENDENCIES = '''
import importlib.metadata as md
import importlib
import json
import platform
import sys
from pathlib import Path
from stratbox.core.formats.archives.members import RarArchiveReader
from stratbox.sdk.analytical.catalog import EXTRA_MODULES
from stratbox.shared.build import implementation_identity
import stratbox
assert Path(stratbox.__file__).is_relative_to(Path(sys.prefix))
assert implementation_identity() == sys.argv[1]
for extra in sys.argv[2].split(','):
    for name in EXTRA_MODULES[extra]:
        importlib.import_module(name)
RarArchiveReader().verify_compressed_support()
print(json.dumps({'python': platform.python_version(), 'platform': platform.platform(),
                  'compressed_rar': True, 'extras': sys.argv[2].split(','),
                  'packages': {dist.metadata['Name']: dist.version for dist in md.distributions()}}))
'''


def _checkout():
    def git(*args):
        return subprocess.check_output(['git', *args], cwd=ROOT)
    commit = git('rev-parse', 'HEAD').decode().strip()
    changes = git('status', '--porcelain', '--untracked-files=normal', '--', *PACKAGE_INPUTS)
    files = git('ls-files', '-z', '--cached', '--others', '--exclude-standard', '--', *PACKAGE_INPUTS)
    state = sha256()
    for name in sorted(set(files.split(b'\0')) - {b''}):
        path = ROOT / name.decode()
        state.update(name + b'\0')
        state.update(sha256(path.read_bytes()).digest() if path.is_file() else b'absent')
    return commit, not changes, state.hexdigest()


def _artifact(path, identity, revision):
    return {'filename': path.name, 'sha256': digest(path),
            'source_revision': revision, 'build_identity': identity}


def _environment(run, stage, directory, wheelhouse):
    environment = directory / 'environment'
    run(stage + 'venv', [sys.executable, '-I', '-m', 'venv', str(environment)], directory)
    python = str(environment / ('Scripts/python.exe' if sys.platform == 'win32' else 'bin/python'))
    pip = [python, '-I', '-m', 'pip', '--isolated', '--disable-pip-version-check']
    install = [*pip, 'install', '--no-cache-dir', '--no-compile']
    if wheelhouse:
        install.extend(['--no-index', '--find-links', str(wheelhouse)])
    return python, pip, install


def _preview(run, report, stage, installation, work, python, notebooks, extras, *, task=None):
    selected = report['notebooks']['clients']
    if task:
        selected = {task: selected[task]}
    request = work / 'preview.json'
    request.write_text(json.dumps({
        'clients': selected, 'version': report['package_version'],
        'build_identity': report['source_build_identity'], 'installation': installation,
        'artifact_sha256': None if task else report['release_' + installation]['sha256'],
        'extras': extras,
    }), encoding='utf-8')
    result = run(stage + 'kernel_preview', [python, '-I', '-B',
        str(ROOT / 'scripts/installed_notebook_kernel.py'), str(notebooks), str(request)],
        work, capture=True)
    report['kernel_runs'][stage.rstrip('_') if task else installation] = json.loads(result)


def _named_clients(run, report, directory, wheel, notebooks, extras, wheelhouse, specs):
    """Populate a private index-free wheel set. Resolve each named profile in a new site."""
    pool = directory / 'candidates'
    pool.mkdir()
    command = [sys.executable, '-I', '-m', 'pip', '--isolated', '--disable-pip-version-check',
               'wheel', '--wheel-dir', str(pool), '--no-cache-dir']
    if wheelhouse:
        command.extend(['--no-index', '--find-links', str(wheelhouse)])
    run('kernel_wheels', [*command, f'stratbox[kernel-test,{extras}] @ {wheel.as_uri()}'], directory)
    candidate, = pool.glob('stratbox-*.whl')
    if candidate.name != wheel.name or digest(candidate) != digest(wheel):
        raise RuntimeError('Name-based installation requires the unmodified candidate wheel.')
    report['kernel_profiles'] = {}
    for task, spec in sorted(specs.items()):
        required = spec.installation_extras(mode='offline', network='offline',
            formats=spec.defaults.get('format_preference'), profile=spec.defaults.get('profile'))
        profile = sorted({'notebooks', *required})
        report['kernel_profiles'][task] = profile
        stage = 'name_' + task + '_'
        with tempfile.TemporaryDirectory(dir=directory) as work:
            work = Path(work)
            python, pip, install = _environment(run, stage, work, pool)
            requirement = f"stratbox[kernel-test,{','.join(profile)}]=={report['package_version']}"
            run(stage + 'install_clients', [*install, '--only-binary=:all:', requirement], work)
            run(stage + 'client_pip_check', [*pip, 'check'], work)
            _preview(run, report, stage, 'name', work, python, notebooks, profile, task=task)


def _installed(run, stage, distribution, directory, source_build, extras, wheelhouse, clean,
               *, report, notebooks, qualify):
    """Use a separate site for each distribution. Test dependencies follow client dependencies."""
    if not clean:
        installed = directory / 'installed'
        run(stage + 'install', [sys.executable, '-I', '-m', 'pip', 'install', '--no-deps', '--no-index',
            '--no-build-isolation', '--disable-pip-version-check', '--target', str(installed),
            str(distribution)], directory)
        return sys.executable, installed, None

    python, pip, install = _environment(run, stage, directory, wheelhouse)
    selected = 'kernel-test,' + extras if qualify else extras
    run(stage + 'install_clients', [*install, f'stratbox[{selected}] @ {distribution.as_uri()}'], directory)
    dependencies = json.loads(run(stage + 'dependencies',
        [python, '-I', '-B', '-c', DEPENDENCIES, source_build, extras], directory, capture=True))
    run(stage + 'client_pip_check', [*pip, 'check'], directory)
    if qualify:
        _preview(run, report, stage, 'sdist' if stage else 'wheel', directory,
                 python, notebooks, extras.split(','))
    run(stage + 'install_tests', [*install, f'stratbox[test] @ {distribution.as_uri()}'], directory)
    run(stage + 'pip_check', [*pip, 'check'], directory)
    installed = Path(run(stage + 'location', [python, '-I', '-c',
        "import sysconfig; print(sysconfig.get_path('purelib'))"], directory, capture=True).strip())
    return python, installed, dependencies


def check(report_path: Path, *, full_pytest=True, wheel_directory: Path | None = None,
          wheelhouse: Path | None = None):
    if sys.version_info < (3, 11):
        raise RuntimeError('Release checks require Python 3.11 or newer.')
    source = ROOT / 'src'
    sys.path.insert(0, str(source))
    import stratbox
    if not Path(stratbox.__file__).resolve().is_relative_to(source):
        raise RuntimeError('Release qualification imported a different source checkout')
    from stratbox.shared.build import implementation_identity
    from scripts.build_analytical_notebooks import build, SPECS
    source_build = implementation_identity()
    source_commit, clean, before = _checkout()
    extras = ','.join(sorted({'notebooks', *(name for spec in SPECS.values() for name in spec.extras)}))
    wheelhouse = wheelhouse.resolve(strict=True) if wheelhouse else None
    report = {'started_at': datetime.now(timezone.utc).isoformat(), 'steps': [], 'result': 'incomplete',
              'mode': 'qualification' if full_pytest else 'smoke', 'qualified': False,
              'python': platform.python_version(), 'package_version': stratbox.__version__,
              'source_before_sha256': before, 'source_commit': source_commit, 'clean_inputs': clean,
              'source_build_identity': source_build, 'offline_install': bool(wheelhouse)}

    def run(name, args, cwd=ROOT, *, capture=False):
        process = subprocess.run(args, cwd=cwd, check=False, capture_output=capture, text=capture)
        report['steps'].append({'name': name, 'exit_code': process.returncode})
        if process.returncode:
            if capture:
                try:
                    report[name] = json.loads(process.stdout)
                except ValueError:
                    print(process.stdout[-4000:])
                print(process.stderr[-4000:], file=sys.stderr)
            raise RuntimeError(name + ' failed')
        return process.stdout if capture else None

    try:
        if full_pytest and not clean:
            raise RuntimeError('Release qualification requires a clean source, test and client checkout.')
        for name in ('check_release_integrity', 'check_internal_imports', 'check_readme_links',
                     'check_pinned_source_links'):
            run(name, [sys.executable, '-I', '-B', 'scripts/' + name + '.py'])
        run('reference_assets', [sys.executable, '-I', '-B', 'scripts/reference_assets.py', '--reference', 'all'])
        if full_pytest:
            run('pytest', [sys.executable, '-B', '-m', 'pytest', '-q'])
        with tempfile.TemporaryDirectory(prefix='stratbox-release-') as temporary:
            directory = Path(temporary)
            dist = directory / 'dist'
            run('build', [sys.executable, '-I', '-B', '-m', 'build', '--no-isolation', '--outdir', str(dist)])
            wheel, = dist.glob('*.whl')
            sdist, = dist.glob('*.tar.gz')
            check_artifacts(wheel, sdist, stratbox.__version__)
            for artifact in (wheel, sdist):
                run('archive:' + artifact.name,
                    [sys.executable, '-I', 'scripts/inspect_reference_wheel.py', str(artifact)])
            run('zip_metadata', [sys.executable, '-I', '-S', '-B', '-c', METADATA, str(wheel), source_build],
                directory)
            notebooks = directory / 'notebooks'
            build(notebooks, revision=source_commit)
            report['notebooks'], _ = clients(notebooks, source_commit)
            if full_pytest:
                report['kernel_runs'] = {}
                report['qualification_scope'] = {
                    'forwarding': 'Local IPython, offline preview, named minimal and direct complete installs.',
                    'execution': 'Controlled example fixtures on installed wheel and source distribution.',
                    'excluded': ['hosted provisioning', 'live publishers', 'browser file receipt'],
                }
                with tempfile.TemporaryDirectory(dir=directory) as named:
                    _named_clients(run, report, Path(named), wheel, notebooks, extras, wheelhouse, SPECS)
            for stage, artifact, key in (('', wheel, 'release_wheel'), ('sdist_', sdist, 'release_sdist')):
                report[key] = _artifact(artifact, source_build, source_commit if clean else None)
                with tempfile.TemporaryDirectory(dir=directory) as work:
                    work = Path(work)
                    python, site, dependencies = _installed(run, stage, artifact, work, source_build, extras,
                                                            wheelhouse, full_pytest or bool(wheelhouse),
                                                            report=report, notebooks=notebooks, qualify=full_pytest)
                    if dependencies:
                        report[stage + 'dependencies'] = dependencies
                    run(stage + 'installed_metadata', [python, '-I', '-S', '-B', '-c', METADATA,
                                                       str(site), source_build], work)
                    if not stage:
                        report['provider_matrix'] = json.loads(run('provider_matrix',
                            [python, '-I', '-B', str(ROOT / 'scripts/installed_provider_matrix.py'), str(site)],
                            work, capture=True))
                    result = run(stage + 'installed_contract_smoke', [python, '-I', '-B',
                        str(ROOT / 'scripts/installed_contract_smoke.py'), str(site)], work, capture=True)
                    report[stage + 'installed_contract_smoke'] = json.loads(result)
                    record = work / 'release.json'
                    record.write_text(json.dumps(report[key]), encoding='utf-8')
                    arguments = ['--notebooks', str(notebooks), '--record', str(record)] if clean else []
                    catalog = run(stage + 'installed_example_catalog', [python, '-I', '-B',
                        str(ROOT / 'scripts/installed_examples_smoke.py'), str(site), str(ROOT), *arguments],
                        work, capture=True)
                    report[stage + 'installed_example_catalog'] = json.loads(catalog)
            if clean:
                verify_runs(report)
            if (clients(notebooks, source_commit)[0] != report['notebooks']
                    or digest(wheel) != report['release_wheel']['sha256']
                    or digest(sdist) != report['release_sdist']['sha256']):
                raise RuntimeError('A tested artifact changed during qualification.')
            report['source_unchanged'] = (implementation_identity() == source_build
                and _checkout() == (source_commit, clean, before))
            if not report['source_unchanged']:
                raise RuntimeError('Release inputs changed during qualification')
            if wheel_directory is not None:
                wheel_directory.mkdir(parents=True, exist_ok=True)
                for artifact in (wheel, sdist):
                    with artifact.open('rb') as packaged, (wheel_directory / artifact.name).open('xb') as destination:
                        copyfileobj(packaged, destination)
                copytree(notebooks, wheel_directory / 'notebooks')
        report['qualified'] = full_pytest and clean
        report['result'] = 'passed' if report['qualified'] else 'smoke_passed'
    except Exception as error:
        report['result'] = 'failed'
        report['error'] = str(error)
    finally:
        report['source_after_sha256'] = _checkout()[2]
        report['finished_at'] = datetime.now(timezone.utc).isoformat()
        report_path.parent.mkdir(parents=True, exist_ok=True)
        report_path.write_text(json.dumps(report, indent=2) + '\n', encoding='utf-8')
    return report


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--report', type=Path, default=ROOT / 'dist/release-check.json')
    parser.add_argument('--skip-pytest', action='store_true', help='Smoke check only. Never qualifies a release.')
    parser.add_argument('--wheel-directory', type=Path, help='Retain both artifacts and the tested notebooks.')
    parser.add_argument('--wheelhouse', type=Path, help='Resolve all dependencies locally without package indexes.')
    args = parser.parse_args()
    result = check(args.report, full_pytest=not args.skip_pytest, wheel_directory=args.wheel_directory,
                   wheelhouse=args.wheelhouse)
    print('Local release', result['result'])
    if result.get('error'):
        print(result['error'], file=sys.stderr)
    return result['result'] not in {'passed', 'smoke_passed'}


if __name__ == '__main__':
    raise SystemExit(main())
