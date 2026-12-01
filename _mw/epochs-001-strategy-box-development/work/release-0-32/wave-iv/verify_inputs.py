"""Verify exact frozen executable inputs and nested native evidence references."""
from __future__ import annotations

from hashlib import sha256
import json
from pathlib import Path
import subprocess

ROOT = Path(__file__).resolve().parents[5]
WORK = Path(__file__).resolve().parent


def current_files():
    names = subprocess.check_output(['git', 'ls-files', '-co', '--exclude-standard'], cwd=ROOT, text=True).splitlines()
    return {name: sha256((ROOT / name).read_bytes()).hexdigest()
        for name in sorted(set(names)) if (ROOT / name).is_file()
        and (name.startswith(('src/', 'scripts/', 'tests/', 'examples/'))
             or name in ('pyproject.toml', 'MANIFEST.in'))
        and '__pycache__' not in Path(name).parts}


def verify_frozen_inputs():
    frozen = json.loads((WORK / 'evidence/final/source-freeze.json').read_text())
    actual = current_files()
    if actual != frozen['files']:
        changes = sorted(name for name in set(actual) | set(frozen['files'])
            if actual.get(name) != frozen['files'].get(name))
        raise ValueError('Frozen executable, test, example or package inputs changed: ' + ', '.join(changes))
    return frozen


def verify_entry(entry):
    name = entry.get('path', entry.get('native_path', entry.get('nativepath')))
    if not name or not entry.get('sha256'):
        raise ValueError('A nested evidence reference lacks an exact path and SHA256.')
    path = (WORK / name).resolve()
    if not path.is_relative_to(WORK.resolve()) or not path.is_file():
        raise ValueError('A nested native evidence reference is unavailable or outside Work: ' + str(name))
    if sha256(path.read_bytes()).hexdigest() != entry['sha256']:
        raise ValueError('Nested native evidence content changed: ' + str(name))
    return path


def verify_native_reports(definitions):
    for definition in definitions.values():
        path = verify_entry(definition)
        report = json.loads(path.read_text())
        for entry in report.get('native_reports', []):
            nested = verify_entry(entry)
            if nested.suffix != '.json':
                continue
            document = json.loads(nested.read_text())
            if document.get('schema') == 'stratbox.wave-iv-source-transfer/1':
                for part in ('transfers', 'fresh_validations'):
                    for witness in document.get(part, []):
                        verify_entry(witness)
