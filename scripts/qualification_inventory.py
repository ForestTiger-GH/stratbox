"""Rebuild contract and emitter qualification from the selected source checkout.

This is engineering evidence, not a runtime registry. It records every raise,
explicit error reference, diagnostic factory and non-error finding encountered
by the AST pass. Dynamic adapters are retained with their expressions and
candidate codes; they never silently count as statically proved emitters.

Run after freezing the source tree:
    python scripts/qualification_inventory.py --output inventory.json
    python scripts/qualification_inventory.py --output inventory.json --check
"""
from __future__ import annotations

import argparse
import ast
from collections import Counter, defaultdict
from collections.abc import Mapping
from dataclasses import fields, is_dataclass
from datetime import date, datetime
from decimal import Decimal
from enum import Enum
from hashlib import sha256
import importlib
import importlib.util
import inspect
import json
from pathlib import Path
import re
import subprocess
import sys

CODE = re.compile(r'[a-z][a-z0-9_]*(?:\.[a-z0-9_]+)+', re.ASCII)
FORBIDDEN = ('stratbox.capabilities', 'stratbox.operations', 'stratbox.composition',
    'stratbox.domains.registry', 'stratbox.core.operations', 'stratbox.core.capabilities',
    'stratbox.core.resources', 'stratbox.shared.data.values',
    'stratbox.shared.data.frame_codec', 'stratbox.shared.data.value_identity')
FACTORIES = {'Diagnostic', 'ErrorRef', 'SemanticPredicate',
    'diagnostic_for', '_diagnostic', '_record_failure', 'contract_violation',
    'normalize_exception', 'error_code', 'source_failure', '_establish_diagnostic', 'establish',
    'require', 'check', '_require', '_raise', '_raise_error'}
FINDING_NAMES = {'findings', 'qualifications', 'diagnostics', 'limitations', 'reasons'}
BUILTIN_ERRORS = {'ValueError', 'TypeError', 'KeyError', 'RuntimeError', 'OSError',
    'FileNotFoundError', 'FileExistsError', 'PermissionError', 'AttributeError',
    'AssertionError', 'NotImplementedError', 'ImportError', 'StopIteration'}
EXCEPTION_ADAPTERS = {'normalize_exception', 'error_code', 'source_failure', '_record_failure'}


def git(repository, *args):
    process = subprocess.run(['git', *args], cwd=repository, capture_output=True, text=True)
    return process.stdout.strip() if process.returncode == 0 else None


def structural(value):
    """Serialize contracts without identities tied to Python module placement."""
    if value is None or type(value) in (str, bool, int, float):
        return value
    if isinstance(value, Enum):
        return value.value
    if isinstance(value, (date, datetime, Decimal)):
        return {'type': type(value).__name__, 'value': str(value)}
    if isinstance(value, bytes):
        return {'type': 'bytes', 'size': len(value), 'sha256': sha256(value).hexdigest()}
    if isinstance(value, type):
        return {'python_type': value.__qualname__}
    if is_dataclass(value):
        return {'type': type(value).__name__, **{f.name: structural(getattr(value, f.name)) for f in fields(value)}}
    if isinstance(value, Mapping):
        return {str(k): structural(v) for k, v in sorted(value.items(), key=lambda item: str(item[0]))}
    if isinstance(value, (set, frozenset)):
        return sorted((structural(v) for v in value), key=lambda v: json.dumps(v, sort_keys=True))
    if isinstance(value, (tuple, list)):
        return [structural(v) for v in value]
    if callable(value):
        return {'callable': value.__module__ + ':' + value.__qualname__}
    raise TypeError('Unsupported qualification value: ' + type(value).__name__)


def _parents(tree):
    return {child: parent for parent in ast.walk(tree) for child in ast.iter_child_nodes(parent)}


def _scope(node, parents):
    names = []
    while node in parents:
        node = parents[node]
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
            names.append(node.name)
    return '.'.join(reversed(names)) or '<module>'


def _conditions(node, parents):
    result = []
    child = node
    while child in parents:
        parent = parents[child]
        if isinstance(parent, ast.If) and child in (*parent.body, *parent.orelse):
            result.append({'kind': 'guard', 'expression': ast.unparse(parent.test),
                'branch': 'true' if child in parent.body else 'false'})
        elif isinstance(parent, ast.ExceptHandler):
            result.append({'kind': 'exception', 'expression': ast.unparse(parent.type) if parent.type else 'BaseException'})
        child = parent
    return result


def _expression(node):
    return ast.unparse(node) if node is not None else None


def _literal_codes(node, known):
    if node is None:
        return []
    return sorted({item.value for item in ast.walk(node) if isinstance(item, ast.Constant)
        and isinstance(item.value, str) and (item.value in known or CODE.fullmatch(item.value))})


def _context(call):
    context = next((v.value for v in call.keywords if v.arg == 'context'), None)
    if context is None:
        return {'fields': [], 'expression': None, 'dynamic': False}
    if isinstance(context, ast.Dict):
        return {'fields': sorted({key.value for key in context.keys
            if isinstance(key, ast.Constant) and isinstance(key.value, str)}),
            'expression': ast.unparse(context), 'dynamic': any(key is None for key in context.keys)}
    return {'fields': [], 'expression': ast.unparse(context), 'dynamic': True}


def scan(repository, known):
    """Account for all raise statements and relevant calls, including adapters."""
    sites, references, findings, test_refs, imports, locators, usages = [], [], [], [], [], [], []
    emitted_calls = set()
    roots = [repository / 'src' / 'stratbox', repository / 'tests', repository / 'examples']
    files = sorted({p for root in roots if root.exists() for p in root.rglob('*.py')})
    for path in files:
        relative = path.relative_to(repository).as_posix()
        text = path.read_text(encoding='utf-8')
        tree = ast.parse(text, filename=relative)
        parents = _parents(tree)
        code_positions = {}
        local_collectors = set()
        for function in ast.walk(tree):
            if isinstance(function, (ast.FunctionDef, ast.AsyncFunctionDef)):
                args = [argument.arg for argument in (*function.args.posonlyargs, *function.args.args)]
                if args and args[0] in {'self', 'cls'}:
                    args = args[1:]
                for parameter in ('code', 'ref', 'diagnostic', 'reason'):
                    if parameter in args:
                        code_positions[function.name] = args.index(parameter)
                        break
                if function.name == 'reject' and not any(isinstance(child, ast.Raise)
                        for child in ast.walk(function)):
                    local_collectors.add(function.name)
        test = relative.startswith('tests/')
        definitions = '/errors/definitions/' in relative or bool(
            re.fullmatch(r'src/stratbox/domains/[^/]+/errors.py', relative))
        module = relative.removesuffix('.py').removeprefix('src/').replace('/', '.')
        for node in ast.walk(tree):
            location = {'path': relative, 'line': getattr(node, 'lineno', 0), 'owner': module,
                'scope': _scope(node, parents)}
            if isinstance(node, (ast.Import, ast.ImportFrom)):
                names = [v.name for v in node.names] if isinstance(node, ast.Import) else [node.module or '']
                for name in names:
                    imports.append({**location, 'module': name, 'relative_level': getattr(node, 'level', 0),
                        'retired': any(name == old or name.startswith(old + '.') for old in FORBIDDEN)})
            if isinstance(node, ast.Constant) and isinstance(node.value, str) and node.value in known:
                if test:
                    test_refs.append({**location, 'code': node.value})
                elif not definitions:
                    usages.append({**location, 'code': node.value,
                        'parent': type(parents.get(node)).__name__,
                        'conditions': _conditions(node, parents),
                        'expression': ast.unparse(parents[node]) if node in parents else None})
            if test or definitions:
                continue
            if isinstance(node, ast.Raise):
                call = node.exc if isinstance(node.exc, ast.Call) else None
                factory = ast.unparse(call.func) if call else 'reraise' if node.exc is None else ast.unparse(node.exc)
                code = next((v.value for v in call.keywords if v.arg == 'code'),
                    call.args[0] if call.args else None) if call else None
                candidates = _literal_codes(code, known)
                recognized = [] if factory.rsplit('.', 1)[-1] in BUILTIN_ERRORS else [v for v in candidates if v in known]
                kind = 'typed_literal' if recognized else 'dynamic_adapter' if code is not None and not isinstance(code, ast.Constant) else 'builtin_or_external' if node.exc else 'propagated_exception'
                sites.append({**location, 'site_kind': 'raise', 'factory': factory,
                    'classification': kind, 'codes': recognized, 'candidate_codes': candidates,
                    'code_expression': _expression(code), 'context': _context(call) if call else None,
                    'conditions': _conditions(node, parents)})
                if call:
                    emitted_calls.add((relative, call.lineno, call.col_offset))
            if not isinstance(node, ast.Call):
                continue
            factory = ast.unparse(node.func)
            name = factory.rsplit('.', 1)[-1]
            if name == 'MethodRef':
                locators.append({**location, 'locator_expression': _expression(node.args[0]) if node.args else None})
            if name == 'ErrorRef' or name == 'SemanticPredicate':
                code = next((v.value for v in node.keywords if v.arg == 'code'),
                    node.args[0] if node.args and name == 'ErrorRef' else None)
                if code is not None:
                    references.append({**location, 'factory': name,
                        'codes': _literal_codes(code, known), 'expression': ast.unparse(code)})
                continue
            if name == 'ProcessingFinding' or name in local_collectors:
                findings.append({**location, 'role': 'processing_finding' if name == 'ProcessingFinding' else 'failure_reference_collection',
                    'expression': ast.unparse(node), 'codes': _literal_codes(node, known),
                    'classification': 'deferred_assessment',
                    'policy': 'This call records an assessment or failure reference. Its consumer establishes a diagnostic with the actual scope context.'})
                continue
            if name in FACTORIES or name.endswith(('Error', 'Failure', 'Rejected')) or name in {'_fail', 'fail', 'reject'}:
                if (relative, node.lineno, node.col_offset) in emitted_calls:
                    continue
                code = next((v.value for v in node.keywords if v.arg in {'code', 'ref'}),
                    node.args[code_positions.get(name, 0)] if len(node.args)>code_positions.get(name, 0) else None)
                codes = _literal_codes(code, known)
                if not any(value in known for value in codes):
                    codes = sorted({arg.value for arg in node.args if isinstance(arg, ast.Constant)
                        and isinstance(arg.value, str) and arg.value in known})
                recognized = [] if name in EXCEPTION_ADAPTERS | BUILTIN_ERRORS else [c for c in codes if c in known]
                sites.append({**location, 'site_kind': 'factory', 'factory': factory,
                    'classification': 'typed_literal' if recognized else 'dynamic_adapter',
                    'codes': recognized, 'candidate_codes': codes,
                    'code_expression': _expression(code), 'context': _context(node),
                    'conditions': _conditions(node, parents)})
            if name in {'_fact', 'fact', 'emit'} and len(node.args) >= 2:
                findings.append({**location, 'role': 'journal_fact',
                    'expression': ast.unparse(node.args[1]),
                    'codes': _literal_codes(node.args[1], known),
                    'classification': 'event', 'policy': 'An event kind records a fact; its spelling does not declare a failure.'})
            keywords = {v.arg: v.value for v in node.keywords if v.arg in FINDING_NAMES}
            if isinstance(node.func, ast.Attribute) and node.func.attr in {'append', 'add', 'extend', 'update'}:
                target = ast.unparse(node.func.value)
                if any(word in target.lower() for word in FINDING_NAMES) and node.args:
                    keywords[target] = node.args[0]
            for role, expression in keywords.items():
                findings.append({**location, 'role': role, 'expression': ast.unparse(expression),
                    'codes': _literal_codes(expression, known),
                    'classification': 'assessment_or_collection_value',
                    'policy': 'The carrier outcome/assessment decides failure; an item label alone is not an exception.'})
    return {'files_scanned': len(files), 'error_sites': sites, 'error_references': references,
        'non_error_findings': findings, 'tests': test_refs, 'imports': imports,
        'method_locators': locators, 'code_usages': usages}


def dynamic_disposition(site, known):
    name = site['factory'].rsplit('.', 1)[-1]
    if name == 'HttpFailure':
        return {'kind':'transport_failure_value', 'status':'finite_transport_adapter',
            'candidate_codes':['http.destination_forbidden','http.connection_failed','http.timeout',
                'http.redirect_forbidden','http.response_limit','http.truncated','http.invalid_response',
                'http.cancelled','http.capability_missing','http.staging_failed'],
            'policy':'This immutable transport result contains a reason and stage, not an exception message. acquisition_http._transport_failure maps that finite reason into the command diagnostic.',
            'tests':['tests/core_target/test_http_failure_diagnostics.py']}
    if name == 'SystemExit':
        return {'kind':'process_exit', 'status':'process_control',
            'policy':'This site ends a command-line process. It is outside action execution and does not establish an error-catalog occurrence.'}
    if name == '_ReadinessLimit':
        return {'kind':'readiness_capacity_signal', 'status':'finite_capacity_adapter',
            'candidate_codes':['readiness.capacity_exhausted'],
            'policy':'The private bounded-assessment signal is caught by preflight and becomes readiness.capacity_exhausted with dimension, current and limit.'}
    if name == 'MutationRejected':
        return {'kind':'storage_rejection', 'status':'runtime_checked_reference',
            'policy':'A repository-owned storage exception exposes an explicit code field; its message is never interpreted as a code. The selected catalog and action contract admit the code.'}
    untyped_classes = {'ReferenceError','MissingExtra','SorsPublicationFactConflict',
        'CrosswalkClosureConflictError','SorsSourceValidationError',
        'SorsPublicationFixedPointLimitError','SorsIntervalClosureConflictError'}
    if name in untyped_classes:
        return {'kind':'untyped_domain_or_technical_exception', 'status':'explicit_generic_boundary',
            'policy':'This class has no admitted error reference. If it reaches execution normalization, internal.error retains its safe cause class; free-form messages and attached tables are excluded.',
            'tests':['tests/core_target/test_typed_diagnostics.py::test_exception_text_cannot_impersonate_a_typed_error']}
    if name in BUILTIN_ERRORS:
        return {'kind':'builtin_exception', 'status':'explicit_generic_boundary',
            'policy':'Exception text cannot establish a code. The boundary reports internal.error with a bounded safe cause snapshot.',
            'tests':['tests/core_target/test_typed_diagnostics.py::test_exception_text_cannot_impersonate_a_typed_error',
                     'tests/core_target/test_typed_diagnostics.py::test_safe_cause_chain_does_not_publish_exception_messages_or_locals']}
    families = {'BudgetExceeded':'budget.', 'BudgetClockError':'budget.',
        'SourceStateCapacityExceeded':'source_state.capacity_exhausted'}
    if site['factory'] in {'budget.check','self.budget.check'} or (
            site['path'].endswith('/core/limits.py') and name == 'check'):
        return {'kind':'budget_guard', 'status':'finite_catalog_family',
            'candidate_codes':[code for code in known if code.startswith('budget.')],
            'policy':'BudgetMeter validates the named dimension, then raises BudgetExceeded with actual current, required and limit counts.'}
    if name in families:
        prefix = families[name]
        return {'kind':'dimension_adapter', 'status':'finite_catalog_family',
            'candidate_codes':[code for code in known if code.startswith(prefix)],
            'policy':'The technical exception exposes its explicit bounded dimension and typed code; runtime metadata is resolved against the selected catalog.'}
    if name == 'source_failure':
        return {'kind':'source_adapter', 'status':'runtime_checked_reference',
            'candidate_codes':['source.content_invalid','provider.capability_missing'],
            'policy':'Propagate an existing typed error; translate missing RAR capability to provider.capability_missing and untyped source-content exceptions to source.content_invalid. Exception text supplies no code.'}
    if name in EXCEPTION_ADAPTERS:
        return {'kind':'exception_adapter', 'status':'explicit_generic_boundary',
            'policy':'Propagate an admitted typed code or use internal.error; preserve causes without inspecting exception messages.',
            'tests':['tests/core_target/test_typed_diagnostics.py::test_exception_text_cannot_impersonate_a_typed_error']}
    if name in {'Diagnostic','diagnostic_for','_diagnostic','_establish_diagnostic','establish','contract_violation'}:
        return {'kind':'catalog_occurrence_factory', 'status':'runtime_checked_reference',
            'policy':'The selected catalog owns context and metadata. Undeclared emitted failures retain the primary occurrence and produce a contract violation.',
            'tests':['tests/core_target/test_typed_diagnostics.py::test_undeclared_error_is_retained_with_a_causal_contract_violation',
                     'tests/core_target/test_typed_diagnostics.py::test_supplied_diagnostic_is_projected_through_catalog_before_publication']}
    return {'kind':'caller_selected_failure', 'status':'runtime_checked_reference',
        'policy':'The expression is retained as a dynamic site, not a statically enumerated code. ErrorRef admission and selected runtime catalog checks govern the failure.',
        'tests':['tests/unit/shared/test_error_catalog.py::test_conflicting_overlays_and_dynamic_error_identifiers_are_rejected',
                 'tests/core_target/test_typed_diagnostics.py::test_undeclared_error_is_retained_with_a_causal_contract_violation']}


def _walk_specs(value, path='', seen=None):
    seen = set() if seen is None else seen
    if id(value) in seen:
        return
    seen = seen | {id(value)}
    if type(value).__name__ == 'CommandSpec':
        yield path, value
        return
    if is_dataclass(value):
        for field in fields(value):
            yield from _walk_specs(getattr(value, field.name), path + '.' + field.name, seen)
    elif isinstance(value, Mapping):
        for key, item in value.items():
            yield from _walk_specs(item, path + '.' + str(key), seen)
    elif isinstance(value, (tuple, list)):
        for index, item in enumerate(value):
            yield from _walk_specs(item, path + '[' + str(index) + ']', seen)


def build_inventory(repository, *, qualify_locators=False):
    from stratbox import __version__
    from stratbox.actions.catalog import standard_action_catalog
    from stratbox.actions.catalog.domains import load_domains
    from stratbox.shared.build import implementation_identity
    from stratbox.shared.errors import standard_error_catalog
    from stratbox.shared.data.codecs.registry import standard_type_registry
    actions, domains, errors = standard_action_catalog(), load_domains(), standard_error_catalog()
    for domain in domains.domains.values():
        errors = errors.with_definitions(domain.errors)
    evidence = scan(repository, errors)
    for site in evidence['error_sites']:
        if site['classification'] == 'dynamic_adapter':
            site['disposition'] = dynamic_disposition(site, errors)
    by_code, tests, usages, consumers = defaultdict(list), defaultdict(list), defaultdict(list), defaultdict(list)
    for site in evidence['error_sites']:
        for code in site['codes']:
            by_code[code].append(site)
    for site in evidence['tests']:
        tests[site['code']].append({k: site[k] for k in ('path', 'line', 'scope')})
    for site in evidence['code_usages']:
        usages[site['code']].append({k: site[k] for k in ('path', 'line', 'scope', 'parent', 'conditions', 'expression')})
    bindings = []
    for domain_id, domain in domains.domains.items():
        for path, spec in _walk_specs(domain, domain_id):
            bindings.append({'owner': path, 'contract': structural(spec)})
            for ref in spec.direct_errors:
                consumers[ref.code].append({'domain_spec': path})
    action_inventory = []
    for action_id, action in actions.definitions.items():
        action_inventory.append({'id': action_id, 'kind': action.kind, 'contract': structural(action)})
        for ref in action.direct_errors:
            consumers[ref.code].append({'action': action_id})
    definitions = []
    for code, definition in errors.items():
        sources = by_code[code]
        has_context = bool(definition.context_schema)
        classification = 'contextual_failure' if has_context else 'local_invariant' if sources else 'adapter_or_declared_condition'
        definitions.append({'definition': structural(definition), 'classification': classification,
            'emission_sites': [{k: v for k, v in site.items() if k != 'owner'} for site in sources],
            'other_uses': usages[code], 'consumers': consumers[code], 'test_references': tests[code],
            'context_justification': 'Authored bounded fields identify the violated dimension or semantic coordinate.' if has_context else
                'The exact guard and logical location identify this local invariant; no value contents are disclosed.' if sources else
                'The code is selected by an adapter or declared contract; inspect the retained nonliteral sites and consumers.',
            'test_status': 'referenced' if tests[code] else 'catalog_schema_and_static_coverage_only'})
    missing_refs = sorted({code for site in evidence['error_references'] for code in site['codes'] if code not in errors})
    unknown_emitters = sorted({code for site in evidence['error_sites'] for code in site['candidate_codes']
        if code not in errors and (site['factory'].split('.')[-1].startswith('Stratbox') or site['factory'].split('.')[-1] in {'ExecutionFailure', 'OperationFailure', 'Diagnostic'})})
    mismatches, missing_context = [], []
    for site in evidence['error_sites']:
        context = site['context']
        if not context:
            continue
        for code in site['codes']:
            extra = sorted(set(context['fields']) - set(errors[code].context_schema))
            required = {name for name, field in errors[code].context_schema.items() if field.required}
            if required - set(context['fields']) and not context['dynamic']:
                missing_context.append({'path':site['path'], 'line':site['line'], 'code':code,
                    'missing_fields':sorted(required - set(context['fields']))})
            if extra:
                mismatches.append({'path': site['path'], 'line': site['line'], 'code': code, 'undeclared_fields': extra})
    registry = standard_type_registry()
    portable = [{'type_id': codec.type_id, 'schema': codec.schema,
        'python_owner': codec.cls.__module__ + ':' + codec.cls.__qualname__,
        'fields': [{'name': field.name, 'init': field.init, 'annotation': str(field.type)} for field in fields(codec.cls)],
        'encoder': type(codec).__module__ + ':TypeCodec.encode_fields',
        'decoder': type(codec).__module__ + ':TypeCodec.decode_fields',
        'admission': 'Explicit frozen dataclass allowlist; exact schema and field set; derived fields rechecked.'}
        for codec in registry.by_id.values()]
    locator_results = []
    if qualify_locators:
        locators = {}
        for action in actions.definitions.values():
            for name in ('method', 'recipe'):
                value = getattr(action, name, None)
                if value is not None and hasattr(value, 'locator'):
                    locators[value.locator] = (value, 'recipe' if name == 'recipe' else 'handler')
        for _, spec in _walk_specs(domains.domains):
            locators[spec.method.locator] = (spec.method, 'handler')
        for locator, (reference, role) in sorted(locators.items()):
            try:
                target = reference.resolve()
                signature = inspect.signature(target)
                signature.bind(*([None] * (5 if role == 'recipe' else 3)))
                locator_results.append({'locator': locator, 'role': role, 'signature': str(signature), 'status': 'resolved'})
            except Exception as error:
                locator_results.append({'locator': locator, 'role': role, 'status': 'failed', 'exception_type': type(error).__name__, 'reason': str(error)[:512]})
    report = {
        'schema': 'stratbox.qualification-inventory/1',
        'source': {'commit': git(repository, 'rev-parse', 'HEAD'), 'tree': git(repository, 'rev-parse', 'HEAD^{tree}'),
            'build': implementation_identity(), 'dirty': bool(git(repository, 'status', '--porcelain', '--', 'src', 'tests', 'scripts')),
            'package_version': __version__},
        'actions': action_inventory, 'domains': structural(domains.domains), 'domain_bindings': bindings,
        'error_definitions': definitions, 'portable_types': portable,
        'locator_qualification': locator_results, **evidence,
        'violations': {'unknown_error_refs': missing_refs, 'unknown_literal_emitters': unknown_emitters,
            'undeclared_context_fields': mismatches, 'missing_required_context':missing_context,
            'retired_imports': [v for v in evidence['imports'] if v['retired']],
            'unresolved_locators': [v for v in locator_results if v['status'] != 'resolved']},
        'limits': ['AST classification records dynamic expressions; it does not prove arbitrary Python control flow.',
            'Test references establish traceability, not test execution or a negative assertion.',
            'Byte counts and scientific results require the separately executed qualification suite.'],
    }
    report['counts'] = {'actions': len(action_inventory), 'domains': len(domains.domains),
        'domain_bindings': len(bindings), 'error_definitions': len(definitions),
        'error_sites': len(evidence['error_sites']), 'dynamic_adapters': sum(v['classification'] == 'dynamic_adapter' for v in evidence['error_sites']),
        'non_error_findings': len(evidence['non_error_findings']), 'portable_types': len(portable),
        'dynamic_site_dispositions': dict(Counter(v['disposition']['kind'] for v in evidence['error_sites'] if 'disposition' in v)),
        'definition_classes': dict(Counter(v['classification'] for v in definitions)),
        'violations': sum(len(v) for v in report['violations'].values())}
    return report


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output', type=Path, required=True)
    parser.add_argument('--check', action='store_true')
    parser.add_argument('--qualify-locators', action='store_true')
    args = parser.parse_args(argv)
    repository = Path(__file__).resolve().parents[1]
    sys.path.insert(0, str(repository / 'src'))
    report = build_inventory(repository, qualify_locators=args.qualify_locators)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(report, indent=2, sort_keys=True, ensure_ascii=True) + '\n', encoding='utf-8')
    print(json.dumps({'output': str(args.output), 'counts': report['counts']}))
    return int(args.check and bool(report['counts']['violations']))


if __name__ == '__main__':
    raise SystemExit(main())
