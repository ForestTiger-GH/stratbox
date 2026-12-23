"""Bundle only qualified portable clients. Keep the release proof beside the archive."""
from __future__ import annotations

import argparse
import json
from pathlib import Path
import sys
from zipfile import ZIP_DEFLATED, ZipFile, ZipInfo

if not __package__:
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from scripts.release_qualification import clients, digest, verify_runs


def package(report, wheel: Path, archive: Path, *, notebooks=None):
    record = report.get('release_wheel') or {}
    source = report.get('release_sdist') or {}
    revision = record.get('source_revision')
    steps = report.get('steps') or []
    completed = {step['name'] for step in steps if step['exit_code'] == 0}
    gates = {'pytest', 'kernel_wheels', 'check_release_integrity', 'check_internal_imports', 'check_readme_links',
             'check_pinned_source_links', 'build', 'reference_assets', 'provider_matrix',
             'installed_example_catalog', 'sdist_installed_example_catalog',
             'installed_contract_smoke', 'sdist_installed_contract_smoke',
             'pip_check', 'sdist_pip_check', 'dependencies', 'sdist_dependencies'}
    if (report.get('result') != 'passed' or not report.get('source_unchanged')
            or report.get('mode') != 'qualification' or not gates <= completed
            or len(completed) != len(steps) or not report.get('qualified')
            or report.get('clean_inputs') is not True
            or not revision or revision != report.get('source_commit') or revision != source.get('source_revision')
            or not record.get('build_identity') or record['build_identity'] != report.get('source_build_identity')
            or record['build_identity'] != source.get('build_identity')
            or wheel.name != record.get('filename') or wheel.suffix != '.whl' or wheel.is_symlink()):
        raise ValueError('Expected a clean, qualified release report for this wheel.')
    if digest(wheel) != record.get('sha256'):
        raise ValueError('Wheel bytes differ from the qualified release.')
    sdist = wheel.parent / source['filename']
    if (sdist.parent != wheel.parent or sdist.is_symlink() or not sdist.name.endswith('.tar.gz')
            or digest(sdist) != source.get('sha256')):
        raise ValueError('Source distribution differs from the qualified release.')
    verified, entries = clients(notebooks or wheel.parent / 'notebooks', revision)
    if verified != report.get('notebooks'):
        raise ValueError('Generator or executed client bytes changed after qualification.')
    verify_runs(report)
    public = {key: report[key] for key in ('source_commit', 'source_build_identity', 'release_wheel',
              'release_sdist', 'notebooks', 'dependencies', 'sdist_dependencies', 'provider_matrix',
              'package_version', 'python', 'kernel_profiles', 'kernel_runs', 'qualification_scope',
              'steps', 'result', 'qualified')}
    public['client_runs'] = {name: report[stage + 'installed_example_catalog']['client_runs']
                             for name, stage in (('wheel', ''), ('sdist', 'sdist_'))}
    archive.parent.mkdir(parents=True, exist_ok=True)
    checksum = archive.with_name(archive.name + '.sha256')
    evidence = archive.with_name(archive.name + '.release.json')
    for path in (archive, checksum, evidence):
        if path.exists() or path.is_symlink():
            raise FileExistsError(path)
    created = []
    try:
        with ZipFile(archive, 'x') as bundle:
            created.append(archive)
            for name, payload in sorted(entries.items()):
                entry = ZipInfo(name)
                entry.create_system = 3
                entry.external_attr = 0o644 << 16
                bundle.writestr(entry, payload, compress_type=ZIP_DEFLATED)
        with ZipFile(archive) as bundle:
            if (bundle.namelist() != sorted(entries) or bundle.testzip()
                    or any(bundle.read(k) != v for k, v in entries.items())):
                raise ValueError('Release archive readback failed.')
        value = digest(archive)
        public['portable_archive'] = {'filename': archive.name, 'sha256': value}
        with evidence.open('x', encoding='utf-8') as proof:
            created.append(evidence)
            proof.write(json.dumps(public, sort_keys=True, indent=2) + '\n')
        with checksum.open('x', encoding='utf-8') as proof:
            created.append(checksum)
            proof.write(value + '  ' + archive.name + '\n')
    except BaseException:
        for path in reversed(created):
            path.unlink(missing_ok=True)
        raise
    return value


def package_sources(notebooks: Path, revision: str, archive: Path, *, trial: bool = False):
    """Check clean source clients and preserve the exact distributed bytes.

    This source-only path makes no claim of an installed runtime qualification.
    """
    from tempfile import TemporaryDirectory
    from scripts.build_analytical_notebooks import build
    if type(trial) is not bool:
        raise TypeError("Select the trial variant with a boolean.")
    _, entries = clients(notebooks, revision)
    with TemporaryDirectory() as work:
        reference = Path(work)
        build(reference, revision=revision, trial=trial)
        _, expected = clients(reference, revision)
        if (entries.keys() != expected.keys() or any(
                json.loads(raw) != json.loads(expected[name]) for name, raw in entries.items())
                or (notebooks / "README.md").read_text("utf-8") != (reference / "README.md").read_text("utf-8")):
            raise ValueError("Source clients differ from the approved generator.")
    archive.parent.mkdir(parents=True, exist_ok=True)
    created = False
    try:
        with ZipFile(archive, "x") as bundle:
            created = True
            for name in sorted(entries):
                bundle.writestr(ZipInfo("notebooks/" + name), entries[name], compress_type=ZIP_DEFLATED)
        with ZipFile(archive) as check:
            if (check.testzip() or check.namelist() != ["notebooks/" + k for k in sorted(entries)]
                    or any(check.read("notebooks/" + k) != v for k, v in entries.items())):
                raise ValueError("Source archive differs from the selected clients.")
    except BaseException:
        if created:
            archive.unlink(missing_ok=True)
        raise
    return digest(archive)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--source-revision')
    parser.add_argument('--trial', action='store_true', help='Verify the bounded source notebook set.')
    for name in ('report', 'wheel', 'archive', 'notebooks'):
        parser.add_argument('--' + name, type=Path, required=name == 'archive')
    args = parser.parse_args()
    if args.source_revision is not None:
        if not args.notebooks or args.report or args.wheel:
            parser.error('Choose the source revision, notebooks and archive together.')
        sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
        print(package_sources(args.notebooks, args.source_revision, args.archive, trial=args.trial))
        return
    if args.trial:
        parser.error('--trial requires --source-revision.')
    if not args.report or not args.wheel:
        parser.error('Supply the installed qualification report and wheel together.')
    print(package(json.loads(args.report.read_text('utf-8')), args.wheel, args.archive,
                  notebooks=args.notebooks))


if __name__ == '__main__':
    main()
