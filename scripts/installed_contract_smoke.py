"""Qualify actual installed locators and offline SDK routes outside the checkout.

The release checker invokes this with ``python -I`` and an installed wheel root.
No test conftest, repository source path or network provider is involved.
"""
from __future__ import annotations

from collections.abc import Mapping
from dataclasses import fields, is_dataclass
from decimal import Decimal
import inspect
import json
from pathlib import Path
from struct import pack
import sys


def qualify(package_root):
    package_root = Path(package_root).resolve()
    sys.path.insert(0, str(package_root))
    import stratbox
    if package_root not in Path(stratbox.__file__).resolve().parents:
        raise RuntimeError('The smoke route imported a different package installation')

    from stratbox.actions.catalog import catalog_snapshot
    from stratbox.actions.model import CommandSpec
    from stratbox.sdk import StrategyBox
    from stratbox.shared.build import implementation_identity
    from stratbox.shared.data.codecs.identity import exact_fingerprint
    from stratbox.shared.data.datasets.models import SourceDataset
    from stratbox.shared.data.dbf import DBFPreservationPolicy
    from stratbox.shared.data.materials.carriers import Material

    snapshot = catalog_snapshot()
    locators = {}
    for action in snapshot.actions.definitions.values():
        for name, arity in (('method', 3), ('recipe', 5)):
            reference = getattr(action, name, None)
            if reference is not None:
                locators[reference.locator] = (reference, arity)

    visited = set()

    def walk(value):
        if id(value) in visited:
            return
        visited.add(id(value))
        if isinstance(value, CommandSpec):
            locators[value.method.locator] = (value.method, 3)
        if isinstance(value, Mapping):
            for item in value.values():
                walk(item)
        elif isinstance(value, (tuple, list, set, frozenset)):
            for item in value:
                walk(item)
        elif is_dataclass(value) and not isinstance(value, type):
            for field in fields(value):
                walk(getattr(value, field.name))

    walk(snapshot.domains.domains)
    resolved = []
    for locator, (reference, arity) in sorted(locators.items()):
        method = reference.resolve()
        inspect.signature(method).bind(*([None] * arity))
        resolved.append(locator)

    original = SourceDataset('fixture.installed', (
        {'period': '2026-11', 'value': Decimal('123456789.000000000000001')},))
    with StrategyBox(snapshot=snapshot) as box:
        with box.invoke('command.value.encode', inputs={'value': original}) as encoded:
            encoded.require()
            with box.invoke('command.value.decode',
                    inputs={'representation': encoded.output('representation')}) as decoded:
                decoded.require()
                assert exact_fingerprint(decoded.output('value')) == exact_fingerprint(original)
                assert decoded.error_catalog.identity == snapshot.errors.identity

        fields_bytes = pack('<11sc4xBB14x', b'AMOUNT', b'N', 12, 4)
        records = b' ' + b'00123.4500'.ljust(12) + b'*' + b'-0000.0000'.ljust(12)
        dbf = pack('<BBBBIHH20x', 3, 126, 11, 29, 2, 65, 13) + fields_bytes + b'\r' + records + b'\x1a'
        material = Material(dbf, source_id='fixture.installed',
            metadata={'issue_id': '2026-11', 'member': 'fixture.dbf'})
        with box.invoke('command.dbf.export_csv',
                inputs={'material': material, 'policy': DBFPreservationPolicy()},
                parameters={'placement': 'buffered'}) as exported:
            exported.require()
            assert exported.output('csv').data == b'AMOUNT\n00123.4500\n-0000.0000\n'
            evidence = json.loads(exported.output('evidence').data)
            assert evidence['deleted_record_ordinals'] == [2]
            assert evidence['source']['sha256'] == material.identity.sha256
            with box.invoke('command.csv.decode', inputs={'material': exported.output('csv')}) as csv:
                csv.require()
                assert csv.output('physical').material.identity == exported.output('csv').identity

    return {'package_version': stratbox.__version__, 'build_identity': implementation_identity(),
        'catalog_identity': snapshot.identity, 'resolved_locators': len(resolved),
        'locators': resolved, 'routes': ['portable_exact_decimal', 'dbf_csv_preservation',
            'csv_physical_evidence'], 'status': 'passed'}


if __name__ == '__main__':
    print(json.dumps(qualify(sys.argv[1]), indent=2, sort_keys=True))
