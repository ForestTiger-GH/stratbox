"""Verify retained test bytes and optionally reconstruct both frozen tree hashes."""
import argparse
import difflib
from hashlib import sha256
import json
from pathlib import Path
import subprocess


MANIFEST_SHA256 = '4bd7b1d1ba42242c479e811d6408e6c515c515d4ae5ecb1897ac4409cb034e50'
TEST = 'tests/core_target/test_payload_preparation_reuse.py'


def digest(items, predicate):
    result = sha256()
    for name, data in sorted(items.items()):
        if predicate(name):
            result.update(name.encode('utf-8') + b'\0')
            result.update(data)
    return result.hexdigest()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--evidence-dir', type=Path, default=Path(__file__).resolve().parent)
    parser.add_argument('--repository', type=Path)
    args = parser.parse_args()
    directory = args.evidence_dir
    manifest_bytes = (directory / 'test-only-equivalence-03-04.json').read_bytes()
    assert sha256(manifest_bytes).hexdigest() == MANIFEST_SHA256
    manifest = json.loads(manifest_bytes)
    metadata = json.loads((directory / 'test_payload_preparation_reuse-03-04.bytes.json').read_bytes())
    assert manifest['status'] == metadata['status'] == 'verified'
    assert metadata['bridge_manifest_sha256'] == MANIFEST_SHA256
    assert len(manifest['differences']) == 1
    difference = manifest['differences'][0]
    assert difference['path'] == TEST
    snapshots = {}
    assert len(metadata['snapshots']) == 2
    for item in metadata['snapshots']:
        side = item['manifest_side']
        assert side in ('before', 'after') and side not in snapshots
        assert item['original_path'] == TEST
        data = (directory / item['file']).read_bytes()
        assert sha256(data).hexdigest() == item['sha256'] == difference[side + '_sha256']
        assert len(data) == item['bytes']
        snapshots[side] = data
    recreated_diff = ''.join(difflib.unified_diff(
        snapshots['before'].decode('utf-8').splitlines(keepends=True),
        snapshots['after'].decode('utf-8').splitlines(keepends=True),
        fromfile='freeze03/' + TEST, tofile='freeze04/' + TEST))
    assert recreated_diff == difference['unified_diff']
    result = {'status': 'verified', 'retained_test_bytes': True,
        'complete_diff_reconstructed': True, 'manifest_sha256': MANIFEST_SHA256}

    if args.repository is not None:
        root = args.repository.resolve()
        selected = lambda name: name.startswith(('src/', 'scripts/', 'tests/', 'examples/')) or name == 'pyproject.toml'
        output = subprocess.check_output(['git', 'ls-files', '-co', '-z', '--exclude-standard'], cwd=root)
        observed_names = {name.decode('utf-8') for name in output.split(b'\0') if name and selected(name.decode('utf-8'))}
        expected = {item['path']: item for item in manifest['inventory']}
        assert observed_names == set(expected), 'Frozen scoped inventory changed'
        contents = {}
        for name, item in expected.items():
            data = (root / name).read_bytes()
            actual = sha256(data).hexdigest()
            if name == TEST:
                assert actual in {item['before_sha256'], item['after_sha256']}
            else:
                assert actual == item['before_sha256'] == item['after_sha256'], name
            contents[name] = data
        for group, expected_group in manifest['production_groups'].items():
            predicate = (lambda name: name == group) if group == 'pyproject.toml' else (
                lambda name, prefix=group + '/': name.startswith(prefix))
            assert digest(contents, predicate) == expected_group['before_sha256'] == expected_group['after_sha256']
        reconstructed = {}
        for side in ('before', 'after'):
            contents[TEST] = snapshots[side]
            actual = digest(contents, lambda name: name.startswith(('src/', 'scripts/', 'tests/')) or name == 'pyproject.toml')
            assert actual == manifest[side]['executable_tree_sha256']
            assert digest(contents, lambda name: name.startswith('tests/')) == manifest['test_tree'][side + '_sha256']
            reconstructed[side] = actual
        result.update(repository=str(root), reconstructed_executable_hashes=reconstructed,
            production_groups_unchanged=True, scoped_files=len(contents))
    print(json.dumps(result, indent=2))


if __name__ == '__main__':
    main()
