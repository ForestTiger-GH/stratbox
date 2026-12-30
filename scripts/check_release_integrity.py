"""Admit final declarations, domain records and package resources locally."""
from __future__ import annotations

import ast
from importlib import resources
from pathlib import Path
import sys

if sys.version_info < (3, 11):
    raise SystemExit('Release validation requires Python 3.11 or newer.')

import tomllib

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / 'src'
sys.path.insert(0, str(SRC))
RETIRED = (
    'src/stratbox/operations', 'src/stratbox/composition',
    'src/stratbox/domains/registry', 'src/stratbox/core/operations',
    'src/stratbox/capabilities', 'src/stratbox/core/capabilities', 'src/stratbox/core/resources',
    'src/stratbox/shared/data/values.py', 'src/stratbox/shared/data/frame_codec.py',
    'src/stratbox/shared/data/value_identity.py',
    'src/stratbox/actions/commands/standard.py', 'src/stratbox/actions/operations/standard.py',
    'src/stratbox/actions/scenarios/standard.py', 'src/stratbox/actions/cascades/standard.py',
    'src/stratbox/domains/russia/cbr/methods/actions',
    'src/stratbox/domains/russia/cbr/calculations/catalog.py',
    'src/stratbox/domains/russia/cbr/products/specifications.py',
)
RETIRED_MODULES = (
    'stratbox.domains.russia.cbr._error_contracts',
    'stratbox.domains.russia.cbr._model_error_definitions',
    'stratbox.domains.russia.cbr._publication_error_definitions',
    'stratbox.domains.russia.cbr._sors_error_definitions',
    'stratbox.domains.russia.cbr.calculations.catalog',
    'stratbox.domains.russia.cbr.calculations.sors.catalog',
    'stratbox.domains.russia.cbr.methods.actions',
    'stratbox.domains.russia.cbr.methods.actions.escrow',
    'stratbox.domains.russia.cbr.methods.actions.forms',
    'stratbox.domains.russia.cbr.methods.actions.industries',
    'stratbox.domains.russia.cbr.methods.actions.network',
    'stratbox.domains.russia.cbr.methods.actions.observations',
    'stratbox.domains.russia.cbr.methods.actions.publications',
    'stratbox.domains.russia.cbr.methods.actions.serialization',
    'stratbox.domains.russia.cbr.methods.actions.statistics',
    'stratbox.domains.russia.cbr.methods.actions.workbook_comparison',
    'stratbox.domains.russia.cbr.products.actions',
    'stratbox.domains.russia.cbr.products.industry',
    'stratbox.domains.russia.cbr.products.specifications',
    'stratbox.domains.russia.fns._error_contracts',
    'stratbox.domains.russia.fns.calculations.rules',
    'stratbox.domains.russia.fns.common.lifecycle',
    'stratbox.domains.russia.fns.methods.legal_entities',
    'stratbox.domains.russia.fns.methods.legal_numbers',
    'stratbox.domains.russia.fns.methods.legal_rows',
    'stratbox.domains.russia.fns.methods.sme',
    'stratbox.domains.russia.fns.products.specifications',
    'stratbox.domains.russia.frank_rg._error_contracts',
    'stratbox.domains.russia.frank_rg.common.lifecycle',
    'stratbox.domains.russia.minfin._error_contracts',
    'stratbox.domains.russia.minfin.common.lifecycle',
    'stratbox.domains.russia.minfin.methods.budget',
    'stratbox.domains.russia.minfin.methods.calculations',
    'stratbox.domains.russia.minfin.methods.cards',
    'stratbox.domains.russia.minfin.methods.documents',
    'stratbox.domains.russia.minfin.products.specifications',
    'stratbox.domains.russia.rosstat._error_contracts',
    'stratbox.domains.russia.rosstat.common.lifecycle',
    'stratbox.domains.russia.rosstat.methods.documents',
    'stratbox.domains.russia.rosstat.methods.editions',
    'stratbox.domains.russia.rosstat.methods.kep2',
    'stratbox.domains.russia.rosstat.methods.links',
    'stratbox.domains.russia.rosstat.methods.materials',
    'stratbox.domains.russia.rosstat.methods.products',
    'stratbox.domains.russia.rosstat.methods.types',
)
REQUIRED = (
    'LICENSE',
    'README.md', 'pyproject.toml', 'src/stratbox/py.typed',
    'scripts/installed_notebook_kernel.py', 'scripts/release_qualification.py',
    'src/stratbox/actions/model/domains.py',
    'src/stratbox/actions/model/methods.py',
    'src/stratbox/actions/preparation/__init__.py',
    'src/stratbox/core/execution/service.py',
    'src/stratbox/shared/data/codecs/registry.py', 'src/stratbox/shared/errors/catalog.py',
    'src/stratbox/actions/catalog/assembly.py', 'src/stratbox/actions/plan/seal.py',
    'src/stratbox/sdk/client.py',
)
COMPONENT_COUNTERS = {'schema_version', 'profile_version', 'method_version', 'rules_version', 'definition_revision', 'contract_version'}


def retired_module_references(tree):
    """Reject live locator and owner metadata naming explicitly retired modules."""
    found = []
    for node in ast.walk(tree):
        if not isinstance(node, ast.Constant) or not isinstance(node.value, str):
            continue
        module = node.value.split(':', 1)[0]
        if any(module == retired or module.startswith(retired + '.') for retired in RETIRED_MODULES):
            found.append((node.lineno, node.value))
    return tuple(sorted(found))


def check_publisher_layout(root, groups):
    """Compare the two installed groups with the explicit publisher manifest."""
    errors = []
    def packages(parent):
        return {p.name for p in parent.iterdir() if p.is_dir() and not p.name.startswith(('.', '__'))}

    if packages(root) != {'russia', 'world'} or set(groups.values()) != {'russia', 'world'}:
        errors.append('Expected only the russia and world publisher groups')
    expected = {root / group / name for name, group in groups.items()}
    observed = set()
    for group in ('russia', 'world'):
        parent = root / group
        if not (parent / '__init__.py').is_file():
            errors.append(f'Missing publisher group package: {parent}')
        if parent.is_dir():
            observed.update(parent / name for name in packages(parent))
    for domain in sorted(observed - expected):
        errors.append(f'Unregistered publisher package: {domain}')
    for domain in sorted(expected):
        for name in ('__init__.py', 'domain.py'):
            if not (domain / name).is_file():
                errors.append(f'Missing publisher file: {domain / name}')
        for name in ('operations', 'capabilities', 'publications', 'tables', 'integration', 'analytics'):
            if (domain / name).exists():
                errors.append(f'Retired domain layer remains: {domain / name}')
    return errors


def main() -> int:
    errors = []
    project = tomllib.loads((ROOT / 'pyproject.toml').read_text('utf-8'))['project']
    if project.get('requires-python') != '>=3.11':
        errors.append('Expected the Python 3.11 distribution floor.')
    if not project.get('optional-dependencies', {}).get('kernel-test'):
        errors.append('Missing the isolated kernel qualification dependencies.')
    errors.extend('Retired path remains: ' + name for name in RETIRED if (ROOT / name).exists())
    errors.extend('Required path missing: ' + name for name in REQUIRED if not (ROOT / name).is_file())
    for path in (SRC / 'stratbox').rglob('profiles.py'):
        errors.append('Retired profile owner remains: ' + str(path.relative_to(ROOT)))
    for path in (SRC / 'stratbox').rglob('*.py'):
        try:
            tree = ast.parse(path.read_text(encoding='utf-8'))
        except SyntaxError as error:
            errors.append(f'{path.relative_to(ROOT)}: {error}')
            continue
        errors.extend(f'Retired module reference: {path.relative_to(ROOT)}:{line}: {value}'
            for line, value in retired_module_references(tree))
        for node in ast.walk(tree):
            if isinstance(node, ast.AnnAssign) and isinstance(node.target, ast.Name) and node.target.id in COMPONENT_COUNTERS:
                errors.append(f'{path.relative_to(ROOT)}:{node.lineno}: component counter {node.target.id}')
    if not errors:
        try:
            from stratbox.actions.catalog import standard_action_catalog
            from stratbox.actions.catalog.domains import DOMAIN_GROUPS, load_domains
            errors.extend(check_publisher_layout(SRC / "stratbox/domains", DOMAIN_GROUPS))
            from stratbox.actions.catalog import catalog_snapshot
            catalog = standard_action_catalog()
            domains = load_domains()
            snapshot = catalog_snapshot(catalog, domains)
            if len(snapshot.contracts) != len(catalog.definitions):
                errors.append('Incomplete derived action contracts')
            if not catalog.definitions or not domains.domains:
                errors.append('Empty canonical declarations')
            for domain_id, domain in domains.domains.items():
                feeds = domain.common.get('publications', {})
                publication_domain = bool(feeds) and all(
                    spec.purpose in {'observation_only', 'readable_release'} for spec in feeds.values())
                if domain.id != domain_id or not (domain.series or publication_domain):
                    errors.append(f'Domain identity/scope invalid: {domain_id}')
                records = (*domain.series.values(), *domain.calculations.values(),
                           *domain.products.values(), *domain.common.get('publications', {}).values())
                for record in records:
                    if record.lifecycle is None:
                        errors.append(f'Missing authored lifecycle: {record.id}')
                    for specification in record.commands.values():
                        module, _ = specification.method.locator.split(':', 1)
                        if module.startswith('stratbox.'):
                            path = SRC.joinpath(*module.split('.'))
                            if not path.with_suffix('.py').is_file() and not (path / '__init__.py').is_file():
                                errors.append(f'Missing method owner: {specification.method.locator}')
                for source_id, source in (*domain.series.items(), *feeds.items()):
                    if source.id != source_id:
                        errors.append(f'Source identity mismatch: {source_id}')
                    for command_id in source.commands:
                        definition = catalog.definitions.get(command_id)
                        if definition is None or definition.kind != 'command':
                            errors.append(f'Unknown standard command: {source_id}: {command_id}')
            from stratbox.shared.reference.assets import load_reference
            for name in ('banks', 'geography', 'okved2'):
                load_reference('stratbox.shared.reference.' + name).validate_all()
        except Exception as error:
            errors.append(f'Declaration/resource admission: {type(error).__name__}: {error}')
    for error in errors:
        print(error)
    print(f'Release integrity: {len(errors)} failure(s)')
    return bool(errors)


if __name__ == '__main__':
    raise SystemExit(main())
