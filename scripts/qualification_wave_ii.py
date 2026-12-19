"""Inspect Functional Core boundaries and retain the migration evidence.

This is a qualification tool, never a runtime registry. It extends the existing
contract inventory with complete source imports, owner cycles, context access,
execution state and mutation sites. Static findings are separate from executed
test results. Run with the same interpreter for the baseline and target.
"""
from __future__ import annotations

import argparse
import ast
import json
from pathlib import Path
import re
import sys

if __package__:
    from .architecture_graph import (
        module_name, owner, _scope, _matches, import_records as graph_imports,
        strongly_connected, reference_records, local_boundary, local_sites, graph_view, cycle_changes,
    )
    from .qualification_inventory import git, source_digest, build_inventory
    from .qualification_evidence import write_evidence
else:
    from architecture_graph import (
        module_name, owner, _scope, _matches, import_records as graph_imports,
        strongly_connected, reference_records, local_boundary, local_sites, graph_view, cycle_changes,
    )
    from qualification_inventory import git, source_digest, build_inventory
    from qualification_evidence import write_evidence


ROOTS = frozenset({'actions', 'core', 'domains', 'forecasting', 'shared', 'sdk'})
RETIRED = (
    'stratbox.actions.plan.binding',
    'stratbox.core.maintenance',
    'stratbox.core.observability.projections',
    'stratbox.core.execution.errors',
    'stratbox.core.execution.effect_state',
    'stratbox.core.execution.effect_evidence',
    'stratbox.core.execution.binding',
    'stratbox.core.execution.owned_values',
    'stratbox.core.execution.code_identity',
    'stratbox.core.execution.boundary_accounting',
    'stratbox.core.execution.accepted_values',
    'stratbox.core.execution.output_uses',
    'stratbox.core.execution.members',
    'stratbox.core.execution.observers',
    'stratbox.core.execution.coordinator.state',
    'stratbox.core.execution.values.work',
    'stratbox.core.execution.values.work_basis',
    'stratbox.core.execution.values.generations',
    'stratbox.core.observability.journal.recovery',
    'stratbox.core.observability.journal.reservations',
    'stratbox.core.observability.journal.sqlite',
    'stratbox.core.observability.journal.stream',
    'stratbox.core.commands._physical',
    'stratbox.core.commands._storage',
    'stratbox.core.commands._values',
    'stratbox.core.commands._settings',
    'stratbox.core.commands.acquisition_http',
    'stratbox.core.storage.readable',
    'stratbox.core.recovery.packages',
)
LOWER_OWNERS = frozenset({'storage', 'network', 'formats', 'rendering', 'materials',
    'effects', 'processing', 'publication', 'maintenance', 'observability',
    'notifications', 'recovery'})
NARROW_EXECUTION = frozenset({'stratbox.core.execution.contracts',
    'stratbox.core.execution.context', 'stratbox.core.execution.ports'})
RUNTIME_COMPOSITION_IMPORTS = frozenset({
    ('stratbox.core.runtime.profiles.local', 'stratbox.core.execution.service'),
    ('stratbox.core.runtime.maintenance', 'stratbox.core.execution.admission.binding'),
})
EXECUTION_SERVICE = 'stratbox.core.execution.service'
EXECUTION_SERVICE_EXPORT = 'stratbox.core.execution.ExecutionService'
EXECUTION_SERVICE_IMPORTERS = frozenset({
    'stratbox.core.execution', 'stratbox.core.runtime.profiles.local', 'stratbox.sdk.client',
})
RUNTIME = 'stratbox.core.runtime'
RUNTIME_DISCOVERY = RUNTIME + '.discovery'
RUNTIME_ACTIVATION = RUNTIME + '.activation'
ADMISSION = 'stratbox.core.execution.admission'
INPUT_RELIANCE_ADMISSION = ADMISSION + '.reliance'
ADMISSION_PROVIDER_CONSTRUCTORS = ('stratbox.core.storage.filestore',
    'stratbox.core.network.transport', RUNTIME + '.secrets')
BROAD_CONTEXT = frozenset({'service', 'run', 'task', '_runtime', 'runtime', 'backend',
    '_service', '_run', '_task', '_coordinator', '__dict__'})
MUTATIONS = frozenset({'write', 'write_bytes', 'commit', 'commit_staged', 'move',
    'delete', 'unlink', 'remove', 'replace', 'copy', 'copy_named', 'compare_and_set',
    'send', 'deliver', 'begin', 'settle', 'reconcile', 'append', 'restore', 'checkpoint'})
EXECUTION_STATE = 'stratbox.core.execution.state'
PHYSICAL_WORK = 'stratbox.core.execution.work'
EXECUTION_VALUES = 'stratbox.core.execution.values'
EXECUTION_SCHEDULING = 'stratbox.core.execution.scheduling'
EXECUTION_RUNNER = 'stratbox.core.execution.runner'
EXECUTION_BACKEND = EXECUTION_RUNNER + '.backend'
EXECUTION_BACKENDS = EXECUTION_RUNNER + '.backends'
BACKEND_CONTRACT_IMPORTS = frozenset({
    EXECUTION_RUNNER + '.methods', 'stratbox.core.execution.context',
})
WORK_ORCHESTRATORS = ('stratbox.core.execution.coordinator', 'stratbox.core.execution.acceptance')
STATE_EVIDENCE = 'stratbox.core.storage.evidence'
SOURCE_STATE = 'stratbox.core.storage.source_state'
STATE_EVIDENCE_SQLITE = STATE_EVIDENCE + '.sqlite'
STATE_EVIDENCE_SQLITE_EXPORTS = frozenset({
    STATE_EVIDENCE + '.SQLiteStateEvidence',
    STATE_EVIDENCE + '.store.SQLiteStateEvidence',
    STATE_EVIDENCE + '.recovery.SQLiteStateEvidence',
})
RETIRED_JOURNAL_SYMBOLS = frozenset({'SQLiteJournal', 'MemoryJournal'})
RUN_STATE_FIELDS = frozenset({'run_id', 'action_id', 'runtime', 'tasks', 'tasks_view', 'phase', 'outcome',
    'root_ids', 'scopes', 'scopes_view', 'extra_scopes', 'revision', 'registered', 'expansion_steps',
    'binding', 'provider_references', 'diagnostic_contracts', 'journal_failed', 'acceptance_unknown',
    'provider_references_view', 'diagnostic_contracts_view', 'scope_failure_refs', 'scope_failure_refs_view',
    'failure_refs', 'accepted_scopes', 'deadline', 'started_work', 'cancel', 'cancel_event', 'cancel_signal',
    'work_accounting'})
TASK_STATE_FIELDS = frozenset({'spec', 'state', 'stage', 'outcome', 'descriptor', 'cancelled', 'binding', 'runtime',
    'future', 'terminal_cancel_requested', 'wait_ticket', 'physical_id', 'physical_outcome', 'physical_producer',
    'generation_id', 'reused',
    'work_start', 'work_key', 'execution_mode', 'structural_completion', 'start_confirmed', 'inputs_prepared',
    'findings', 'outputs', 'output_uses', 'output_records', 'accepted_keys', 'diagnostic_refs',
    'acceptance_commit', 'acceptance_commit_id'})
STATE_MUTATORS = frozenset({'add', 'append', 'clear', 'difference_update', 'discard', 'extend',
    'insert', 'pop', 'popitem', 'remove', 'set', 'setdefault', 'update', '__setitem__', '__delitem__'})
SCHEMA = re.compile(r'stratbox\.[a-z_]+(?:\.[a-z_]+)*(?:/\d+|\.v\d+)\Z')
ACTION_LITERAL = re.compile(r'(?:command|operation|scenario|cascade)\.[a-z][a-z0-9_.]*\Z')


def _root_name(node):
    while isinstance(node, (ast.Attribute, ast.Subscript)):
        node = node.value
    return node.id if isinstance(node, ast.Name) else None


def _execution_state_receiver(node):
    if isinstance(node, ast.Name):
        return {'run': 'run', 'task': 'task'}.get(node.id)
    if isinstance(node, ast.Attribute):
        return {'_run': 'run', '_task': 'task'}.get(node.attr)
    if isinstance(node, ast.Subscript) and isinstance(node.value, ast.Attribute):
        if node.value.attr in {'tasks', '_tasks'} and _execution_state_receiver(node.value.value) == 'run':
            return 'task'
    return None


def _execution_state_field(receiver, name):
    kind = _execution_state_receiver(receiver)
    protected = RUN_STATE_FIELDS if kind == 'run' else TASK_STATE_FIELDS if kind == 'task' else ()
    return name.removeprefix('_') in protected


def _execution_state_mutation(node):
    target = None
    if isinstance(node, ast.Attribute) and isinstance(node.ctx, (ast.Store, ast.Del)):
        return _execution_state_field(node.value, node.attr)
    if isinstance(node, ast.Subscript) and isinstance(node.ctx, (ast.Store, ast.Del)):
        target = node.value
    if isinstance(node, ast.Call):
        if isinstance(node.func, ast.Attribute) and node.func.attr in STATE_MUTATORS:
            target = node.func.value
        if (isinstance(node.func, ast.Name) and node.func.id in {'setattr', 'delattr'}
                and len(node.args) >= 2 and isinstance(node.args[1], ast.Constant)
                and isinstance(node.args[1].value, str)):
            return _execution_state_field(node.args[0], node.args[1].value)
    while isinstance(target, ast.Subscript):
        target = target.value
    return isinstance(target, ast.Attribute) and _execution_state_field(target.value, target.attr)


def import_records(path, tree, source, known_modules):
    """Include audited symbol reexports as well as modules."""
    watched = {*RETIRED, *STATE_EVIDENCE_SQLITE_EXPORTS, EXECUTION_SERVICE_EXPORT}
    return graph_imports(path, tree, source, known_modules, watched=watched)


def boundary_reason(module, target):
    if _matches(target, RETIRED):
        return 'retired implementation owner'
    if _matches(module, ('stratbox.actions.plan',)) and _matches(target, ('stratbox.actions.preparation',)):
        return 'sealed plan imports action preparation'
    if _matches(target, (EXECUTION_SERVICE, EXECUTION_SERVICE_EXPORT)) and module not in EXECUTION_SERVICE_IMPORTERS:
        return 'execution service imported outside a composition root'
    concrete_backend = _matches(module, (EXECUTION_BACKENDS,))
    if _matches(target, (EXECUTION_BACKENDS,)) and module != EXECUTION_SERVICE and not concrete_backend:
        return 'concrete execution backend imported outside execution service composition'
    if module == EXECUTION_BACKEND or concrete_backend:
        internal_backend_import = concrete_backend and _matches(target, (EXECUTION_BACKEND, EXECUTION_BACKENDS))
        if (target.partition('.')[0] not in sys.stdlib_module_names
                and target not in BACKEND_CONTRACT_IMPORTS and not internal_backend_import):
            return 'execution backend imports outside its call contract'
    if _matches(target, (RUNTIME_DISCOVERY,)) and module not in {RUNTIME_DISCOVERY, RUNTIME_ACTIVATION, RUNTIME + '.resolution'}:
        return 'provider discovery imported outside runtime activation'
    if _matches(module, (ADMISSION,)) and (
            _matches(target, ADMISSION_PROVIDER_CONSTRUCTORS) or
            (_matches(target, (RUNTIME,)) and not _matches(target, (RUNTIME + '.capabilities',)))):
        return 'admission imports a provider implementation'
    if _matches(module, (INPUT_RELIANCE_ADMISSION,)) and _matches(
            target, (*WORK_ORCHESTRATORS, EXECUTION_RUNNER, STATE_EVIDENCE_SQLITE)):
        return 'input reliance admission imports execution orchestration or SQLite'
    if (_matches(module, (PHYSICAL_WORK, EXECUTION_BACKEND, EXECUTION_BACKENDS))
            and _matches(target, (INPUT_RELIANCE_ADMISSION,))):
        return 'physical work or backend imports input reliance admission'
    if module == 'stratbox.sdk.readiness' and _matches(target, (RUNTIME_ACTIVATION,)):
        return 'preflight imports active runtime'
    if _matches(module, (STATE_EVIDENCE,)) and _matches(target, ('stratbox.core.observability',)):
        return 'canonical evidence imports observability'
    if _matches(module, (SOURCE_STATE,)) and _matches(target, ('stratbox.core.observability',)):
        return 'source state imports observability'
    if target in STATE_EVIDENCE_SQLITE_EXPORTS or (
            _matches(target, (STATE_EVIDENCE_SQLITE,)) and module not in {
                STATE_EVIDENCE + '.store', STATE_EVIDENCE + '.recovery'}):
        return 'SQLite evidence backend imported outside storage composition'
    if (_matches(module, (EXECUTION_STATE,)) and _matches(target, ('stratbox.core',))
            and target != 'stratbox.core.execution.work_accounting'
            and not _matches(target, (EXECUTION_STATE, 'stratbox.core.execution.contracts'))):
        return 'execution state imports a technical implementation'
    if _matches(module, (PHYSICAL_WORK,)):
        if _matches(target, WORK_ORCHESTRATORS):
            return 'physical work imports logical execution orchestration'
        if _matches(target, (RUNTIME,)) and not _matches(target, (RUNTIME + '.capabilities',)):
            return 'physical work imports a runtime implementation'
    if _matches(module, (EXECUTION_VALUES,)) and _matches(target, (PHYSICAL_WORK,)):
        return 'execution values import physical work'
    if _matches(module, (PHYSICAL_WORK, EXECUTION_VALUES)) and _matches(target, (EXECUTION_RUNNER,)):
        return 'physical work or execution values import the runner'
    if module.startswith('stratbox.core.') and _matches(target, ('stratbox.sdk', 'stratbox.domains')):
        return 'technical core depends on an application or publisher'
    if module.startswith('stratbox.shared.') and _matches(target,
            ('stratbox.actions', 'stratbox.core', 'stratbox.domains', 'stratbox.sdk')):
        return 'pure shared owner imports an implementation layer'
    if _matches(module, tuple('stratbox.actions.' + part for part in
            ('model', 'route', 'commands', 'operations', 'scenarios', 'cascades', 'plan'))) and _matches(target,
            ('stratbox.core', 'stratbox.domains', 'stratbox.sdk')):
        return 'pure action declaration imports an implementation layer'
    parts = module.split('.')
    component = parts[2] if len(parts) > 2 and parts[1] == 'core' else None
    if component in LOWER_OWNERS:
        if _matches(target, ('stratbox.core.commands',)):
            return 'functional owner imports a command adapter'
        if _matches(target, ('stratbox.core.execution',)) and not _matches(target, NARROW_EXECUTION):
            return 'functional owner imports execution implementation'
    if component == 'runtime':
        if _matches(target, ('stratbox.core.commands',)):
            return 'runtime owner imports a command adapter'
        if (_matches(target, ('stratbox.core.execution',))
                and not _matches(target, NARROW_EXECUTION)
                and (module, target) not in RUNTIME_COMPOSITION_IMPORTS):
            return 'runtime execution import is outside its explicit composition boundary'
    if component == 'commands':
        if _matches(target, ('stratbox.core.execution',)) and not _matches(target, NARROW_EXECUTION):
            return 'command imports execution implementation'
        if target.startswith('stratbox.core.commands.') and target != module:
            return 'command adapter imports another command implementation'
    if component == 'execution' and target.startswith('stratbox.core.commands.'):
        return 'executor imports a concrete command implementation'
    if module.startswith('stratbox.domains.') and target.startswith('stratbox.core.execution.') and not _matches(target, NARROW_EXECUTION):
        return 'scientific method imports execution implementation'
    return None


def _retired_journal_symbols(node):
    if isinstance(node, ast.alias):
        names = {node.name.rsplit('.', 1)[-1], node.asname}
    elif isinstance(node, (ast.ClassDef, ast.FunctionDef, ast.AsyncFunctionDef)):
        names = {node.name}
    elif isinstance(node, ast.Name):
        names = {node.id}
    elif isinstance(node, ast.Attribute):
        names = {node.attr}
    elif isinstance(node, ast.Constant) and isinstance(node.value, str):
        name = node.value
        if name.startswith('stratbox.core.observability.journal'):
            name = name.replace(':', '.').rsplit('.', 1)[-1]
        names = {name}
    else:
        return ()
    return sorted(names & RETIRED_JOURNAL_SYMBOLS)


def inspect_source(repository, *, baseline=None):
    source = repository / 'src'
    package = source / 'stratbox'
    files = sorted(package.rglob('*.py'))
    known = {module_name(path, source) for path in files}
    imports, symbols, accesses, mutations, schemas, pools, dispatch, locators, violations, writes = ([] for _ in range(10))
    links, unresolved = [], []
    for path in files:
        relative = path.relative_to(repository).as_posix()
        text = path.read_text(encoding='utf-8')
        try:
            tree = ast.parse(text, filename=relative)
        except SyntaxError as error:
            violations.append({'path': relative, 'line': error.lineno, 'reason': 'invalid Python', 'detail': error.msg})
            continue
        module = module_name(path, source)
        parents = {child: parent for parent in ast.walk(tree) for child in ast.iter_child_nodes(parent)}
        records = list(import_records(path, tree, source, known))
        call_aliases = {}
        for item in ast.walk(tree):
            if isinstance(item, ast.ImportFrom) and item.module:
                for alias in item.names:
                    call_aliases[alias.asname or alias.name] = item.module + '.' + alias.name
            elif isinstance(item, ast.Import):
                for alias in item.names:
                    call_aliases[alias.asname or alias.name.split('.')[0]] = alias.name if alias.asname else alias.name.split('.')[0]
        imports.extend(records)
        references = list(reference_records(path, tree, source, parents, call_aliases))
        links.extend(row for row in references if row['kind'] != 'computed_method')
        for record in (*records, *references):
            if record['kind'] in {'dynamic_expression', 'computed_method'}:
                unresolved.append(record)
            reason = local_boundary(record)
            if reason:
                violations.append({**record, 'reason': reason})
        for site, reason in local_sites(module, tree, call_aliases):
            violations.append({'module': module, 'path': relative, 'line': site.lineno,
                               'scope': _scope(site, parents), 'reason': reason,
                               'expression': ast.unparse(site)[:240]})
        for record in records:
            reason = boundary_reason(module, record['target'])
            if reason:
                violations.append({**record, 'reason': reason})
        context_names = {'context', 'ctx'}
        context_names.update(node.arg for node in ast.walk(tree)
            if isinstance(node, ast.arg) and node.annotation is not None
            and ast.unparse(node.annotation).rsplit('.', 1)[-1].strip("'\"") == 'CommandContext')
        # Lexical aliases are retained even when a helper uses a shorter name.
        changed = True
        while changed:
            changed = False
            for node in ast.walk(tree):
                if isinstance(node, ast.Assign) and isinstance(node.value, ast.Name) and node.value.id in context_names:
                    names = {target.id for target in node.targets if isinstance(target, ast.Name)}
                    if not names <= context_names:
                        context_names.update(names)
                        changed = True
                elif isinstance(node, ast.AnnAssign) and isinstance(node.value, ast.Name) and node.value.id in context_names and isinstance(node.target, ast.Name):
                    if node.target.id not in context_names:
                        context_names.add(node.target.id)
                        changed = True
        is_consumer = _matches(module, ('stratbox.core.commands', 'stratbox.domains',
            'stratbox.core.materials', 'stratbox.core.processing', 'stratbox.core.publication',
            'stratbox.core.materials.maintenance', 'stratbox.core.notifications', 'stratbox.core.effects'))
        universal = module.startswith('stratbox.core.execution.') and not module.endswith(('.context', '.contracts', '.ports'))
        execution_state_consumer = (_matches(module, ('stratbox.core.execution',))
                                    and not _matches(module, (EXECUTION_STATE,)))
        for node in ast.walk(tree):
            scope = _scope(node, parents)
            base = {'path': relative, 'module': module, 'owner': owner(module), 'line': getattr(node, 'lineno', 0), 'scope': scope}
            assessing = module == 'stratbox.sdk.readiness' or (module == 'stratbox.sdk.client' and scope == 'StrategyBox.preflight')
            if (assessing and isinstance(node, ast.Attribute) and node.attr == 'session'
                    and isinstance(node.value, ast.Name) and node.value.id in {'box', 'self'}):
                violations.append({**base, 'reason': 'preflight opens an execution session', 'expression': ast.unparse(node)})
            for name in _retired_journal_symbols(node):
                violations.append({**base, 'reason': 'retired mixed journal symbol', 'detail': name})
            if isinstance(node, ast.Attribute) and isinstance(node.ctx, ast.Store):
                writes.append({**base, 'expression': ast.unparse(node), 'attribute': node.attr})
            if execution_state_consumer and _execution_state_mutation(node):
                violations.append({**base, 'expression': ast.unparse(node),
                                   'reason': 'direct mutation of execution state'})
            if isinstance(node, (ast.ClassDef, ast.FunctionDef, ast.AsyncFunctionDef)):
                fullname = (scope + '.' if scope else '') + node.name
                fields = sorted({part.attr for part in ast.walk(node) if isinstance(part, ast.Attribute)
                    and isinstance(part.ctx, ast.Store) and isinstance(part.value, ast.Name) and part.value.id == 'self'})
                declared = [{'name': part.target.id, 'annotation': ast.unparse(part.annotation),
                    'default': ast.unparse(part.value) if part.value is not None else None}
                    for part in node.body if isinstance(part, ast.AnnAssign) and isinstance(part.target, ast.Name)] if isinstance(node, ast.ClassDef) else []
                slots = []
                if isinstance(node, ast.ClassDef):
                    for part in node.body:
                        if isinstance(part, ast.Assign) and any(isinstance(target, ast.Name) and target.id == '__slots__' for target in part.targets):
                            try:
                                names = ast.literal_eval(part.value)
                            except (ValueError, TypeError):
                                continue
                            slots.extend((names,) if isinstance(names, str) else names)
                symbols.append({**base, 'locator': module + ':' + fullname,
                    'kind': 'class' if isinstance(node, ast.ClassDef) else 'function',
                    'end_line': node.end_lineno, 'assigned_fields': fields,
                    'declared_fields': declared,
                    'slot_fields': sorted(set(slots)),
                    'signature': ast.unparse(node.args) if hasattr(node, 'args') else None})
                context_fields = set(fields) | {part['name'] for part in declared} | set(slots)
                if isinstance(node, ast.ClassDef) and node.name == 'CommandContext' and context_fields & BROAD_CONTEXT:
                    violations.append({**base, 'reason': 'CommandContext retains broad execution state',
                        'detail': sorted(context_fields & BROAD_CONTEXT)})
            if isinstance(node, ast.Attribute) and _root_name(node) in context_names:
                expression = ast.unparse(node)
                record = {**base, 'expression': expression, 'attribute': node.attr, 'kind': 'attribute'}
                accesses.append(record)
                if is_consumer and node.attr in BROAD_CONTEXT:
                    violations.append({**record, 'reason': 'broad mutable execution context'})
            if isinstance(node, ast.Call):
                function = ast.unparse(node.func)
                first, dot, rest = function.partition('.')
                qualified = call_aliases.get(first, first) + (dot + rest if dot else '')
                tail = qualified.rsplit('.', 1)[-1]
                if tail in {'getattr', 'setattr', 'hasattr'} and len(node.args) >= 2 and _root_name(node.args[0]) in context_names:
                    name = node.args[1].value if isinstance(node.args[1], ast.Constant) else None
                    record = {**base, 'expression': ast.unparse(node), 'attribute': name, 'kind': tail}
                    accesses.append(record)
                    if is_consumer and name in BROAD_CONTEXT:
                        violations.append({**record, 'reason': 'dynamic broad execution context'})
                if tail == 'vars' and node.args and _root_name(node.args[0]) in context_names:
                    record = {**base, 'expression': ast.unparse(node), 'attribute': '__dict__', 'kind': 'vars'}
                    accesses.append(record)
                    if is_consumer:
                        violations.append({**record, 'reason': 'dynamic broad execution context'})
                if tail in {'ThreadPoolExecutor', 'ProcessPoolExecutor'}:
                    pools.append({**base, 'expression': ast.unparse(node), 'kind': tail})
                if tail in MUTATIONS:
                    locks = []
                    child = node
                    while child in parents:
                        child = parents[child]
                        if isinstance(child, (ast.With, ast.AsyncWith)):
                            locks.extend(ast.unparse(item.context_expr) for item in child.items)
                    mutations.append({**base, 'expression': ast.unparse(node), 'operation': tail, 'with_scopes': locks})
            if isinstance(node, ast.Constant) and isinstance(node.value, str):
                if SCHEMA.fullmatch(node.value):
                    schemas.append({**base, 'token': node.value})
                if node.value.startswith('stratbox.') and re.fullmatch(r'[\w.]+(?::[\w.]+)?', node.value):
                    locators.append({**base, 'locator': node.value,
                        'kind': 'symbol' if ':' in node.value else 'module_or_metadata'})
                    if _matches(node.value.split(':', 1)[0], RETIRED):
                        violations.append({**base, 'reason': 'retired executable locator', 'detail': node.value})
            if universal and isinstance(node, (ast.If, ast.IfExp, ast.Compare, ast.Match)):
                condition = node.test if isinstance(node, (ast.If, ast.IfExp)) else node
                literals = {part.value for part in ast.walk(condition) if isinstance(part, ast.Constant)
                    and isinstance(part.value, str) and ACTION_LITERAL.fullmatch(part.value)}
                if literals:
                    record = {**base, 'expression': ast.unparse(condition), 'action_ids': sorted(literals)}
                    dispatch.append(record)
                    violations.append({**record, 'reason': 'concrete action dispatch in universal execution'})
    cycles = graph_view(known, imports)
    linked_cycles = graph_view(known, [*imports, *links])
    if baseline is not None:
        for key, current in (('owner_cycles', cycles), ('linked_cycles', linked_cycles)):
            violations.extend({**problem, 'view': key} for problem in cycle_changes(baseline[key], current))
    for group in cycles:
        if len(group['owners']) > 1 and any(name.startswith('stratbox.core.') for name in group['modules']):
            violations.append({'path': '<import graph>', 'line': 0, 'reason': 'module cycle crosses a functional core boundary', **group})
    top = sorted(path.name for path in package.iterdir() if path.is_dir() and (path / '__init__.py').exists())
    if set(top) != ROOTS:
        violations.append({'path': 'src/stratbox', 'line': 0, 'reason': 'unexpected top-level owners', 'owners': top})
    core_pools = [row for row in pools if row['module'].startswith('stratbox.core.')]
    if len(core_pools) != 1 or core_pools[0]['module'] != EXECUTION_SCHEDULING:
        violations.append({'path': '<worker pools>', 'line': 0, 'reason': 'exactly one execution worker pool is required', 'pools': core_pools})
    for module in RETIRED:
        if module in known:
            violations.append({'path': module, 'line': 0, 'reason': 'retired module still present'})
    if (package / 'core/execution/admission.py').exists():
        violations.append({'path': 'src/stratbox/core/execution/admission.py', 'line': 0,
            'reason': 'retired admission implementation file still present'})
    return {'modules': sorted(known), 'imports': imports, 'owner_cycles': cycles,
        'semantic_links': links, 'linked_cycles': linked_cycles, 'unresolved_loads': unresolved,
        'symbols': symbols, 'context_accesses': accesses, 'mutation_sites': mutations,
        'attribute_writes': writes,
        'schema_tokens': schemas, 'executor_sites': pools, 'action_dispatch': dispatch,
        'string_locators': locators, 'violations': violations,
        'counts': {'modules': len(known), 'imports': len(imports), 'symbols': len(symbols),
            'context_accesses': len(accesses), 'mutation_sites': len(mutations),
            'attribute_writes': len(writes),
            'cycles': len(cycles), 'cycle_modules': sum(len(c['modules']) for c in cycles),
            'linked_cycles': len(linked_cycles), 'semantic_links': len(links),
            'unresolved_loads': len(unresolved), 'violations': len(violations)}}


def check_functional_boundaries(repository):
    return [f"{row['path']}:{row['line']}: {row['reason']}: "
        + str(row.get('target', row.get('expression', row.get('detail', ''))))
        for row in inspect_source(repository)['violations']]


def consumer_inventory(repository):
    source = repository / 'src'
    known = {module_name(path, source) for path in (source / 'stratbox').rglob('*.py')}
    rows = []
    for name in ('tests', 'examples', 'scripts', 'benchmarks'):
        for path in sorted((repository / name).rglob('*.py')):
            tree = ast.parse(path.read_text(encoding='utf-8'), filename=str(path))
            for node in ast.walk(tree):
                if isinstance(node, (ast.Import, ast.ImportFrom)):
                    names = [alias.name for alias in node.names] if isinstance(node, ast.Import) else [node.module or '']
                    for target in names:
                        if target.startswith('stratbox.'):
                            rows.append({'path': path.relative_to(repository).as_posix(),
                                'line': node.lineno, 'target': target,
                                'module_exists': target in known,
                                'retired': _matches(target, RETIRED)})
    return rows


def build_report(repository, *, runtime=False, baseline=None):
    before = source_digest(repository)
    architecture = inspect_source(repository, baseline=baseline)
    report = {'schema': 'stratbox.functional-core-qualification/1',
        'source': {'commit': git(repository, 'rev-parse', 'HEAD'),
            'source_sha256': before, 'dirty': bool(git(repository, 'status', '--porcelain', '--', 'src', 'tests', 'scripts'))},
        'architecture': architecture, 'consumers': consumer_inventory(repository),
        'runtime_contracts': build_inventory(repository, qualify_locators=True) if runtime else None,
        'scope': {'M01': 'architecture.modules/imports/owner_cycles/string_locators',
            'M02': 'runtime_contracts.actions', 'M03': 'runtime_contracts.domains/domain_bindings',
            'M04': 'architecture.symbols/attribute_writes/mutation_sites', 'M05': 'architecture.context_accesses',
            'M06': 'architecture.mutation_sites; executed effect tests remain separate',
            'M07': 'architecture.schema_tokens/runtime_contracts.portable_types',
            'M08': 'runtime_contracts.error_sites/error_definitions',
            'M09': 'consumers', 'M10': 'architecture.symbols/mutation_sites/schema_tokens'},
        'limits': ['AST records include local and relative imports and literal dynamic imports; arbitrary computed code requires runtime qualification.',
            'A mutation site is an inspection lead, not proof that an external mutation occurred.',
            'Contract references and test references are not executed acceptance evidence.',
            'Scientific equivalence, durable restart and performance require separate executed reports.']}
    report['source']['unchanged'] = before == source_digest(repository)
    report['counts'] = {**architecture['counts'], 'consumer_imports': len(report['consumers']),
        'retired_consumer_imports': sum(row['retired'] for row in report['consumers'])}
    if report['runtime_contracts'] is not None:
        report['counts']['runtime'] = report['runtime_contracts']['counts']
    return report


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--repository', type=Path, default=Path(__file__).resolve().parents[1])
    parser.add_argument('--output', type=Path, required=True)
    parser.add_argument('--runtime', action='store_true')
    parser.add_argument('--check', action='store_true')
    parser.add_argument('--graph-output', type=Path, help='Local dependency evidence for future exact comparisons')
    parser.add_argument('--graph-baseline', type=Path, help='Previous --graph-output JSON for A07')
    args = parser.parse_args(argv)
    repository = args.repository.resolve()
    sys.path.insert(0, str(repository / 'src'))
    baseline = json.loads(args.graph_baseline.read_text(encoding='utf-8')) if args.graph_baseline else None
    report = build_report(repository, runtime=args.runtime, baseline=baseline)
    if args.graph_output:
        graph = {key: report['architecture'][key] for key in (
            'modules', 'imports', 'owner_cycles', 'semantic_links', 'linked_cycles', 'unresolved_loads', 'counts')}
        graph['source'] = report['source']
        args.graph_output.parent.mkdir(parents=True, exist_ok=True)
        args.graph_output.write_text(json.dumps(graph, sort_keys=True, indent=2) + '\n', encoding='utf-8')
    summary = {key: report[key] for key in ('schema', 'source', 'scope', 'counts', 'limits')}
    summary['violations'] = report['architecture']['violations']
    written = write_evidence(args.output, report, summary,
        omissions=('Complete AST records are retained in the compressed evidence.',
            'Complete consumer import rows are retained in the compressed evidence.',
            'Complete existing contract/emitter inventory is retained in the compressed evidence.'))
    print(json.dumps({'output': str(args.output), 'counts': report['counts'], 'full_evidence': written['full_evidence']}))
    failures = report['counts']['violations'] + report['counts']['retired_consumer_imports']
    if report['runtime_contracts'] is not None:
        failures += report['runtime_contracts']['counts']['violations']
    return int(args.check and (failures > 0 or not report['source']['unchanged']))


if __name__ == '__main__':
    raise SystemExit(main())
