"""Independently verify the one permitted freeze03 -> freeze04 test correction."""
from datetime import datetime, timezone
import difflib
from hashlib import sha256
import json
import os
from pathlib import Path
import stat
import subprocess
import sys


BASE = Path('/workspace/scratch/aa1669862b46')
EVIDENCE = BASE / 'evidence'
BEFORE = BASE / 'stratbox'
AFTER = BASE / 'qualification-final-04'
ALLOWED = 'tests/core_target/test_payload_preparation_reuse.py'
SCOPES = ('src/', 'scripts/', 'tests/', 'examples/')
REPORT = EVIDENCE / 'test-only-equivalence-03-04.json'


def selected(name):
    return name == 'pyproject.toml' or name.startswith(SCOPES)


def snapshot(root):
    output = subprocess.check_output(
        ['git', 'ls-files', '-co', '-z', '--exclude-standard'], cwd=root)
    names = sorted({name.decode('utf-8') for name in output.split(b'\0') if name})
    result = {}
    for name in names:
        if not selected(name):
            continue
        path = root / name
        metadata = path.lstat()
        if not path.is_file():
            raise AssertionError('Scoped inventory contains a non-file: ' + name)
        data = path.read_bytes()
        result[name] = {
            'data': data,
            'sha256': sha256(data).hexdigest(),
            'bytes': len(data),
            'kind': 'symlink' if stat.S_ISLNK(metadata.st_mode) else 'regular',
            'link_target': os.readlink(path) if stat.S_ISLNK(metadata.st_mode) else None,
            'executable': bool(metadata.st_mode & 0o111),
        }
    return result


def group_hash(inventory, predicate):
    digest = sha256()
    for name, item in sorted(inventory.items()):
        if predicate(name):
            digest.update(name.encode('utf-8') + b'\0')
            digest.update(item['data'])
    return digest.hexdigest()


def identity(root):
    command = '''
import json
from pathlib import Path
import subprocess
from scripts.benchmark_state_evidence import _tree_identity
from stratbox.shared.build import implementation_identity
print(json.dumps({
    'executable_tree_sha256': _tree_identity(Path.cwd()),
    'implementation_identity': implementation_identity(),
    'git_revision': subprocess.check_output(['git','rev-parse','HEAD'], text=True).strip(),
}))
'''
    env = dict(os.environ, PYTHONPATH=str(root / 'src') + os.pathsep + str(root))
    return json.loads(subprocess.check_output(
        [sys.executable, '-B', '-c', command], cwd=root, env=env, text=True))


def main():
    if REPORT.exists():
        raise FileExistsError(REPORT)
    before, after = snapshot(BEFORE), snapshot(AFTER)
    if set(before) != set(after):
        raise AssertionError({'added': sorted(set(after) - set(before)),
            'deleted': sorted(set(before) - set(after))})
    changed = [name for name in before if before[name] != after[name]]
    if changed != [ALLOWED]:
        raise AssertionError({'unexpected_differences': changed})
    for name in before:
        for key in ('kind', 'link_target', 'executable'):
            if before[name][key] != after[name][key]:
                raise AssertionError('File metadata changed: ' + name + ':' + key)

    before_identity, after_identity = identity(BEFORE), identity(AFTER)
    freezes = [json.loads((EVIDENCE / name).read_text()) for name in
        ('source-freeze-03.json', 'source-freeze-04.json')]
    for inventory, observed, freeze in zip((before, after),
            (before_identity, after_identity), freezes, strict=True):
        executable_hash = group_hash(inventory,
            lambda name: name.startswith(('src/', 'scripts/', 'tests/')) or name == 'pyproject.toml')
        assert executable_hash == observed['executable_tree_sha256']
        for key in ('executable_tree_sha256', 'implementation_identity', 'git_revision'):
            assert observed[key] == freeze[key], (key, observed[key], freeze[key])
        examples_hash = group_hash(inventory, lambda name: name.startswith('examples/'))
        assert examples_hash == freeze['examples_tree_sha256']
        observed['examples_tree_sha256'] = examples_hash
    assert before_identity['implementation_identity'] == after_identity['implementation_identity']
    assert before_identity['executable_tree_sha256'] != after_identity['executable_tree_sha256']
    assert after[ALLOWED]['sha256'] == freezes[1]['test_sha256']

    groups = {}
    for group in ('src', 'scripts', 'examples', 'pyproject.toml'):
        predicate = (lambda name: name == 'pyproject.toml') if group == 'pyproject.toml' else (
            lambda name, prefix=group + '/': name.startswith(prefix))
        left, right = group_hash(before, predicate), group_hash(after, predicate)
        assert left == right, group
        groups[group] = {'before_sha256': left, 'after_sha256': right, 'unchanged': True,
            'file_count': sum(predicate(name) for name in before)}

    diff = ''.join(difflib.unified_diff(
        before[ALLOWED]['data'].decode('utf-8').splitlines(keepends=True),
        after[ALLOWED]['data'].decode('utf-8').splitlines(keepends=True),
        fromfile='freeze03/' + ALLOWED, tofile='freeze04/' + ALLOWED))
    assert diff
    # Detect modifications during this independent observation, including test-only edits.
    assert snapshot(BEFORE) == before
    assert snapshot(AFTER) == after
    assert identity(BEFORE) == {k: v for k, v in before_identity.items() if k != 'examples_tree_sha256'}
    assert identity(AFTER) == {k: v for k, v in after_identity.items() if k != 'examples_tree_sha256'}

    report = {
        'schema': 'stratbox.test-only-equivalence/1',
        'status': 'verified',
        'created_at': datetime.now(timezone.utc).isoformat(),
        'before': {'root': str(BEFORE), 'freeze': 3, **before_identity},
        'after': {'root': str(AFTER), 'freeze': 4, **after_identity},
        'production_groups': groups,
        'differences': [{'path': ALLOWED, 'before_sha256': before[ALLOWED]['sha256'],
            'after_sha256': after[ALLOWED]['sha256'], 'unified_diff': diff}],
        'test_tree': {
            'before_sha256': group_hash(before, lambda name: name.startswith('tests/')),
            'after_sha256': group_hash(after, lambda name: name.startswith('tests/')),
            'file_count': sum(name.startswith('tests/') for name in before),
        },
        'inventory_basis': {
            'command': ['git', 'ls-files', '-co', '-z', '--exclude-standard'],
            'scope': ['src/**', 'scripts/**', 'tests/**', 'examples/**', 'pyproject.toml'],
            'mutable_outside_scope': ['docs/**', '_mw/**'],
            'group_hash_algorithm': 'SHA256 of sorted UTF-8 relative path, NUL, exact file bytes for each file',
            'path_sets_equal': True, 'file_metadata_equal': True,
            'unchanged_during_verification': True, 'file_count': len(before),
            'added': [], 'deleted': [],
        },
        'inventory': [{
            'path': name, 'before_sha256': before[name]['sha256'],
            'after_sha256': after[name]['sha256'],
            'before_bytes': before[name]['bytes'], 'after_bytes': after[name]['bytes'],
        } for name in before],
        'justification': (
            'The original test signalled that the second thread had entered before that thread '
            'actually pinned the shared OwnedEntry. Under concurrent qualification, releasing '
            'the first staging and caller owners could therefore precede the second acquisition. '
            'The corrected test observes the existing ownership-pin operation, waits for two '
            'distinct temporary preparation owners, and verifies that the second call remains '
            'pending before releasing the caller. It strengthens the ownership assertions. '
            'Production code, measurement scripts, examples and project configuration are byte-identical.'),
        'allowed_evidence_composition': (
            'Freeze03 production measurements may be combined with freeze04 full-suite qualification '
            'only through these two exact aggregate executable hashes and this one exact test diff. '
            'Both original executable hashes remain part of the evidence; this bridge is not a '
            'claim that the complete test trees are byte-identical.'),
        'verification_script': str(Path(__file__).resolve()),
        'verification_script_sha256': sha256(Path(__file__).read_bytes()).hexdigest(),
    }
    with REPORT.open('x', encoding='utf-8') as stream:
        json.dump(report, stream, indent=2, sort_keys=True)
        stream.write('\n')
    print(json.dumps({'path': str(REPORT), 'status': report['status'],
        'inventory_files': len(before), 'differences': [ALLOWED],
        'before': before_identity, 'after': after_identity,
        'report_sha256': sha256(REPORT.read_bytes()).hexdigest()}, indent=2))


if __name__ == '__main__':
    main()
