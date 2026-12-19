"""Qualify actual installed locators and offline SDK routes outside the checkout.

The release checker invokes this with ``python -I`` and an installed wheel root.
No test conftest, repository source path or network provider is involved.
"""
from __future__ import annotations

from collections.abc import Mapping
from dataclasses import fields, is_dataclass
from decimal import Decimal
import inspect
import importlib.util
import json
from pathlib import Path
from struct import pack
import sys
import tempfile


def witness_module(relative, name):
    """Load reviewed qualification data without adding checkout source paths."""
    path = Path(__file__).resolve().parents[1] / relative
    spec = importlib.util.spec_from_file_location(name, path)
    if spec is None or spec.loader is None:
        raise RuntimeError('Missing reviewed portable qualification witnesses')
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    spec.loader.exec_module(module)
    return module


def installed_type_and_carrier_matrix():
    """Repeat exact portable witnesses and all eighteen carrier routes installed."""
    witness_module('tests/unit/shared/product_lifecycle_fixtures.py', 'product_lifecycle_fixtures')
    neutral = witness_module('tests/unit/shared/test_portable_catalog_matrix.py',
        'installed_neutral_witnesses')
    domain = witness_module('tests/unit/shared/test_portable_domain_matrix.py',
        'installed_domain_witnesses')
    neutral.test_fixture_matrix_exactly_matches_the_standard_portable_registry()
    for type_id in neutral.SAMPLES:
        neutral.test_every_standard_portable_type_preserves_constructor_semantics_and_exact_identity(type_id)
    for type_id in neutral.LIFECYCLE_SAMPLES:
        neutral.test_lifecycle_type_epoch_and_exact_field_set_refuse_incompatible_values(type_id)
    domain.test_fixture_matrix_exactly_matches_the_real_domain_admission_registry()
    for type_id in domain.SAMPLES:
        domain.test_every_real_domain_extension_roundtrips_with_exact_identity_and_valid_evidence(type_id)
    for type_id in domain.DOMAIN_ONLY_IDS:
        domain.test_real_domain_types_require_explicit_extension_admission(type_id)
    carriers = witness_module('tests/core_target/test_carrier_format_matrix.py',
        'installed_carrier_witnesses')
    for kind in ('xlsx', 'csv', 'json', 'dbf', 'docx', 'zip'):
        with tempfile.TemporaryDirectory(prefix='stratbox-installed-carrier-') as directory:
            carriers.test_real_sdk_decode_agrees_for_ram_staged_and_confirmed_retention(Path(directory), kind)
    return {'neutral_types': len(neutral.SAMPLES), 'domain_types': len(domain.SAMPLES),
        'lifecycle_incompatible_type_rejections': len(neutral.LIFECYCLE_SAMPLES),
        'explicit_domain_admission_rejections': len(domain.DOMAIN_ONLY_IDS), 'carrier_routes': 18}


def installed_profile_recovery():
    from stratbox.core.effects.contracts import EffectReceipt
    from stratbox.core.recovery import validate_recovery_package, restore_recovery_package
    from stratbox.sdk import LocalProfile
    with tempfile.TemporaryDirectory(prefix='stratbox-installed-profile-') as directory:
        root = Path(directory)
        with LocalProfile(root / 'live', artifact_root=root / 'artifacts') as profile:
            service = profile.box.session
            assert service is profile.box.session
            effects = profile.providers['effect_state']
            effects.begin(EffectReceipt('installed-unknown', 'fixture.effect', 'unknown', intent={'key': 'unresolved'}))
            manifest = profile.export_recovery(root / 'package')
            assert manifest['owners']['effect_state']['unknown_count'] == 1
            assert validate_recovery_package(root / 'package')['package_id'] == manifest['package_id']
        restored = restore_recovery_package(root / 'package', root / 'restored')
        try:
            ledger = restored['providers']['effect_state']
            assert ledger.get('installed-unknown').status == 'unknown'
            try:
                ledger.begin(EffectReceipt('unfenced-write', 'fixture.effect', 'unknown', intent={'key': 'new'}))
            except ValueError as error:
                assert getattr(error, 'code', '') == 'effect.recovery_namespace_closed'
            else:
                raise AssertionError('A restored effect namespace admitted an unqualified new write')
        finally:
            restored['providers']['source_state'].close()
            restored['store'].close()
    return {'single_session': True, 'unknown_preserved': True, 'restored_namespace_fenced': True}


def installed_native_payload_matrix():
    """Exercise the installed finite codec vocabulary and scientific View bodies."""
    native = witness_module('tests/core_target/products/test_native_payload_codecs.py',
        'installed_native_payload_witnesses')
    checks = (
        ('roundtrip_and_schema_refusal', native.test_native_codec_roundtrip_and_missing_or_changed_schema_refuse_before_write, ()),
        ('immutable_vocabulary', native.test_runtime_codec_vocabulary_freezes_before_work_and_unknown_types_stay_session_only, ()),
        ('durable_guard', native.test_codec_guard_changes_are_detected_without_reinterpreting_payloads, ()),
        ('native_view', native.test_native_scientific_view_keeps_exact_payload_across_owner_reopen, (False,)),
        ('dataset_native_view', native.test_native_scientific_view_keeps_exact_payload_across_owner_reopen, (True,)),
    )
    completed = []
    for name, function, arguments in checks:
        with tempfile.TemporaryDirectory(prefix='stratbox-installed-native-') as directory:
            function(Path(directory), *arguments)
        completed.append(name)
    return {'status': 'passed', 'checks': completed, 'scientific_values':
        ['declared_sors_configuration', 'nullable_integer_series', 'positive_and_negative_infinite_bounds']}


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

    from stratbox.sdk.analytical.catalog import TASKS, resolve_task
    jobs = {task: resolve_task(task).__module__ for task in TASKS}
    if jobs != {task: spec.module for task, spec in TASKS.items()} or len(jobs) != 8:
        raise RuntimeError('Installed analytical task routes are incomplete')
    matrices = installed_type_and_carrier_matrix()
    profile = installed_profile_recovery()
    native_payloads = installed_native_payload_matrix()
    for name, module in tuple(sys.modules.items()):
        location = getattr(module, '__file__', None)
        if name == 'stratbox' or name.startswith('stratbox.'):
            if location is not None and not Path(location).resolve().is_relative_to(package_root):
                raise RuntimeError('Qualification escaped the installed distribution: ' + name)
    return {'package_version': stratbox.__version__, 'build_identity': implementation_identity(),
        'catalog_identity': snapshot.identity, 'resolved_locators': len(resolved),
        'locators': resolved, 'routes': ['portable_exact_decimal', 'dbf_csv_preservation',
            'csv_physical_evidence'], 'portable_and_carrier_matrix': matrices,
        'operating_profile': profile, 'analytical_tasks': jobs, 'native_payloads': native_payloads, 'status': 'passed'}


if __name__ == '__main__':
    print(json.dumps(qualify(sys.argv[1]), indent=2, sort_keys=True))
