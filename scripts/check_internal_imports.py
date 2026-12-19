"""Check final ownership boundaries and internal imports without legacy fallbacks."""
from __future__ import annotations

import ast
import importlib
import importlib.util
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / 'src'
PACKAGE = SRC / 'stratbox'
FORBIDDEN = (
    'stratbox.operations', 'stratbox.composition', 'stratbox.domains.registry',
    'stratbox.capabilities', 'stratbox.core.operations', 'stratbox.core.capabilities', 'stratbox.core.resources',
    'stratbox.shared.data.values', 'stratbox.shared.data.frame_codec', 'stratbox.shared.data.value_identity',
)
PURE_ACTIONS = ('model', 'route', 'commands', 'operations', 'scenarios', 'cascades', 'plan')
METADATA_MODULES = (
    'stratbox.actions.model.domains', 'stratbox.actions.catalog',
    'stratbox.actions.catalog.domains', 'stratbox.actions.preparation',
    'stratbox.core.execution.service', 'stratbox.sdk',
)


def imports(path: Path, tree: ast.AST):
    relative = path.relative_to(SRC).with_suffix('')
    package = '.'.join(relative.parts[:-1])
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            for alias in node.names:
                yield node.lineno, alias.name
        elif isinstance(node, ast.ImportFrom):
            name = '.' * node.level + (node.module or '')
            try:
                resolved = importlib.util.resolve_name(name, package) if node.level else name
            except (ImportError, ValueError):
                yield node.lineno, '<invalid-relative-import>'
            else:
                yield node.lineno, resolved


def check_source(root: Path = PACKAGE) -> list[str]:
    errors = []
    for path in sorted(root.rglob('*.py')):
        try:
            tree = ast.parse(path.read_text(encoding='utf-8'), filename=str(path))
        except SyntaxError as error:
            errors.append(f'{path.relative_to(ROOT)}:{error.lineno}: {error.msg}')
            continue
        relative = path.relative_to(PACKAGE)
        for line, module in imports(path, tree):
            reason = None
            if any(module == old or module.startswith(old + '.') for old in FORBIDDEN):
                reason = 'retired owner'
            elif module.startswith('stratbox.'):
                local = SRC.joinpath(*module.split('.'))
                if not local.with_suffix('.py').is_file() and not local.joinpath('__init__.py').is_file():
                    reason = 'missing internal module'
            if relative.parts[0] == 'actions' and len(relative.parts) > 1 and relative.parts[1] in PURE_ACTIONS:
                if module.startswith(('stratbox.core', 'stratbox.domains', 'stratbox.sdk')):
                    reason = 'standard definitions must be independent of implementations'
            if relative.parts[0] == 'shared' and module.startswith(('stratbox.core', 'stratbox.domains', 'stratbox.actions', 'stratbox.sdk', 'stratbox.forecasting')):
                reason = 'shared values must be independent of implementation'
            if relative.parts[0] == 'forecasting' and module.startswith(('stratbox.actions', 'stratbox.domains', 'stratbox.sdk')):
                reason = 'forecasting must be independent of action orchestration and publisher catalogs'
            if relative.parts[0] == 'core' and module.startswith('stratbox.domains'):
                reason = 'technical core cannot select publishers'
            if relative.parts[0] == 'domains' and module.startswith('stratbox.sdk'):
                reason = 'domain cannot depend on application facade'
            if reason:
                errors.append(f'{path.relative_to(ROOT)}:{line}: {reason}: {module}')
    if root == PACKAGE:
        if __package__:
            from .qualification_wave_ii import check_functional_boundaries
        else:
            from qualification_wave_ii import check_functional_boundaries
        errors.extend(check_functional_boundaries(ROOT))
    return errors


def main() -> int:
    sys.path[:0] = [str(SRC), str(Path(__file__).resolve().parent)]
    errors = check_source()
    if not errors:
        for module in METADATA_MODULES:
            try:
                importlib.import_module(module)
            except Exception as error:
                errors.append(f'{module}: {type(error).__name__}: {error}')
    for error in errors:
        print(error)
    print(f'Internal ownership/import check: {len(errors)} failure(s)')
    return bool(errors)


if __name__ == '__main__':
    raise SystemExit(main())
