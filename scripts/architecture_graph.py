"""Static architecture evidence. This module never imports the subject package."""
from __future__ import annotations

import ast
import importlib.util
import re


def module_name(path, source):
    parts = path.relative_to(source).with_suffix('').parts
    return '.'.join(parts[:-1] if parts[-1] == '__init__' else parts)


def owner(module):
    parts = module.split('.')
    return '.'.join(parts[:3] if len(parts) > 2 and parts[1] == 'core' else parts[:2])


def _matches(module, prefixes):
    return any(module == item or module.startswith(item + '.') for item in prefixes)


def _scope(node, parents):
    parts = []
    while node in parents:
        node = parents[node]
        if isinstance(node, (ast.ClassDef, ast.FunctionDef, ast.AsyncFunctionDef)):
            parts.append(node.name)
    return '.'.join(reversed(parts))


def import_records(path, tree, source, known_modules, *, watched=()):
    """Resolve local/relative imports, module aliases and literal import calls."""
    module = module_name(path, source)
    package = module if path.name == '__init__.py' else module.rpartition('.')[0]
    aliases = {}
    parents = {child: parent for parent in ast.walk(tree) for child in ast.iter_child_nodes(parent)}
    for node in ast.walk(tree):
        targets = []
        kind = 'import'
        if isinstance(node, ast.Import):
            for alias in node.names:
                targets.append(alias.name)
                aliases[alias.asname or alias.name.split('.')[0]] = alias.name if alias.asname else alias.name.split('.')[0]
        elif isinstance(node, ast.ImportFrom):
            name = '.' * node.level + (node.module or '')
            try:
                base = importlib.util.resolve_name(name, package) if node.level else name
            except (ImportError, ValueError):
                base = '<invalid-relative-import>'
            targets.append(base)
            for alias in node.names:
                qualified = base + '.' + alias.name
                aliases[alias.asname or alias.name] = qualified
                if qualified in known_modules or qualified in watched:
                    targets.append(qualified)
            kind = 'relative' if node.level else 'from'
        elif isinstance(node, ast.Call):
            expression = ast.unparse(node.func)
            root, separator, suffix = expression.partition('.')
            resolved = aliases.get(root, root) + (separator + suffix if separator else '')
            if resolved not in {'importlib.import_module', '__import__'}:
                continue
            kind = 'dynamic_literal' if node.args and isinstance(node.args[0], ast.Constant) and isinstance(node.args[0].value, str) else 'dynamic_expression'
            if kind == 'dynamic_literal':
                target = node.args[0].value
                if target.startswith('.') and resolved == 'importlib.import_module':
                    selected_package = package
                    if len(node.args) > 1 and isinstance(node.args[1], ast.Constant):
                        selected_package = node.args[1].value
                    try:
                        target = importlib.util.resolve_name(target, selected_package)
                    except (ImportError, ValueError, TypeError):
                        target = '<invalid-relative-import>'
                targets.append(target)
            else:
                targets.append('<dynamic:' + (ast.unparse(node.args[0]) if node.args else '') + '>')
        if not targets:
            continue
        scope = _scope(node, parents)
        parent, deferred = node, False
        while parent in parents:
            parent = parents[parent]
            if isinstance(parent, (ast.FunctionDef, ast.AsyncFunctionDef, ast.Lambda)):
                deferred = True
                break
        for target in dict.fromkeys(targets):
            yield {'module': module, 'owner': owner(module), 'target': target,
                'target_owner': owner(target), 'line': node.lineno,
                'scope': scope, 'kind': kind, 'deferred': deferred,
                'reexport': path.name == '__init__.py' and not scope and isinstance(node, ast.ImportFrom),
                'names': [alias.name for alias in node.names] if isinstance(node, ast.ImportFrom) else [],
                'path': path.relative_to(source.parent).as_posix()}


def strongly_connected(graph):
    """Return exact module cycles; package aggregation never invents cycles."""
    counter = 0
    indices, low, stack, active, groups = {}, {}, [], set(), []
    def visit(vertex):
        nonlocal counter
        indices[vertex] = low[vertex] = counter
        counter += 1
        stack.append(vertex)
        active.add(vertex)
        for other in graph.get(vertex, ()):
            if other not in indices:
                visit(other)
                low[vertex] = min(low[vertex], low[other])
            elif other in active:
                low[vertex] = min(low[vertex], indices[other])
        if low[vertex] == indices[vertex]:
            group = []
            while True:
                other = stack.pop()
                active.remove(other)
                group.append(other)
                if other == vertex:
                    break
            if len(group) > 1:
                groups.append(sorted(group))
    for vertex in sorted(graph):
        if vertex not in indices:
            visit(vertex)
    return sorted(groups)


_TASKS = 'stratbox.sdk.analytical.catalog'
_INDEX = 'stratbox.sdk.space.acquisition.indexes'
_SQLITE = frozenset('stratbox.' + path for path in (
    'core.storage.schema', 'core.storage.evidence.ledger', 'core.storage.evidence.checkpoints',
    'core.storage.space.store', 'core.storage.source_state.sqlite', 'core.storage.universe.database',
    'core.recovery.dependencies', 'core.recovery.owner_validation', 'core.recovery.verification',
    'core.notifications.state', 'core.notifications.checkpoint', 'core.notifications.snapshot',
    'core.effects.state.persistent', 'forecasting.local_repository',
    'actions.products.regional_mart.periods.evidence',
))
_PHASES = frozenset({'strict_variables', 'strict_publications', 'strict_region_metrics',
                     'strict_dominance', 'strict_matrix', 'strict_targets'})


def _qualified(node, aliases):
    value = ast.unparse(node)
    name, dot, rest = value.partition('.')
    return aliases.get(name, name) + dot + rest


def reference_records(path, tree, source, parents, aliases):
    """Report semantic links separately from import execution and metadata."""
    module = module_name(path, source)

    def entry(node, kind, value):
        scope = _scope(node, parents)
        target, _, symbol = value.partition(':')
        return dict(module=module, owner=owner(module), path=path.relative_to(source.parent).as_posix(),
                    target=target, target_owner=owner(target), line=node.lineno, scope=scope,
                    kind=kind, symbol=symbol, deferred=True, reexport=False)

    operands = set()
    for node in ast.walk(tree):
        if not isinstance(node, ast.Call) or _qualified(node.func, aliases).split('.')[-1] != 'MethodRef':
            continue
        argument = node.args[0] if node.args else next(
            (item.value for item in node.keywords if item.arg == 'locator'), None)
        if argument is None:
            continue
        operands.add(argument)
        if isinstance(argument, ast.Constant) and isinstance(argument.value, str):
            yield entry(node, 'method_ref', argument.value)
        else:
            yield {**entry(node, 'computed_method', '<computed>'), 'expression': ast.unparse(argument)}
    for node in ast.walk(tree):
        if node in operands or not isinstance(node, ast.Constant) or not isinstance(node.value, str):
            continue
        text = node.value
        if module == _TASKS and re.fullmatch(r'stratbox\.sdk\.analytical\.[\w.]+(?::[\w.]+)?', text):
            yield entry(node, 'task_loader', text)
        elif re.fullmatch(r'stratbox\.[\w.]+:[\w.]+', text):
            yield entry(node, 'symbol_locator', text)


def local_boundary(record):
    """Return one actionable directional rule for an import or executable link."""
    module, target = record['module'], record['target']
    names = record.get('names', ())
    if _matches(module, ('stratbox.sdk.space.planning',)) and (
            _matches(target, ('stratbox.sdk.analytical.regional', 'stratbox.actions.products.regional_mart'))
            or target == 'stratbox.sdk.analytical' and 'regional' in names):
        return 'A01 general planning imports regional implementation'
    if _matches(module, ('stratbox.sdk.analytical',)) and (
            _matches(target, ('stratbox.sdk.space.api', 'stratbox.sdk.space.session'))
            or target in {'stratbox.sdk', 'stratbox.sdk.space'} and
            ({'DataSpace', 'api', 'session'} & set(names) or record.get('symbol') == 'DataSpace')):
        return 'A02 analytical handler imports the space facade or session'
    parser = module.startswith('stratbox.domains.') and any(
        part in module for part in ('.methods.interpretation', '.methods.tables', '.calculations.sors.inputs'))
    if parser and (_matches(target, ('stratbox.sdk', 'stratbox.actions.catalog',
                                    'stratbox.actions.products.regional_mart'))
                   or target.startswith('stratbox.domains.') and target.endswith('.domain')):
        return 'A04 parser depends on a facade, full catalog or product'
    if (_matches(module, ('stratbox.actions.products.regional_mart',)) and target.startswith('stratbox.domains.')
            and any(name.startswith('_') for name in (*names, record.get('symbol', '')))):
        return 'A04 regional product reaches a private publisher implementation'
    if _matches(module, ('stratbox.actions.model',)) and (
            _matches(target, ('stratbox.actions.plan',)) or target == 'stratbox.actions' and 'plan' in names):
        return 'A05 action model depends on the prepared plan'
    if _matches(module, ('stratbox.actions.preparation',)) and _matches(target, ('stratbox.core.execution',)):
        return 'A05 preparation depends on the executor'
    if (module.startswith('stratbox.shared.data.history.') and
            target == 'stratbox.shared.data.selection'):
        return 'A07 history depends on high-level selection'
    return None


def local_sites(module, tree, aliases):
    """Inspect resource creation and private index state at the actual call site."""
    for node in ast.walk(tree):
        if module.startswith('stratbox.sdk.') and module != _INDEX:
            # The public report field named index_error is independent of the cache key.
            if (isinstance(node, ast.Tuple) and node.elts and isinstance(node.elts[0], ast.Constant)
                    and node.elts[0].value == 'index_error'):
                yield node, 'A03 index failure key outside the index owner'
            if isinstance(node, ast.Subscript) and isinstance(node.ctx, (ast.Store, ast.Del)):
                if ast.unparse(node.value).split('.')[-1] in {'_index_pool', '_index_cache'}:
                    yield node, 'A03 direct index mutation outside the index owner'
            if (isinstance(node, ast.Call) and isinstance(node.func, ast.Attribute)
                    and node.func.attr in {'setdefault', 'update', 'pop', '__setitem__', '__delitem__'}
                    and ast.unparse(node.func.value).split('.')[-1] in {'_index_pool', '_index_cache'}):
                yield node, 'A03 direct index mutation outside the index owner'
            if (isinstance(node, ast.Attribute) and node.attr == '_expires'
                    and ast.unparse(node.value).endswith(('_index_pool', '_index_cache'))):
                yield node, 'A03 index expiry inspected outside the index owner'
        if (module.startswith('stratbox.core.') and isinstance(node, ast.Constant)
                and isinstance(node.value, str) and node.value in _PHASES):
            yield node, 'A05 publisher phase in technical core'
        if isinstance(node, ast.Call):
            name = _qualified(node.func, aliases)
            if name in {'sqlite3.connect', 'sqlite3.dbapi2.connect', 'sqlite3.Connection'} and module not in _SQLITE:
                yield node, 'A06 unassigned physical SQLite connection'
            if name in {'queue.Queue', 'queue.SimpleQueue', 'asyncio.Queue', 'multiprocessing.Queue'}:
                yield node, 'A06 service queue requires an explicit owner and capacity review'
            if (name.rpartition('.')[-1] in {'ThreadPoolExecutor', 'ProcessPoolExecutor'}
                    and module != 'stratbox.core.execution.scheduling'):
                yield node, 'A06 worker pool outside execution scheduling'


def graph_view(known, records):
    """Retain the exact dependency witnesses, including edges inside each cycle."""
    graph = {name: set() for name in known}
    for row in records:
        if row['target'] in graph:
            graph[row['module']].add(row['target'])
    groups = strongly_connected(graph)
    membership = {name: index for index, group in enumerate(groups) for name in group}
    witnesses = [[] for _ in groups]
    for row in records:
        index = membership.get(row['module'])
        if index is not None and index == membership.get(row['target']):
            witnesses[index].append({k: row[k] for k in (
                'module', 'target', 'kind', 'scope', 'line', 'deferred', 'reexport')})
    return [{'modules': group, 'owners': sorted({owner(name) for name in group}), 'edges': edges}
            for group, edges in zip(groups, witnesses)]


def cycle_changes(previous, current, *, exceptions=None):
    """Compare exact membership and edge provenance. Line movement alone is harmless."""
    approved = {} if exceptions is None else exceptions
    for pair, reason in approved.items():
        if (not isinstance(pair, tuple) or len(pair) != 2 or not all(isinstance(v, str) and v for v in pair)
                or not reason.get('reason') or not reason.get('remove_when')):
            raise ValueError('A07 requires an exact pair, rationale and removal condition')

    def evidence(groups):
        return {(tuple(group['modules']), edge['module'], edge['target'], edge['kind'],
                 edge['scope'], edge['deferred'], edge['reexport'])
                for group in groups for edge in group['edges']}

    return [dict(path='<dependency graph>', line=0, reason='A07 new or changed cyclic dependency',
                 modules=list(group), module=src, target=dst, kind=kind, scope=scope,
                 deferred=deferred, reexport=reexport)
            for group, src, dst, kind, scope, deferred, reexport in sorted(evidence(current) - evidence(previous))
            if (src, dst) not in approved]
