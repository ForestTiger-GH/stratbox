"""Architecture acceptance is independent of the existence of old declarations."""
import ast
from dataclasses import fields, is_dataclass
from importlib import import_module
import json
from pathlib import Path
from collections.abc import Mapping
import pytest

ROOT = Path(__file__).resolve().parents[2]
PACKAGE = ROOT / 'src' / 'stratbox'


def identities(value, seen=None):
    seen = set() if seen is None else seen
    if id(value) in seen:
        return set()
    seen.add(id(value))
    result = set()
    identity = getattr(value, 'id', None)
    if isinstance(identity, str):
        result.add(identity)
    if is_dataclass(value):
        for item in fields(value):
            result.update(identities(getattr(value, item.name), seen))
    elif isinstance(value, Mapping):
        for item in value.values():
            result.update(identities(item, seen))
    elif isinstance(value, (tuple, list)):
        for item in value:
            result.update(identities(item, seen))
    return result


def test_each_commissioned_source_has_a_final_domain_record():
    from stratbox.actions.catalog.domains import load_domains
    domains = load_domains().domains
    expected = json.loads(Path(__file__).with_name('source_scope.json').read_text())
    assert set(domains) == set(expected)
    for domain_id, source_ids in expected.items():
        assert set(source_ids) <= identities(domains[domain_id]), domain_id


def test_retired_runtime_owners_are_removed():
    for name in ('capabilities', 'operations', 'composition', 'domains/registry', 'core/operations', 'core/capabilities', 'core/resources'):
        assert not (PACKAGE / name).exists(), name
    assert not list((PACKAGE / 'domains').rglob('profiles.py'))
    from stratbox.actions.catalog.domains import DOMAIN_GROUPS
    from scripts.check_release_integrity import check_publisher_layout
    assert not check_publisher_layout(PACKAGE / 'domains', DOMAIN_GROUPS)


def test_publisher_manifest_matches_all_and_only_grouped_package_roots():
    from stratbox.actions.catalog.domains import DOMAINS, DOMAIN_GROUPS
    publishers = PACKAGE / 'domains'
    found = {path.relative_to(publishers).as_posix() for path in publishers.glob('*/*/domain.py')}
    assert found == {f'{group}/{name}/domain.py' for name, group in DOMAIN_GROUPS.items()}
    assert not list(publishers.glob('*/domain.py'))
    assert set(DOMAINS) == set(DOMAIN_GROUPS)
    for name, locator in DOMAINS.items():
        module, attr = locator.split(':')
        assert getattr(import_module(module), attr).id == name


def test_release_guard_detects_misplacement_and_retired_layers(tmp_path):
    from scripts.check_release_integrity import check_publisher_layout
    groups = {'local': 'russia', 'global_source': 'world'}
    for name, group in groups.items():
        package = tmp_path / group / name
        package.mkdir(parents=True)
        for file in (package.parent / '__init__.py', package / '__init__.py', package / 'domain.py'):
            file.touch()
    assert check_publisher_layout(tmp_path, groups) == []
    (tmp_path / 'russia' / 'local' / 'operations').mkdir()
    (tmp_path / 'world' / 'local').mkdir()
    (tmp_path / 'world' / 'global_source' / 'domain.py').unlink()
    issues = check_publisher_layout(tmp_path, groups)
    assert len(issues) == 3
    for reason in ('Retired domain layer', 'Unregistered publisher', 'Missing publisher file'):
        assert any(reason in issue for issue in issues)


def test_internal_import_and_owner_rules():
    from scripts.check_internal_imports import check_source
    assert check_source() == []


def test_metadata_imports_do_not_require_optional_numerical_backends():
    import subprocess, sys
    program = '''
import sys
from stratbox.actions.catalog import standard_action_catalog
from stratbox.actions.catalog.domains import load_domains
catalog, domains = standard_action_catalog(), load_domains()
assert catalog.definitions and len(domains.domains) == 9
assert not {'pandas', 'numpy', 'openpyxl', 'highspy'} & sys.modules.keys()
'''
    completed = subprocess.run([sys.executable, '-c', program],cwd=ROOT,capture_output=True,text=True)
    assert completed.returncode == 0, completed.stdout + completed.stderr


def test_no_component_release_counters_in_authored_public_models():
    from stratbox.actions.model.domains import DomainSpec, SeriesSpec, CommandSpec
    from stratbox.actions.model.definitions import CommandDefinition
    banned = {'revision','version','schema_version','profile_version','method_version','rules_version'}
    for cls in (DomainSpec,SeriesSpec,CommandSpec,CommandDefinition):
        assert not {field.name for field in fields(cls)} & banned


@pytest.mark.parametrize('expression', (
    "ErrorDefinition('example.failure', category, 'Title', 'Description', 'stratbox.domains.russia.cbr.methods.actions.workbook_comparison')",
    "ErrorDefinition(code='example.failure', owner='stratbox.domains.russia.cbr.products.industry')",
    "MethodRef('stratbox.domains.russia.fns.methods.sme:interpret_counters')",
))
def test_retired_locator_guard_includes_error_owners_and_method_references(expression):
    from scripts.check_release_integrity import retired_module_references
    findings = retired_module_references(ast.parse(expression))
    assert len(findings) == 1 and findings[0][0] == 1


def test_retired_locator_guard_matches_module_boundaries_and_accepts_current_owners():
    from scripts.check_release_integrity import retired_module_references
    current = """ErrorDefinition(owner='stratbox.domains.russia.cbr.methods.comparison.workbooks')
ErrorDefinition(owner='stratbox.domains.russia.cbr.methods.views.industries')
MethodRef('stratbox.domains.russia.cbr.calculations.catalogue:example')
ErrorDefinition(owner='stratbox.shared.source')
"""
    assert retired_module_references(ast.parse(current)) == ()


def test_current_source_metadata_contains_no_retired_owners_or_locators():
    from scripts.check_release_integrity import retired_module_references
    for path in PACKAGE.rglob('*.py'):
        assert retired_module_references(ast.parse(path.read_text(encoding='utf-8'))) == (), str(path.relative_to(ROOT))
