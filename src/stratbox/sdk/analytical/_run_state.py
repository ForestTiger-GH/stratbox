"""Atomic run registration and delivery-intent checkpoints."""
from __future__ import annotations

import hashlib
import json
from pathlib import Path
from tempfile import NamedTemporaryFile
import os

from stratbox.core.materials.references import provider_scope
from stratbox.shared.data.materials.effects import NamedEffectIntent, NamedMaterialReceipt
from stratbox.shared.identity import ByteIdentity


def write_json(path, value):
    path.parent.mkdir(parents=True, exist_ok=True)
    temporary = None
    try:
        with NamedTemporaryFile(mode='w', encoding='utf-8', dir=path.parent, delete=False) as stream:
            temporary = Path(stream.name)
            json.dump(value, stream, ensure_ascii=False, indent=2, allow_nan=False)
            stream.write('\n')
            stream.flush()
            os.fsync(stream.fileno())
        temporary.replace(path)
    finally:
        if temporary is not None:
            temporary.unlink(missing_ok=True)



def read_json(path):
    return json.loads(path.read_text(encoding='utf-8'))


def request_digest(value):
    canonical = json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(',', ':'), allow_nan=False)
    return hashlib.sha256(canonical.encode()).hexdigest()


def output_path(output, name):
    relative = Path(name)
    if (relative.is_absolute() or not relative.parts or '..' in relative.parts
            or relative == Path('manifest.json')):
        raise ValueError(f'Invalid task output path: {name}')
    path = output / relative
    if path.resolve() != path or not path.is_relative_to(output):
        raise ValueError(f'Output path leaves the run directory: {name}')
    return path


def proof_matches(receipt, path, product, store):
    if receipt is None or receipt.status != 'confirmed' or receipt.kind != 'storage.write':
        return False
    intent, evidence = receipt.intent, receipt.value
    identity = ByteIdentity(product['sha256'], product['size'])
    return (isinstance(intent, NamedEffectIntent) and intent.operation == 'copy'
            and isinstance(evidence, NamedMaterialReceipt) and evidence.status == 'confirmed'
            and intent.destination == evidence.destination == str(path)
            and intent.identity == evidence.identity == identity
            and intent.provider_scope == evidence.provider_scope == provider_scope(store, str(path)))


class RunState:
    def __init__(self, directory, entry):
        self.directory, self.entry = directory, entry

    def update(self, **fields):
        self.entry.update(fields)
        write_json(self.directory / 'run.json', self.entry)

    def product(self, entry):
        name = request_digest(entry['product_key'])
        write_json(self.directory / 'products' / (name + '.json'), entry)

    def products(self):
        return [read_json(path) for path in sorted((self.directory / 'products').glob('*.json'))]
