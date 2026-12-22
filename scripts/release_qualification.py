"""Same-byte client checks for the installed examples and release archive."""
from __future__ import annotations

from email.parser import BytesParser
from hashlib import sha256
import json
from pathlib import Path
import re
from tarfile import open as open_tar
from zipfile import ZipFile


GENERATOR = Path(__file__).with_name('build_analytical_notebooks.py')
TASK_IDS = frozenset(('frank_rg', 'cbr_originals', 'dbf_csv', 'kep2', 'industry_apk',
                      'banking_forms', 'escrow_history', 'regional_mart'))


def digest(path):
    return sha256(Path(path).read_bytes()).hexdigest()


def validate_template(notebook):
    """Check all JSON fields, including material a rendered notebook can hide."""
    metadata = notebook["metadata"]
    if (notebook.get("nbformat") != 4 or notebook.get("nbformat_minor") != 5
            or type(metadata["stratbox"].get("default_parallelism")) is not int
            or set(notebook) != {"metadata", "cells", "nbformat", "nbformat_minor"}
            or metadata.get("colab") != {"provenance": []}
            or set(metadata) != {"kernelspec", "language_info", "colab", "stratbox"}
            or metadata["kernelspec"] != dict(name="python3", display_name="Python 3", language="python")
            or metadata["language_info"] != {"name": "python"}
            or set(metadata["stratbox"]) != {"task", "revision", "default_parallelism"}
            or len(notebook["cells"]) != 13):
        raise ValueError("Unexpected client metadata.")
    for index, cell in enumerate(notebook["cells"], 1):
        fields = {"cell_type", "id", "metadata", "source"}
        kind = "code" if index > 1 and index % 2 else "markdown"
        if kind == "code":
            fields.update(("outputs", "execution_count"))
        if (set(cell) != fields or cell["metadata"] != {} or cell["cell_type"] != kind
                or type(cell["source"]) is not list or any(type(line) is not str for line in cell["source"])
                or (kind == "code" and (cell["outputs"] != [] or cell["execution_count"] is not None))
                or cell["id"] != f"{metadata['stratbox']['task']}-{index:02}"):
            raise ValueError("Unexpected client cell.")
        content = "".join(cell["source"])
        clean = content.replace("https://codeload.github.com/ForestTiger-GH/stratbox/zip/", "")
        if re.search(r"(?i)(?:https?|ssh|smb|file)://[a-z0-9_]|[a-z0-9._-]+@[a-z0-9._-]+[:/]|"
                     r"(?m:^\s*[a-z0-9_]*(?:token|password)\s*=\s*['\"][^'\"\n]+['\"])", clean):
            raise ValueError("Unexpected endpoint or credential in a client.")


def clients(directory, revision):
    """Read each client once, binding its unique task and exact archive payload."""
    found, entries = {}, {}
    root = Path(directory)
    for path in sorted(root.glob('*.ipynb')):
        if path.is_symlink() or not path.is_file():
            raise ValueError('Expected regular notebook files.')
        raw = path.read_bytes()
        notebook = json.loads(raw)
        validate_template(notebook)
        task = notebook['metadata']['stratbox']['task']
        if ('\\' in path.name or ':' in path.name or any(ord(char) < 32 for char in path.name)
                or task in found or task not in TASK_IDS or not re.fullmatch('[0-9a-f]{40}', revision)
                or notebook['metadata']['stratbox']['revision'] != revision):
            raise ValueError('Duplicate task, unexpected notebook or inconsistent source revision.')
        code = [cell for cell in notebook['cells'] if cell['cell_type'] == 'code']
        if len(code) != 6 or any(cell.get('outputs') or cell.get('execution_count') is not None for cell in code):
            raise ValueError('Expected a complete set of unexecuted notebook cells.')
        for cell in code:
            compile(''.join(cell['source']), cell['id'], 'exec')
        found[task] = {'filename': path.name, 'sha256': sha256(raw).hexdigest()}
        entries[path.name] = raw
    if set(found) != TASK_IDS:
        raise ValueError('Expected all eight analytical clients.')
    readme = root / 'README.md'
    if readme.is_symlink() or not readme.is_file():
        raise ValueError('Expected the generated client guide.')
    return {'generator_sha256': digest(GENERATOR), 'clients': found,
            'readme_sha256': digest(readme)}, entries


def verify_runs(report):
    """Require independent readback evidence from both installation entrances."""
    if report.get('mode') == 'qualification':
        verify_kernel_runs(report)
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


def check_artifacts(wheel, sdist, version):
    """Check the actual metadata and interpreter compatibility of both artifacts."""
    from packaging.tags import sys_tags
    from packaging.utils import parse_wheel_filename

    project, release, _, tags = parse_wheel_filename(wheel.name)
    if project != 'stratbox' or str(release) != version or tags.isdisjoint(sys_tags()):
        raise ValueError('The release wheel does not match the project, version or runtime.')
    with ZipFile(wheel) as archive:
        wheel_info, = (name for name in archive.namelist() if name.endswith('.dist-info/METADATA'))
        package = archive.read(wheel_info)
    with open_tar(sdist, 'r:gz') as archive:
        info, = (item for item in archive if item.name.count('/') == 1
                 and item.name.endswith('/PKG-INFO') and item.isfile())
        source = archive.extractfile(info).read()
    for payload in (package, source):
        fields = BytesParser().parsebytes(payload, headersonly=True)
        if (fields['Name'] != 'stratbox' or fields['Version'] != version
                or fields['Requires-Python'] != '>=3.11'
                or 'kernel-test' not in fields.get_all('Provides-Extra', [])):
            raise ValueError('Release metadata differs from the Python or kernel dependency contract.')


def verify_kernel_runs(report):
    """Distinguish direct archive proof from a named install of the same build."""
    expected = report['notebooks']['clients']
    profiles = report['kernel_profiles']
    evidence = report['kernel_runs']
    named = {'name_' + task: task for task in TASK_IDS}
    if set(expected) != TASK_IDS or set(profiles) != TASK_IDS or set(evidence) != {'wheel', 'sdist', *named}:
        raise ValueError('Expected two full and eight minimal kernel results.')
    steps = [step['name'] for step in report['steps'] if step['exit_code'] == 0]
    for key, run in evidence.items():
        minimal = key in named
        task_ids = {named[key]} if minimal else TASK_IDS
        stage = '' if key == 'wheel' else key + '_'
        proof = None if minimal else report['release_' + key]['sha256']
        extras = profiles[named[key]] if minimal else report[stage + 'dependencies']['extras']
        order = [stage + action for action in ('venv', 'install_clients', 'client_pip_check', 'kernel_preview')]
        if not minimal:
            order.append(stage + 'install_tests')
        if (not set(order).issubset(steps) or sorted(order, key=steps.index) != order
                or run['installation'] != ('name' if minimal else key)
                or run['installed_archive_sha256'] != proof or run['direct_url'] is not (not minimal)
                or run['build_identity'] != report['source_build_identity']
                or run['package_version'] != report['package_version']
                or run['python'] != report['python'] or not run['platform']
                or not run['ipykernel'] or not run['jupyter_client']
                or 'notebooks' not in extras or 'test' in extras or run['extras'] != extras
                or run['before_tests'] is not True or run['scope'] != 'offline_preview'
                or set(run['clients']) != task_ids):
            raise ValueError('Missing or inconsistent installed kernel evidence: ' + key)
        for task, row in run['clients'].items():
            if (row['sha256'] != expected[task]['sha256'] or row['cells'] != 6
                    or row['unchanged'] is not True or row['runs'] != 2 or row['phase'] != 'previewed'
                    or row['blocked_attempts'] != 0):
                raise ValueError('Incomplete forwarded notebook evidence: ' + task)
