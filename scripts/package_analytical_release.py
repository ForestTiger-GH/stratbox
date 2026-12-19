"""Bundle the exact notebook bytes exercised on both qualified distributions."""
from __future__ import annotations

import argparse
from hashlib import sha256
import json
from pathlib import Path
import sys
from zipfile import ZIP_DEFLATED, ZipFile, ZipInfo

if not __package__:
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from scripts.release_qualification import clients, digest, verify_runs


def package(report, wheel: Path, archive: Path, *, guide: Path | None = None, notebooks=None):
    record = report.get('release_wheel') or {}
    source = report.get('release_sdist') or {}
    revision = record.get('source_revision')
    steps = report.get('steps') or []
    completed = {step['name'] for step in steps if step['exit_code'] == 0}
    gates = {'pytest', 'check_release_integrity', 'check_internal_imports', 'check_readme_links',
             'check_pinned_source_links', 'build', 'reference_assets', 'provider_matrix',
             'installed_example_catalog', 'sdist_installed_example_catalog',
             'installed_contract_smoke', 'sdist_installed_contract_smoke',
             'pip_check', 'sdist_pip_check', 'dependencies', 'sdist_dependencies'}
    if (report.get('result') != 'passed' or not report.get('source_unchanged')
            or report.get('mode') != 'qualification' or not gates <= completed
            or len(completed) != len(steps) or not report.get('qualified')
            or not revision or revision != report.get('source_commit') or revision != source.get('source_revision')
            or not record.get('build_identity') or record['build_identity'] != report.get('source_build_identity')
            or record['build_identity'] != source.get('build_identity')
            or wheel.name != record.get('filename') or wheel.suffix != '.whl'):
        raise ValueError('Expected a clean, qualified release report for this wheel.')
    body = wheel.read_bytes()
    if sha256(body).hexdigest() != record.get('sha256'):
        raise ValueError('Wheel bytes differ from the qualified release.')
    sdist = wheel.parent / source['filename']
    if (sdist.parent != wheel.parent or not sdist.name.endswith('.tar.gz')
            or digest(sdist) != source.get('sha256')):
        raise ValueError('Source distribution differs from the qualified release.')
    verified, entries = clients(notebooks or wheel.parent / 'notebooks', revision)
    if verified != report.get('notebooks'):
        raise ValueError('Generator or executed client bytes changed after qualification.')
    verify_runs(report)
    public = {key: report[key] for key in ('source_commit', 'source_build_identity', 'release_wheel',
              'release_sdist', 'notebooks', 'dependencies', 'sdist_dependencies', 'provider_matrix',
              'steps', 'result', 'qualified')}
    entries.update({'local/' + wheel.name: body,
                    'local/release.json': (json.dumps(public, sort_keys=True, indent=2) + '\n').encode()})
    if guide:
        entries['START.md'] = guide.read_bytes()
    archive.parent.mkdir(parents=True, exist_ok=True)
    checksum = archive.with_name(archive.name + '.sha256')
    if checksum.exists():
        raise FileExistsError(checksum)
    with ZipFile(archive, 'x') as bundle:
        for name, payload in sorted(entries.items()):
            entry = ZipInfo(name)
            entry.create_system = 3
            entry.external_attr = 0o644 << 16
            bundle.writestr(entry, payload, compress_type=ZIP_DEFLATED)
    with ZipFile(archive) as bundle:
        if bundle.testzip() or any(bundle.read(k) != v for k, v in entries.items()):
            raise ValueError('Release archive readback failed.')
    value = digest(archive)
    with checksum.open('x', encoding='utf-8') as proof:
        proof.write(value + '  ' + archive.name + '\n')
    return value


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ('report', 'wheel', 'archive', 'guide', 'notebooks'):
        parser.add_argument('--' + name, type=Path, required=name not in ('guide', 'notebooks'))
    args = parser.parse_args()
    print(package(json.loads(args.report.read_text('utf-8')), args.wheel, args.archive,
                  guide=args.guide, notebooks=args.notebooks))


if __name__ == '__main__':
    main()
