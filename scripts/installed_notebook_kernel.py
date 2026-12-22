"""Check blank selection refusal and offline SDK previews on the installed interpreter.

This controller stays outside the installation. Each task gets a fresh IPython kernel,
a separate working directory and an empty data root. The source loader refuses a blank target, then this fixture
opens the installed SDK explicitly for the remainder of each preview. Full task execution is checked separately by the example catalog.
"""
from __future__ import annotations

import argparse
from hashlib import sha256
from importlib import import_module
import importlib.metadata as metadata
import json
import os
from pathlib import Path
import platform
import secrets
import subprocess
import sys
import tempfile


# Install observation in an isolated namespace after the Jupyter channels are ready.
# An attempted and swallowed failure still leaves a marker outside the data root.
GUARD = r'''
import re, sys
from pathlib import Path

def audit(event, args):
    blocked = event in {'socket.getaddrinfo', 'socket.gethostbyname', 'socket.connect',
                        'socket.gethostbyaddr', 'socket.sendto'}
    if event == 'import':
        blocked = str(args[0]).partition('.')[0] in {'pip', 'ensurepip'}
    if event in {'subprocess.Popen', 'os.system', 'os.exec', 'os.posix_spawn'}:
        blocked = re.search(r'\b(?:pip(?:\d+(?:\.\d+)*)?|ensurepip|conda|mamba|uv|git|curl|wget)\b',
                            str(args[:2]).lower()) is not None
    if blocked:
        Path(marker).write_text(event, encoding='utf-8')
        raise PermissionError('Unexpected network or provisioning attempt: ' + event)

assert not any(k == 'stratbox' or k.startswith('stratbox.') for k in sys.modules)
sys.addaudithook(audit)
'''


CHECK = '''
from importlib import metadata
from pathlib import Path
import sys
import stratbox
from stratbox.shared.build import implementation_identity

assert Path(sys.prefix).resolve() == Path(prefix).resolve()
assert Path.cwd() == Path(working).resolve()
assert Path(data_root).resolve() == Path(expected_root).resolve()
assert metadata.version('stratbox') == version
assert implementation_identity() == build
assert Path(stratbox.__file__).resolve().is_relative_to(Path(prefix).resolve())
for name, module in tuple(sys.modules.items()):
    if name.startswith('stratbox.'):
        location = getattr(module, '__file__', None)
        assert not location or Path(location).resolve().is_relative_to(Path(prefix).resolve()), name
assert preview is True and admission is not None and output is None and phase == 'previewed'
assert admission.plan.task == task and workspace_ready is False
assert installation['build_identity'] == build and installation['host_policy'] == 'offline'
if minimal:
    assert sorted(installation['extras']) == minimal
if task == 'kep2':
    assert any(item.target == 'rosstat.short_term_indicators' and item.action == 'missing'
               for item in admission.gaps)
'''


def _execute(kernel, code, label, *, silent=False):
    reply = kernel.execute_interactive(code, silent=silent, store_history=False,
                                       allow_stdin=False, timeout=180, output_hook=lambda message: None)
    content = reply['content']
    if content['status'] != 'ok':
        raise RuntimeError(f"{label}: {content.get('ename', content['status'])}: {content.get('evalue', '')}")


def _environment(work, root):
    clean = {k: v for k, v in os.environ.items()
             if not k.startswith(('STRATBOX_', 'PYTHON', 'JUPYTER_', 'IPYTHON', 'PIP_', 'COLAB_'))}
    clean.update(HOME=str(work), USERPROFILE=str(work), IPYTHONDIR=str(work / 'ipython'),
                 JUPYTER_RUNTIME_DIR=str(work / 'runtime'), JUPYTER_CONFIG_DIR=str(work / 'config'),
                 PIP_CONFIG_FILE=os.devnull, PIP_NO_INDEX='1', STRATBOX_HOST_POLICY='offline',
                 STRATBOX_PREVIEW_ONLY='1', STRATBOX_DATA_ROOT=str(root))
    return clean


def _exercise(work, cells, task, expected):
    from jupyter_client import BlockingKernelClient
    from jupyter_client.connect import write_connection_file

    connection, _ = write_connection_file(fname=str(work / 'connection.json'),
        ip='127.0.0.1', key=secrets.token_hex(32).encode())
    kernel = BlockingKernelClient(connection_file=connection)
    kernel.load_connection_file()
    root, working, marker = work / 'data root', work / 'empty cwd', work / 'blocked'
    working.mkdir()
    with (work / 'kernel.log').open('wb') as log:
        process = subprocess.Popen([sys.executable, '-I', '-B', '-m', 'ipykernel_launcher', '-f', connection],
                                   cwd=working, stdin=subprocess.DEVNULL, stdout=log, stderr=log,
                                   env=_environment(work, root))
        try:
            kernel.start_channels()
            kernel.wait_for_ready(timeout=60)
            _execute(kernel, f"exec({GUARD!r}, {{'marker': {str(marker)!r}}})", task, silent=True)
            scope = {'prefix': sys.prefix, 'expected_root': str(root), 'working': str(working),
                     'task': task, 'version': expected['version'], 'build': expected['build_identity'],
                     'minimal': expected['extras'] if expected['installation'] == 'name' else None}
            check = (f"exec({CHECK!r}, dict({scope!r}, preview=PREFLIGHT_ONLY, admission=preflight, "
                     "output=result, phase=client.phase, data_root=DATA_ROOT, installation=INSTALLATION, "
                     "workspace_ready=WORKSPACE_READY))")
            for run in ('cold', 'warm'):
                for index, code in enumerate(cells, start=1):
                    if index == 2:
                        # Production Jupyter requires a source tree and a destination.
                        # Exercise the rejection, then test the installed SDK separately.
                        code = (
                            f"try:\n    exec({code!r}, globals())\n"
                            "except RuntimeError as err:\n"
                            "    assert 'SHARED_DIRECTORY' in str(err), str(err)\n"
                            "else:\n    raise AssertionError('Blank shared directory accepted')\n"
                            "from stratbox.sdk import notebook\n"
                            "client = notebook.open_client(globals(), task=TASK, interface=1, revision=REVISION)"
                        )
                    _execute(kernel, code, f'{task} {run} cell {index}')
                _execute(kernel, check, f'{task} {run} postconditions', silent=True)
                if marker.exists():
                    raise RuntimeError('Unexpected operation during preview: ' + marker.read_text('utf-8'))
                if list(working.iterdir()):
                    raise RuntimeError('Preview wrote to the kernel working directory.')
                if root.exists() and any(root.rglob('*.zip')):
                    raise RuntimeError('Preview left a transfer archive in the data root.')
        finally:
            try:
                kernel.stop_channels()
            finally:
                if process.poll() is None:
                    process.terminate()
                    try:
                        process.wait(timeout=10)
                    except subprocess.TimeoutExpired:
                        process.kill()
                        process.wait()


def _client(work, notebooks, task, descriptor, expected):
    forwarded = work / 'forwarded'
    forwarded.mkdir()
    path = forwarded / 'Annual review \u2013 \u00c9tude.ipynb'
    raw = (notebooks / descriptor['filename']).read_bytes()
    if sha256(raw).hexdigest() != descriptor['sha256']:
        raise ValueError(f'{task}: client bytes changed before kernel execution.')
    path.write_bytes(raw)
    notebook = json.loads(path.read_bytes())
    cells = [cell for cell in notebook['cells'] if cell['cell_type'] == 'code']
    if (len(cells) != 5 or notebook['metadata']['stratbox']['task'] != task
            or any(cell['outputs'] or cell['execution_count'] is not None for cell in cells)):
        raise ValueError(f'{task}: expected five clean code cells.')
    try:
        path.chmod(0o444)
        forwarded.chmod(0o555)
        _exercise(work, [''.join(cell['source']) for cell in cells], task, expected)
        if list(forwarded.iterdir()) != [path] or path.read_bytes() != raw:
            raise RuntimeError('The forwarded notebook or its containing folder changed.')
    finally:
        forwarded.chmod(0o755)
        path.chmod(0o644)
    return dict(sha256=descriptor['sha256'], runs=2, cells=len(cells), phase='previewed',
                unchanged=True, blocked_attempts=0)


def qualify(notebooks, request):
    from stratbox.sdk.analytical.catalog import EXTRA_MODULES, TASKS
    from stratbox.shared.build import implementation_identity

    distribution = metadata.distribution('stratbox')
    installed = distribution.read_text('direct_url.json')
    if sys.version_info < (3, 11) or distribution.metadata['Requires-Python'] != '>=3.11':
        raise RuntimeError('Expected the supported interpreter and declared Python floor.')
    if any(d.metadata['Name'].lower() == 'pytest' for d in metadata.distributions()):
        raise RuntimeError('The target already contains test dependencies.')
    if distribution.version != request['version'] or implementation_identity() != request['build_identity']:
        raise RuntimeError('The installed build differs from the candidate.')
    if request['installation'] == 'name':
        if installed is not None:
            raise RuntimeError('Name-based installation has direct URL provenance.')
        archive_digest = None
    else:
        info = json.loads(installed or '{}').get('archive_info', {})
        archive_digest = info.get('hashes', {}).get('sha256') or info.get('hash', '').removeprefix('sha256=')
        if archive_digest != request['artifact_sha256']:
            raise RuntimeError('Installed archive differs from the candidate.')
    if request['installation'] == 'name':
        task, = request['clients']
        spec = TASKS[task]
        needed = spec.installation_extras(mode='offline', network='offline',
            formats=spec.defaults.get('format_preference'), profile=spec.defaults.get('profile'))
        if request['extras'] != sorted({'notebooks', *needed}):
            raise RuntimeError('The selected minimal task profile differs from the installed catalog.')
    for extra in request['extras']:
        for module in EXTRA_MODULES[extra]:
            import_module(module)
    runs = {}
    for task, descriptor in request['clients'].items():
        with tempfile.TemporaryDirectory(prefix='stratbox-forward-') as name:
            runs[task] = _client(Path(name).resolve(), notebooks, task, descriptor, request)
    return dict(installation=request['installation'], direct_url=installed is not None,
                installed_archive_sha256=archive_digest, build_identity=implementation_identity(),
                package_version=distribution.version, python=platform.python_version(),
                platform=platform.platform(), ipykernel=metadata.version('ipykernel'),
                jupyter_client=metadata.version('jupyter-client'), extras=request['extras'],
                clients=runs, scope='offline_preview', before_tests=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('notebooks', type=Path)
    parser.add_argument('request', type=Path)
    args = parser.parse_args()
    print(json.dumps(qualify(args.notebooks, json.loads(args.request.read_text('utf-8')))))


if __name__ == '__main__':
    main()
