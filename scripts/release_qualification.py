"""Same-byte client checks for the installed examples and release archive."""
from __future__ import annotations

from hashlib import sha256
import json
from pathlib import Path
import re


GENERATOR = Path(__file__).with_name('build_analytical_notebooks.py')
TASK_IDS = frozenset(('frank_rg', 'cbr_originals', 'dbf_csv', 'kep2', 'industry_apk',
                      'banking_forms', 'escrow_history', 'regional_mart'))


def digest(path):
    return sha256(Path(path).read_bytes()).hexdigest()


def clients(directory, revision):
    """Read each client once, binding its unique task and exact archive payload."""
    found, entries = {}, {}
    root = Path(directory)
    for path in sorted(root.glob('*.ipynb')):
        if path.is_symlink() or not path.is_file():
            raise ValueError('Expected regular notebook files.')
        raw = path.read_bytes()
        notebook = json.loads(raw)
        task = notebook['metadata']['stratbox']['task']
        if (task in found or task not in TASK_IDS or not re.fullmatch('[0-9a-f]{40}', revision)
                or notebook['metadata']['stratbox']['revision'] != revision):
            raise ValueError('Duplicate task, unexpected notebook or inconsistent source revision.')
        code = [cell for cell in notebook['cells'] if cell['cell_type'] == 'code']
        if len(code) != 5 or any(cell.get('outputs') or cell.get('execution_count') is not None for cell in code):
            raise ValueError('Expected a complete set of unexecuted notebook cells.')
        for cell in code:
            compile(''.join(cell['source']), cell['id'], 'exec')
        found[task] = {'filename': path.name, 'sha256': sha256(raw).hexdigest()}
        entries[path.name] = raw
    if set(found) != TASK_IDS:
        raise ValueError('Expected all eight analytical clients.')
    entries['README.md'] = (root / 'README.md').read_bytes()
    return {'generator_sha256': digest(GENERATOR), 'clients': found,
            'readme_sha256': sha256(entries['README.md']).hexdigest()}, entries


def verify_runs(report):
    """Require independent readback evidence from both installation entrances."""
    for prefix in ('', 'sdist_'):
        catalog = report[prefix + 'installed_example_catalog']
        if catalog['status'] != 'passed' or catalog['build_identity'] != report['source_build_identity']:
            raise ValueError('Installed example qualification failed.')
        runs = catalog['client_runs']
        expected = report['notebooks']['clients']
        artifact = report['release_sdist' if prefix else 'release_wheel']
        if not (set(runs) == set(expected) == TASK_IDS) or any(
                row['sha256'] != expected[task]['sha256'] or not row['reopened'] or not row['outputs']
                or row['archive_sha256'] != artifact['sha256'] or not row['verified']
                or row['runs'] < 2 or not row['zip_members'] for task, row in runs.items()):
            raise ValueError('Incomplete notebook execution or mismatched installation evidence.')

