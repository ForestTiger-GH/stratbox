"""One exact identity for packaged code, rules and verified scientific resources."""
from stratbox.shared.errors import StratboxValueError
from hashlib import sha256
from importlib import resources


def implementation_identity():
    from stratbox import __version__
    digest, observed, manifests = sha256(), {}, []

    def visit(directory, prefix=''):
        for entry in sorted(directory.iterdir(), key=lambda item: item.name):
            name = prefix + entry.name
            if entry.name.startswith('.') or entry.name == '__pycache__':
                continue
            if entry.is_dir():
                visit(entry, name + '/')
            elif entry.name.endswith(('.py', '.json', '.csv', '.xml')) or '_resources' in name.split('/'):
                payload = entry.read_bytes()
                content_hash = sha256(payload).digest()
                digest.update(name.encode('utf-8') + b'\0')
                digest.update(content_hash)
                observed[name] = (content_hash.hex(), len(payload))
                if name.startswith('shared/reference/') and name.endswith('/_resources/manifest.json'):
                    manifests.append((name, payload))

    visit(resources.files('stratbox'))
    if manifests:
        from stratbox.shared.reference.assets import parse_reference_manifest
        for name, payload in manifests:
            resource_root = name.removesuffix('manifest.json')
            package = 'stratbox.' + name.removesuffix('/_resources/manifest.json').replace('/', '.')
            reference = parse_reference_manifest(package, payload)
            for asset in reference.assets:
                actual = observed.get(resource_root + asset.path)
                if actual is None and not asset.required:
                    continue
                if actual != (asset.identity.sha256, asset.identity.size):
                    raise StratboxValueError('build.reference_integrity_mismatch')
    return 'stratbox:' + __version__ + ':' + digest.hexdigest()
