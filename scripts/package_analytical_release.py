"""Pair a locally qualified wheel with clients generated for that exact source commit."""
from __future__ import annotations

import argparse
from hashlib import sha256
import json
from pathlib import Path
import tempfile
from zipfile import ZIP_DEFLATED, ZipFile, ZipInfo

if __package__:
    from .build_analytical_notebooks import build
else:
    from build_analytical_notebooks import build


def package(report, wheel: Path, archive: Path, *, guide: Path | None = None):
    record = report.get('release_wheel') or {}
    revision = record.get('source_revision')
    if (report.get('result') != 'passed' or not report.get('source_unchanged')
            or not revision or revision != report.get('source_commit')
            or not record.get('build_identity') or record['build_identity'] != report.get('source_build_identity')
            or wheel.name != record.get('filename') or wheel.suffix != '.whl'):
        raise ValueError('Expected a clean, qualified release report for this wheel.')
    body = wheel.read_bytes()
    if sha256(body).hexdigest() != record.get('sha256'):
        raise ValueError('Wheel bytes differ from the qualified release.')
    entries = {'local/' + wheel.name: body,
               'local/release.json': (json.dumps(record, sort_keys=True, indent=2) + '\n').encode()}
    if guide:
        entries['START_RU.md'] = guide.read_bytes()
    with tempfile.TemporaryDirectory() as work:
        for path in build(work, revision=revision):
            payload = path.read_bytes()
            if path.suffix == '.ipynb':
                notebook = json.loads(payload)
                if notebook['metadata']['stratbox']['revision'] != revision:
                    raise ValueError('Inconsistent notebook revision.')
                for cell in notebook['cells']:
                    if cell['cell_type'] == 'code':
                        compile(''.join(cell['source']), cell['id'], 'exec')
            entries[path.name] = payload
    archive.parent.mkdir(parents=True, exist_ok=True)
    with ZipFile(archive, 'x') as bundle:
        for name, payload in sorted(entries.items()):
            entry = ZipInfo(name)
            entry.create_system = 3
            entry.external_attr = 0o644 << 16
            bundle.writestr(entry, payload, compress_type=ZIP_DEFLATED)
    with ZipFile(archive) as bundle:
        if bundle.testzip() or any(bundle.read(k) != v for k, v in entries.items()):
            raise ValueError('Release archive readback failed.')
    return sha256(archive.read_bytes()).hexdigest()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ('report', 'wheel', 'archive', 'guide'):
        parser.add_argument('--' + name, type=Path, required=name != 'guide')
    args = parser.parse_args()
    print(package(json.loads(args.report.read_text('utf-8')), args.wheel, args.archive, guide=args.guide))


if __name__ == '__main__':
    main()
