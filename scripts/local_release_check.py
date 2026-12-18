"""Local structural, behavioral and installed-distribution acceptance; no remote workflows."""
from __future__ import annotations

import argparse
from datetime import datetime, timezone
from hashlib import sha256
import json
from pathlib import Path
from shutil import copyfileobj
import subprocess
import sys
import tempfile

if __package__:
    from .qualification_inventory import source_digest
else:
    from qualification_inventory import source_digest

ROOT = Path(__file__).resolve().parents[1]
PACKAGE_INPUTS = ('src/stratbox', 'README.md', 'pyproject.toml', 'MANIFEST.in')


def _checkout():
    commit = subprocess.run(['git', 'rev-parse', 'HEAD'], cwd=ROOT, capture_output=True,
                            text=True, check=True).stdout.strip()
    changes = subprocess.run(['git', 'status', '--porcelain', '--untracked-files=normal',
                              '--', *PACKAGE_INPUTS], cwd=ROOT, capture_output=True,
                             text=True, check=True).stdout
    return commit, not changes


def check(report_path: Path, *, full_pytest=True, wheel_directory: Path | None = None):
    # The interpreter may also own an editable installation of the comparison
    # baseline. Select the checkout being packaged before measuring identity.
    source = ROOT / 'src'
    sys.path.insert(0, str(source))
    import stratbox
    if not Path(stratbox.__file__).resolve().is_relative_to(source):
        raise RuntimeError('Release qualification imported a different source checkout')
    from stratbox.shared.build import implementation_identity
    source_build = implementation_identity()
    report={'started_at':datetime.now(timezone.utc).isoformat(),'steps':[],'result':'incomplete'}
    report['source_build_identity'] = source_build
    report['source_before_sha256'] = source_digest(ROOT)
    source_commit, clean_package_inputs = _checkout()
    report['source_commit'] = source_commit
    def run(name,args,cwd=ROOT,*,capture=False):
        process=subprocess.run(args,cwd=cwd,check=False,capture_output=capture,text=capture)
        report['steps'].append({'name':name,'exit_code':process.returncode})
        if process.returncode:
            if capture:
                print(process.stdout)
                print(process.stderr, file=sys.stderr)
            raise RuntimeError(name+' failed')
        return process.stdout if capture else None
    try:
        for name in ('check_release_integrity','check_internal_imports','check_readme_links',
                     'check_pinned_source_links'):
            run(name,[sys.executable,'-B','scripts/'+name+'.py'])
        run('reference_assets',[sys.executable,'-B','scripts/reference_assets.py','--reference','all'])
        if full_pytest:
            run('population_acceptance', [sys.executable, '-B', '-m', 'pytest', '-q', '-n', '0',
                                          '--tb=short', '-s', 'tests/integration/space/test_population_records.py',
                                          'tests/integration/space/test_population_consumers.py',
                                          'tests/actions_target/test_data_space_routes.py',
                                          'tests/unit/domains/test_lifecycle_passports.py',
                                          'tests/domains_target/rosstat/test_publications.py',
                                          'tests/domains_target/rosstat/test_tables.py',
                                          'tests/integration/space/test_regional_prepare.py',
                                          'tests/integration/space/test_regional_online.py',
                                          'tests/integration/space/test_regional_scope.py',
                                          'tests/integration/space/test_regional_manual.py',
                                          'tests/integration/space/test_population_corpus.py'])
            run('pytest',[sys.executable,'-B','-m','pytest','-q'])
        with tempfile.TemporaryDirectory(prefix='stratbox-release-') as temporary:
            directory=Path(temporary)
            dist=directory/'dist'
            run('build',[sys.executable,'-B','-m','build','--no-isolation','--outdir',str(dist)])
            wheels=list(dist.glob('*.whl'));sources=list(dist.glob('*.tar.gz'))
            if len(wheels)!=1 or len(sources)!=1:
                raise RuntimeError('Expected one wheel and one source archive')
            wheel = wheels[0]
            wheel_record = {'filename': wheel.name, 'sha256': sha256(wheel.read_bytes()).hexdigest(),
                            'build_identity': source_build}
            for artifact in (*wheels,*sources):
                run('archive:'+artifact.name,[sys.executable,'scripts/inspect_reference_wheel.py',str(artifact)])
            installed=directory/'installed'
            run('install',[sys.executable,'-m','pip','install','--no-deps','--disable-pip-version-check','--target',str(installed),str(wheels[0])])
            code='''
import sys
sys.path.insert(0,sys.argv[1])
from stratbox.actions.catalog import standard_action_catalog
from stratbox.actions.catalog.domains import load_domains
from stratbox.sdk import StrategyBox
from stratbox.shared.reference.assets import load_reference
from stratbox.shared.build import implementation_identity
assert implementation_identity() == sys.argv[2]
assert standard_action_catalog().definitions
assert len(load_domains().domains)==5
for family in ('banks','geography','okved2'):
    load_reference('stratbox.shared.reference.'+family).validate_all()
with StrategyBox() as box:
    assert box.discover(kind='command',limit=1).entries
'''
            run('installed_metadata',[sys.executable,'-I','-S','-B','-c',code,str(installed),source_build],directory)
            run('zip_metadata',[sys.executable,'-I','-S','-B','-c',code,str(wheels[0]),source_build],directory)
            installed_report=run('installed_contract_smoke',[sys.executable,'-I','-B',
                str(ROOT/'scripts/installed_contract_smoke.py'),str(installed)],directory,capture=True)
            report['installed_contract_smoke']=json.loads(installed_report)
            catalog_examples=run('installed_example_catalog',[sys.executable,'-I','-B',
                str(ROOT/'scripts/installed_examples_smoke.py'),str(installed),str(ROOT)],
                directory,capture=True)
            report['installed_example_catalog']=json.loads(catalog_examples)

            # Exercise the source-archive installation entrance separately from
            # the wheel which the build frontend already produced from it.
            sdist_installed=directory/'sdist-installed'
            run('sdist_install',[sys.executable,'-m','pip','install','--no-deps',
                '--no-build-isolation','--disable-pip-version-check','--target',
                str(sdist_installed),str(sources[0])])
            run('sdist_installed_metadata',[sys.executable,'-I','-S','-B','-c',
                code,str(sdist_installed),source_build],directory)
            sdist_report=run('sdist_installed_contract_smoke',[sys.executable,'-I','-B',
                str(ROOT/'scripts/installed_contract_smoke.py'),str(sdist_installed)],
                directory,capture=True)
            report['sdist_installed_contract_smoke']=json.loads(sdist_report)
            catalog_examples=run('sdist_installed_example_catalog',[sys.executable,'-I','-B',
                str(ROOT/'scripts/installed_examples_smoke.py'),str(sdist_installed),str(ROOT)],
                directory,capture=True)
            report['sdist_installed_example_catalog']=json.loads(catalog_examples)
            report['source_after_sha256'] = source_digest(ROOT)
            report['source_unchanged'] = (implementation_identity() == source_build
                and report['source_before_sha256'] == report['source_after_sha256'])
            if not report['source_unchanged']:
                raise RuntimeError('Source build changed during release qualification')
            # A tested dirty build has a content identity but cannot claim to be an exact Git revision.
            if clean_package_inputs and _checkout() == (source_commit, True):
                wheel_record['source_revision'] = source_commit
            if wheel_directory is not None:
                wheel_directory.mkdir(parents=True, exist_ok=True)
                with wheel.open('rb') as packaged, (wheel_directory / wheel.name).open('xb') as destination:
                    copyfileobj(packaged, destination)
        report['release_wheel'] = wheel_record
        report['result']='passed'
    except Exception as error:
        report['result']='failed';report['error']=str(error)
    finally:
        report['source_after_sha256'] = source_digest(ROOT)
        report['finished_at']=datetime.now(timezone.utc).isoformat()
        report_path.parent.mkdir(parents=True,exist_ok=True)
        report_path.write_text(json.dumps(report,indent=2)+'\n')
    return report


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--report',type=Path,default=ROOT/'_mw/epochs-001-strategy-box-development/refactoring/standard-commands/release-check.json')
    parser.add_argument('--skip-pytest',action='store_true')
    parser.add_argument('--wheel-directory', type=Path, help='Keep the verified wheel in this directory.')
    args=parser.parse_args()
    result=check(args.report, full_pytest=not args.skip_pytest, wheel_directory=args.wheel_directory)
    print('Local release:',result['result'])
    if result.get('error'):
        print(result['error'], file=sys.stderr)
    return result['result']!='passed'


if __name__=='__main__':
    raise SystemExit(main())
